"""Render role-bound compositions and compare actual native text geometry."""

import argparse
from copy import deepcopy
import taste
import json
import itertools
from pathlib import Path
import compose
import pymupdf
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt


def copy_for(page, n):
    values = dict(
        section=page["section"], page=f"{n:02}", title=page["title"], lead=page["lead"]
    )
    for i, (name, detail) in enumerate(page["items"]):
        values.update({f"n{i}": f"{i + 1:02}", f"name{i}": name, f"detail{i}": detail})
    return values


def box(x, y, w, h):
    if (
        min(x, y) < 0
        or min(w, h) <= 0
        or x + w > compose.W + 0.00001
        or y + h > compose.H + 0.00001
    ):
        raise ValueError(f"outside canvas: {x, y, w, h}")
    return tuple(map(Inches, (x, y, w, h)))


def picture(slide, path, coords, region):
    pic = slide.shapes.add_picture(str(path), *box(*coords))
    l, t, r, b = region
    if not (0 <= l < r <= 1 and 0 <= t < b <= 1):
        raise ValueError("invalid crop")
    iw, ih = pic.image.size
    ratio = pic.width / pic.height * ih / iw
    dx = max(0, (r - l - (b - t) * ratio) / 2)
    dy = max(0, (b - t - (r - l) / ratio) / 2)
    pic.crop_left, pic.crop_right = l + dx, 1 - r + dx
    pic.crop_top, pic.crop_bottom = t + dy, 1 - b + dy


def paint(slide, layer, root):
    op, value, *args = layer
    if op == "picture":
        picture(slide, root / value, args[:4], args[4:] or [0, 0, 1, 1])
        return
    color = RGBColor.from_string(value)
    if op == "line":
        x, y, u, v, width = args
        if not (
            0 <= x <= compose.W
            and 0 <= u <= compose.W
            and 0 <= y <= compose.H
            and 0 <= v <= compose.H
            and width > 0
        ):
            raise ValueError("invalid line")
        shape = slide.shapes.add_connector(
            MSO_CONNECTOR.STRAIGHT, *map(Inches, (x, y, u, v))
        )
        shape.line.width = Pt(width)
        shape.line.color.rgb = color
    else:
        kind = {"rect": MSO_SHAPE.RECTANGLE, "oval": MSO_SHAPE.OVAL}[op]
        shape = slide.shapes.add_shape(kind, *box(*args))
        shape.fill.solid()
        shape.fill.fore_color.rgb = color
        shape.line.fill.background()
        shape._element.remove(shape._element.txBody)
    shape.shadow.inherit = False
    for ref in shape._element.xpath("./p:style/a:effectRef"):
        ref.set("idx", "0")


def build(brief, plan, root):
    compose.validate(brief)
    deck = compose.deck()
    if len(brief["pages"]) != len(plan):
        raise ValueError("page count mismatch")
    for n, (page, spec) in enumerate(zip(brief["pages"], plan), 1):
        values = copy_for(page, n)
        fields = spec["text"]
        if values.keys() != fields.keys():
            raise ValueError(f"page {n} role mismatch: {values.keys() ^ fields.keys()}")
        slide = deck.slides.add_slide(deck.slide_layouts[6])
        slide.background.fill.solid()
        slide.background.fill.fore_color.rgb = RGBColor.from_string(spec["bg"])
        for layer in spec.get("layers", []):
            paint(slide, layer, root)
        for key, value in values.items():
            x, y, w, h, size, color, bold, align = fields[key]
            box(x, y, w, h)
            obj = compose.textbox(
                slide,
                brief.get("font", "Heiti SC"),
                value,
                x,
                y,
                w,
                h,
                size,
                color,
                bool(bold),
            )
            split = spec.get("breaks", {}).get(key)
            if split is not None:
                if not 0 < split < len(value):
                    raise ValueError(f"invalid break in {key}")
                para = obj.text_frame.paragraphs[0]
                first = para.runs[0]
                second = deepcopy(first._r)
                first.text = value[:split]
                para.add_line_break()
                para._p.append(second)
                para.runs[-1].text = value[split:]
            obj.name = key
            obj.text_frame.paragraphs[0].alignment = {
                "L": PP_ALIGN.LEFT,
                "C": PP_ALIGN.CENTER,
                "R": PP_ALIGN.RIGHT,
            }[align]
    return deck


def difference(a, b):
    """Count substantial movements among semantic fields, ignoring counters and art."""

    def fields(slide):
        return {
            s.name: s
            for s in slide.shapes
            if s.has_text_frame
            and s.text
            and s.name.startswith(("title", "lead", "name", "detail"))
        }

    left, right = fields(a), fields(b)
    if not left or left.keys() != right.keys():
        raise ValueError("incompatible fields")
    moved = []
    for k, s in left.items():
        t = right[k]
        if s.text.replace("\v", "") != t.text.replace("\v", ""):
            raise ValueError("copy mismatch")
        if (
            abs(s.left - t.left) >= Inches(0.85)
            or abs(s.top - t.top) >= Inches(0.6)
            or min(s.width, t.width) < 0.72 * max(s.width, t.width)
        ):
            moved.append(k)
    return len(moved) / len(left)


def rank(decks, events, scope):
    scores = {
        key: round(
            sum(taste.score(events, scope, taste.features(slide)) for slide in d.slides)
            / len(d.slides),
            5,
        )
        for key, d in decks.items()
    }
    return dict(sorted(scores.items(), key=lambda item: -item[1]))


def run(brief, plans, root, out, profile=None):
    if not plans:
        raise ValueError("empty plan collection")
    out.mkdir(parents=True, exist_ok=True)
    decks = {}
    issues = []
    for key, plan in plans.items():
        if not key or Path(key).name != key:
            raise ValueError("invalid plan name")
        path = out / (key + ".pptx")
        build(brief, plan, root).save(path)
        deck = decks[key] = Presentation(path)
        with compose.render(path, out) as pdf:
            if len(pdf) != len(deck.slides):
                raise ValueError("render page count mismatch")
            for i, slide in enumerate(deck.slides):
                issues.extend(
                    f"{key}/{i + 1}: {e}" for e in compose.check(slide, pdf[i])
                )
                pdf[i].get_pixmap(matrix=pymupdf.Matrix(1.5, 1.5)).save(
                    out / f"{key}-{i + 1}.png"
                )
    scores = {}
    for a, b in itertools.combinations(decks, 2):
        rates = [difference(l, r) for l, r in zip(decks[a].slides, decks[b].slides)]
        scores[f"{a}/{b}"] = rates
        if min(rates) < 0.5:
            issues.append(f"{a}/{b}: insufficient structural variation {rates}")
    report = dict(issues=issues, changed_fraction=scores)
    if profile and not issues:
        report["preference_scores"] = rank(decks, taste.read(profile), brief["scope"])
    (out / "audit.json").write_text(json.dumps(report, ensure_ascii=False, indent=2))
    if issues:
        raise ValueError("\n".join(issues))
    print(report)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ["brief", "plans", "output"]:
        parser.add_argument(arg, type=Path)
    parser.add_argument("--profile", type=Path)
    args = parser.parse_args()
    run(
        json.loads(args.brief.read_text()),
        json.loads(args.plans.read_text()),
        args.plans.parent,
        args.output,
        args.profile,
    )
