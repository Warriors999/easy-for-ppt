"""Compose editable presentations from scoped, structured briefs."""

import argparse
import json
import subprocess
import tempfile
from pathlib import Path

import ballot
import design_lab
import pymupdf
import taste
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR
from pptx.oxml.xmlchemy import OxmlElement
from pptx.util import Inches, Pt

W, H = 13 + 1 / 3, 7.5
BASE = {
    "steps": {"path": 0.42, "rows": 0.12, "columns": 0},
    "compare": {"columns": 0.42, "rows": 0.23},
    "check": {"rows": 0.42, "columns": 0.1},
}


def deck():
    d = Presentation()
    d.slide_width, d.slide_height = Inches(W), Inches(H)
    return d


def textbox(slide, font, value, x, y, w, h, size, color, bold=False):
    obj = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    frame = obj.text_frame
    frame.auto_size = None
    frame.word_wrap = True
    frame.margin_top = frame.margin_bottom = frame.margin_left = frame.margin_right = 0
    frame.vertical_anchor = MSO_ANCHOR.TOP
    p = frame.paragraphs[0]
    p.space_after = p.space_before = Pt(0)
    p.line_spacing = 1.14
    r = p.add_run()
    r.text = value
    r.font.name = font
    ea = OxmlElement("a:ea")
    ea.set("typeface", font)
    r._r.get_or_add_rPr().append(ea)
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.color.rgb = RGBColor.from_string(color)
    return obj


def draw(d, page, mode, dark, font, number):
    slide = d.slides.add_slide(d.slide_layouts[6])
    bg, fg, muted, accent, rule = (
        ("0B2634", "F6F3E9", "C3D7D9", "FFB778", "42606B")
        if dark
        else ("F6F3EA", "102F38", "36565B", "A34119", "A7BCB7")
    )
    if dark in page.get("_palettes", {}):
        bg, fg, muted, accent, rule = page["_palettes"][dark]
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = RGBColor.from_string(bg)

    def shape(x, y, w, h, color, kind=MSO_SHAPE.RECTANGLE):
        obj = slide.shapes.add_shape(kind, Inches(x), Inches(y), Inches(w), Inches(h))
        obj.fill.solid()
        obj.fill.fore_color.rgb = RGBColor.from_string(color)
        obj.line.fill.background()
        obj.shadow.inherit = False
        obj._element.remove(obj._element.txBody)

    def text(value, x, y, w, h, size, color=fg, bold=False):
        textbox(slide, font, value, x, y, w, h, size, color, bold)

    text(page["section"], 0.7, 0.43, 10, 0.37, 13, accent, True)
    text(str(number).zfill(2), 12.08, 0.43, 0.65, 0.37, 13, muted)
    text(page["title"], 0.66, 0.98, 12.05, 0.83, 36, fg, True)
    text(page["lead"], 0.71, 1.98, 11.93, 0.68, 18, muted)
    count = len(page["items"])
    pitch = 11.96 / count
    for i, (name, detail) in enumerate(page["items"]):
        tag = str(i + 1 + page.get("_start", 0)).zfill(2)
        if mode == "rows":
            dy = 4.27 / count
            y = 2.77 + i * dy
            shape(0.7, y, 11.93, 0.012, rule)
            text(tag, 0.7, y + 0.19, 1, dy - 0.22, 23, accent)
            text(name, 1.98, y + 0.18, 3.65, dy - 0.22, 22, fg, True)
            text(detail, 5.79, y + 0.2, 6.8, dy - 0.23, 17, muted)
        else:
            x = 0.71 + i * pitch
            if mode == "path":
                text(tag, x, 3.02, pitch - 0.18, 0.69, 29, accent, True)
                shape(x + 0.06, 3.98, pitch - 0.1, 0.021, rule)
                shape(x, 3.89, 0.19, 0.19, accent, MSO_SHAPE.OVAL)
                if i < count - 1:
                    shape(
                        x + pitch - 0.43,
                        3.895,
                        0.33,
                        0.19,
                        accent,
                        MSO_SHAPE.RIGHT_ARROW,
                    )
                y = 4.39
            else:
                if i:
                    shape(x - 0.22, 2.98, 0.012, 3.69, rule)
                text(tag, x, 2.97, pitch - 0.3, 0.54, 18, accent, True)
                y = 3.76
            text(name, x, y, pitch - 0.32, 0.62, 24, fg, True)
            text(detail, x, y + 0.84, pitch - 0.39, 6.98 - y - 0.84, 18, muted)
    return slide


