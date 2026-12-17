"""Local, scoped pairwise layout preferences. Never persist slide copy."""

import argparse
import colorsys
import hashlib
import json
import math
import os
import tempfile
from pathlib import Path

import ballot
import design_lab
from pptx import Presentation
from pptx.enum.dml import MSO_COLOR_TYPE, MSO_FILL_TYPE
from pptx.enum.shapes import MSO_SHAPE_TYPE


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def features(slide):
    """Measure repeated text anchors and shapes independently of filenames."""
    shapes = list(slide.shapes)
    texts = [s for s in shapes if s.has_text_frame and s.text.strip()]
    if not texts:
        raise ValueError("need native text for reference learning")
    # Ignore running header/footer. Repeated left anchors indicate stacked text.
    height = slide.part.package.presentation_part.presentation.slide_height
    body = [s for s in texts if 0.28 < s.top / height < 0.9] or texts
    anchors = [s for s in body if s.text.strip().isdigit() and len(s.text.strip()) <= 2]
    axes = anchors if len(anchors) >= 2 else body

    def concentration(coords):
        # Probability two distinct boxes share an axis, tolerant to small offsets.
        return sum(
            abs(a - b) < height * 0.022
            for i, a in enumerate(coords)
            for b in coords[:i]
        ) / max(1, len(coords) * (len(coords) - 1) / 2)

    cx = concentration([s.left for s in axes])
    cy = concentration([s.top for s in axes])
    graphics = sum(
        s.shape_type in (MSO_SHAPE_TYPE.AUTO_SHAPE, MSO_SHAPE_TYPE.PICTURE)
        and not getattr(s, "text", "").strip()
        for s in shapes
    )
    width = slide.part.package.presentation_part.presentation.slide_width
    title = max(
        texts,
        key=lambda s: max(
            (r.font.size or 0 for p in s.text_frame.paragraphs for r in p.runs),
            default=0,
        ),
    )
    result = {
        "title_x": round(max(0, min(1, (title.left + title.width / 2) / width)), 4),
        "title_y": round(max(0, min(1, (title.top + title.height / 2) / height)), 4),
        "picture_area": round(
            min(
                1,
                sum(
                    s.width * s.height
                    for s in shapes
                    if s.shape_type == MSO_SHAPE_TYPE.PICTURE
                )
                / (width * height),
            ),
            4,
        ),
        "vertical": round(cx / max(0.001, cx + cy), 4),
        "graphic": round(min(1, graphics / max(1, len(body))), 4),
    }
    fill = slide.background.fill
    if fill.type == MSO_FILL_TYPE.SOLID and fill.fore_color.type == MSO_COLOR_TYPE.RGB:
        r, g, b = fill.fore_color.rgb
        result["dark"] = int(0.2126 * r + 0.7152 * g + 0.0722 * b < 128)
    return result


def palette(slide):
    """Use explicit colors only. Ignore pictures, gradients and inherited colors."""
    fill = slide.background.fill
    if fill.type != MSO_FILL_TYPE.SOLID or fill.fore_color.type != MSO_COLOR_TYPE.RGB:
        return None
    bg = str(fill.fore_color.rgb)
    colors = set()
    for shape in slide.shapes:
        if shape.has_text_frame:
            for para in shape.text_frame.paragraphs:
                for run in para.runs:
                    if run.font.color.type == MSO_COLOR_TYPE.RGB:
                        colors.add(str(run.font.color.rgb))

    def lum(color):
        rgb = [c / 255 for c in bytes.fromhex(color)]
        return sum(
            w * (v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4)
            for w, v in zip([0.2126, 0.7152, 0.0722], rgb)
        )

    def contrast(c):
        lo, hi = sorted([lum(c), lum(bg)])
        return (hi + 0.05) / (lo + 0.05)

    safe = sorted(c for c in colors if contrast(c) >= 4.5)
    if len(safe) < 2:
        return None
    fg = max(safe, key=contrast)
    safe.remove(fg)
    accent = max(safe, key=lambda c: colorsys.rgb_to_hsv(*bytes.fromhex(c))[1])

    def mix(ratio):
        return (
            bytes(
                round(i * (1 - ratio) + j * ratio)
                for i, j in zip(bytes.fromhex(bg), bytes.fromhex(fg))
            )
            .hex()
            .upper()
        )

    muted = mix(0.82)
    return [bg, fg, muted if contrast(muted) >= 4.5 else fg, accent, mix(0.28)]


def read(path):
    if path and path.is_symlink():
        raise ValueError("use a regular local profile")
    if not path or not path.exists():
        return {}
    data = json.loads(path.read_text(encoding="utf-8"))
    if data.get("schema") != 1 or not isinstance(data.get("events"), dict):
        raise ValueError("unknown preference file")
    return data["events"]


def save(path, events):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(
        "w", dir=path.parent, delete=False, encoding="utf-8"
    ) as f:
        json.dump({"schema": 1, "events": events}, f, ensure_ascii=False, indent=2)
    os.replace(f.name, path)


def learn(folder, vote):
    selected = ballot.decode(folder, vote)
    if selected in ("平局", "都需修改"):
        raise ValueError("no winner; keep critique separate")
    keys = json.loads((folder / "key.json").read_text(encoding="utf-8"))
    images, _, _ = ballot.read_trial(folder)
    if set(keys) != {p.stem for p in images} or len(set(keys.values())) != len(images):
        raise ValueError("invalid candidate map")
    manifest = folder / "sources.json"
    binding = json.loads(manifest.read_text()) if manifest.exists() else None
    measured = {}
    for image in images:
        path = Path(keys[image.stem])
        if binding is None:
            # Historical alpha.1 ballots lacked source digests. Fail closed on drift.
            with tempfile.TemporaryDirectory() as tmp:
                actual = design_lab.render(path.resolve(), Path(tmp) / "render")
                if digest(actual) != digest(image):
                    raise ValueError("legacy review no longer matches source")
        elif binding[image.stem] != [digest(image), digest(path)]:
            raise ValueError("source changed after review")
        measured[image.stem] = features(Presentation(path).slides[0])
    winner = measured.pop(vote["choice"])
    return {"kind": "vote", "preferred": winner, "others": list(measured.values())}


def score(events, scope, candidate):
    # Bounded boosts; unobserved features have no effect, ties cancel.
    evidence = []
    for key, event in events.items():
        if event["scope"] != scope:
            continue
        target = event["preferred"]

        def similarity(other, target=target):
            common = candidate.keys() & target.keys() & other.keys()
            return sum(1 - abs(candidate[k] - other[k]) for k in common) / max(
                1, len(common)
            )

        if event["kind"] == "reference":
            delta = similarity(target) - 0.5
        else:
            delta = sum(
                similarity(target) - similarity(other) for other in event["others"]
            ) / len(event["others"])
        evidence.append((key, delta))
    return round(
        0.65
        * math.tanh(sum(d for _, d in evidence) / math.sqrt(max(1, len(evidence)))),
        4,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("profile", type=Path)
    parser.add_argument("action", choices=["vote", "reference", "show", "forget"])
    parser.add_argument("--scope")
    parser.add_argument("--review", type=Path)
    parser.add_argument("--file", type=Path)
    parser.add_argument("--page", type=int, default=1)
    parser.add_argument("--id")
    parser.add_argument("--approved", action="store_true")
    a = parser.parse_args()
    events = read(a.profile)
    visible = {
        k: v for k, v in events.items() if a.scope is None or v["scope"] == a.scope
    }
    if a.action == "show":
        print(json.dumps(visible, ensure_ascii=False, indent=2))
        return
    if a.action == "forget":
        if a.id not in visible:
            parser.error("unknown event")
        del events[a.id]
    else:
        if not a.approved or not a.scope or not a.scope.strip() or not a.file:
            parser.error("explicit --approved, --scope and --file required")
        if a.action == "vote":
            if not a.review:
                parser.error("--review required")
            vote = json.loads(a.file.read_text(encoding="utf-8"))
            try:
                event = learn(a.review, vote)
            except (ValueError, KeyError, OSError) as exc:
                parser.error(str(exc))
            source = vote["trial"]
        else:
            deck = Presentation(a.file)
            if not 1 <= a.page <= len(deck.slides):
                parser.error("invalid reference page")
            event = {
                "kind": "reference",
                "palette": palette(deck.slides[a.page - 1]),
                "preferred": features(deck.slides[a.page - 1]),
            }
            source = digest(a.file) + "/" + str(a.page)
        key = hashlib.sha256(
            json.dumps([a.scope, a.action, source]).encode()
        ).hexdigest()[:16]
        events.pop(key, None)
        events[key] = dict(event, scope=a.scope, source=source)
        print(key)
    save(a.profile, events)


if __name__ == "__main__":
    main()