def render(path, folder):
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        subprocess.run(
            [
                "soffice",
                "-env:UserInstallation=" + (tmp / "profile").as_uri(),
                "--headless",
                "--convert-to",
                "pdf",
                "--outdir",
                tmp,
                path.resolve(),
            ],
            check=True,
            timeout=150,
            env=design_lab.render_env(tmp),
            stdout=subprocess.DEVNULL,
        )
        data = (tmp / path.with_suffix(".pdf").name).read_bytes()
    (folder / path.with_suffix(".pdf").name).write_bytes(data)
    return pymupdf.open(stream=data, filetype="pdf")


def check(slide, pdf_page):
    """Associate rendered glyphs with native boxes. Reject excess lines or lost copy."""
    boxes = [s for s in slide.shapes if s.has_text_frame and s.text]
    rects = [
        pymupdf.Rect(
            s.left / 12700,
            s.top / 12700,
            (s.left + s.width) / 12700,
            (s.top + s.height) / 12700,
        )
        for s in boxes
    ]
    seen = [[] for _ in boxes]
    issues = set()
    for span in pdf_page.get_texttrace():
        if any(
            gid == 0 and not chr(code).isspace()
            for code, gid, *_ in span["chars"]
            if code >= 0
        ):
            issues.add("missing glyph")
    for block in pdf_page.get_text("rawdict")["blocks"]:
        for line in block.get("lines", []):
            for span in line["spans"]:
                for ch in span["chars"]:
                    if ch["c"].isspace():
                        continue
                    x, y, x1, y1 = ch["bbox"]
                    pt = pymupdf.Point((x + x1) / 2, (y + y1) / 2)
                    owners = [i for i, r in enumerate(rects) if r.contains(pt)]
                    if len(owners) != 1 or not pdf_page.rect.contains(pt):
                        issues.add("outside text area")
                        continue
                    i = owners[0]
                    seen[i].append(ch["c"])
                    if y1 > rects[i].y1 + 4 or x1 > rects[i].x1 + 2:
                        issues.add("overflow: " + boxes[i].text[:18])
    for box, chars in zip(boxes, seen):
        if "".join(chars) != "".join(box.text.split()):
            issues.add("render mismatch: " + box.text[:18])
    return sorted(issues)


def validate(brief):
    def valid(s):
        return isinstance(s, str) and s.strip() and not any(ord(c) < 32 for c in s)

    if (
        not valid(brief.get("scope"))
        or not isinstance(brief.get("pages"), list)
        or not brief["pages"]
    ):
        raise ValueError("scope and nonempty pages required")
    if brief.get("theme", "auto") not in ("dark", "light", "auto"):
        raise ValueError("theme must be dark, light or auto")
    for p in brief["pages"]:
        if p.get("kind") not in BASE or not all(
            valid(p.get(k)) for k in ("section", "title", "lead")
        ):
            raise ValueError("invalid page header or kind")
        if not isinstance(p.get("items"), list) or not 1 <= len(p["items"]) <= 12:
            raise ValueError("need 1–12 items per page")
        if any(
            not isinstance(pair, list) or len(pair) != 2 or not all(map(valid, pair))
            for pair in p["items"]
        ):
            raise ValueError("each item needs a name and detail")


def candidates(pages, brief, events, folder, round_no):
    d = deck()
    choices = []
    for n, p in enumerate(pages, 1):
        group = []
        for mode, base in BASE[p["kind"]].items():
            if len(p["items"]) > 4 and mode != "rows":
                continue
            for dark in [False, True]:
                theme = "dark" if dark else "light"
                if brief.get("theme", "auto") not in ("auto", theme):
                    continue
                slide = draw(d, p, mode, dark, brief.get("font", "Heiti SC"), n)
                feat = taste.features(slide)
                learned = taste.score(events, brief["scope"], feat)
                group.append(
                    {
                        "mode": mode,
                        "dark": dark,
                        "features": feat,
                        "preference": learned,
                        "score": round(
                            base + learned + (0.045 if dark == (n == 1) else 0), 4
                        ),
                        "index": len(d.slides) - 1,
                    }
                )
        choices.append(group)
    path = folder / f"round-{round_no}.pptx"
    d.save(path)
    with render(path, folder) as pdf:
        if len(pdf) != len(d.slides):
            raise ValueError("rendered page count mismatch")
        for group in choices:
            for c in group:
                i = c["index"]
                c["issues"] = check(d.slides[i], pdf[i])
    return choices


def select(groups):
    """Dynamic programming over alternatives. Preserve contrast and avoid repetitive layouts."""
    states = [(0, [])]
    for group in groups:
        next_states = []
        for c in group:
            if c["issues"]:
                continue

            def extend(state, c=c):
                total, path = state
                penalty = 0
                if path:
                    penalty = 0.16 * (path[-1]["mode"] == c["mode"]) + 0.025 * (
                        path[-1]["dark"] != c["dark"]
                    )
                return total + c["score"] - penalty, path + [c]

            next_states.append(max(map(extend, states), key=lambda x: x[0]))
        if not next_states:
            raise ValueError("no admissible layout")
        states = next_states
    return max(states, key=lambda x: x[0])[1]


def build(brief, out, events, review_page=None):
    validate(brief)
    out.mkdir(parents=True, exist_ok=False)
    palettes = {}
    for e in events.values():
        if (
            e["scope"] == brief["scope"]
            and e.get("palette")
            and "dark" in e["preferred"]
        ):
            palettes[bool(e["preferred"]["dark"])] = e["palette"]
    pages = [dict(p, _start=0, _palettes=palettes) for p in brief["pages"]]
    report = {
        "rounds": [],
        "reference_colors": {
            ("dark" if k else "light"): v for k, v in palettes.items()
        },
        "scope": brief["scope"],
        "events": [k for k, e in events.items() if e["scope"] == brief["scope"]],
    }

    def record():
        (out / "decisions.json").write_text(
            json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
        )

    for attempt in range(1, 4):
        groups = candidates(pages, brief, events, out, attempt)
        report["rounds"].append(groups)
        record()
        failed = [i for i, g in enumerate(groups) if all(c["issues"] for c in g)]
        if not failed:
            break
        if attempt == 3 or any(len(pages[i]["items"]) < 2 for i in failed):
            raise ValueError("unresolved overflow or glyph issue; see decisions.json")
        revised = []
        for i, p in enumerate(pages):
            if i not in failed:
                revised.append(p)
            else:
                mid = (len(p["items"]) + 1) // 2
                revised.append(dict(p, items=p["items"][:mid]))
                revised.append(
                    dict(p, items=p["items"][mid:], _start=p["_start"] + mid)
                )
        pages = revised
    chosen = select(groups)
    report["selected"] = chosen
    result = deck()
    expected = []
    for n, (p, c) in enumerate(zip(pages, chosen), 1):
        draw(result, p, c["mode"], c["dark"], brief.get("font", "Heiti SC"), n)
        fields = [p["section"], str(n).zfill(2), p["title"], p["lead"]]
        for i, (name, detail) in enumerate(p["items"], 1):
            fields.extend([str(i + p.get("_start", 0)).zfill(2), name, detail])
        expected.append({"text": "\n".join(fields), "min_text_shapes": len(fields)})
    stage = out / "checked"
    stage.mkdir()
    path = stage / "presentation.pptx"
    result.save(path)
    audit = design_lab.audit(path, {"slides": expected})
    if not audit["ok"]:
        raise ValueError(audit["issues"])
    with render(path, stage) as pdf:
        if len(pdf) != len(expected):
            raise ValueError("page count changed")
        for i, page in enumerate(pdf):
            issues = check(result.slides[i], page)
            if issues:
                raise ValueError(issues)
            page.get_pixmap(matrix=pymupdf.Matrix(1.5, 1.5)).save(
                stage / f"{i + 1:02}.png"
            )
    report["verified_pages"] = len(expected)
    record()
    stage.rename(out / "final")
    if review_page is not None:
        if not 1 <= review_page <= len(pages):
            raise ValueError("invalid review page")
        options = []
        # Use the best admissible colorway of each structure first.
        valid = sorted(
            (c for c in groups[review_page - 1] if not c["issues"]),
            key=lambda c: -c["score"],
        )
        distinct = {}
        for c in valid:
            distinct.setdefault(c["mode"], c)
        compare = list(distinct.values()) if len(distinct) > 1 else valid
        if len(compare) < 2:
            raise ValueError(
                "only one eligible candidate; final is available without review"
            )
        for c in compare:
            single = deck()
            draw(
                single,
                pages[review_page - 1],
                c["mode"],
                c["dark"],
                brief.get("font", "Heiti SC"),
                review_page,
            )
            path = out / f"candidate-{c['index']}.pptx"
            single.save(path)
            options.append(path)
        copy = out / "expected.json"
        copy.write_text(
            json.dumps({"slides": [expected[review_page - 1]]}), encoding="utf-8"
        )
        design_lab.compare(options, copy, out / "review")
        ballot.build(out / "review")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("brief", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--profile", type=Path)
    parser.add_argument("--review-page", type=int)
    args = parser.parse_args()
    build(
        json.loads(args.brief.read_text(encoding="utf-8")),
        args.out,
        taste.read(args.profile),
        args.review_page,
    )
