"""Reproduce cross-topic preference transfer, deletion, and capacity repair."""

import json
import subprocess
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[2]
scripts = root / "skills/easy-for-ppt/scripts"
sys.path.insert(0, str(scripts))
import ballot
import compose
import taste


def run(out):
    out.mkdir(parents=True, exist_ok=False)
    subprocess.run(
        [sys.executable, Path(__file__).with_name("run.py"), out / "training"],
        check=True,
    )
    review = out / "training/review"
    mapping = json.loads((review / "key.json").read_text())
    trial = ballot.read_trial(review)[2]
    brief = json.loads(Path(__file__).with_name("night.json").read_text())

    def compose_with(name, events):
        where = out / name
        compose.build(brief, where, events)
        return [
            c["mode"]
            for c in json.loads((where / "decisions.json").read_text())["selected"]
        ]

    choices = {}
    for name in ["rows", "story"]:
        choice = next(
            label for label, path in mapping.items() if Path(path).stem == name
        )
        vote = out / "simulated.json"
        vote.write_text(
            json.dumps({"choice": choice, "trial": trial, "reason": "SYNTHETIC ONLY"})
        )
        profile = out / (name + ".json")
        args = [sys.executable, scripts / "taste.py", profile]
        cmd = args + [
            "vote",
            "--review",
            review,
            "--file",
            vote,
            "--scope",
            brief["scope"],
            "--approved",
        ]
        key = subprocess.check_output(cmd, text=True).strip()
        subprocess.run(cmd, check=True)
        events = taste.read(profile)
        assert list(events) == [key]
        assert taste.score(events, "other", events[key]["preferred"]) == 0
        choices[name] = compose_with(name, events)
        subprocess.run(args + ["forget", "--id", key], check=True)
        assert not taste.read(profile)
    assert choices["rows"] == ["rows", "columns", "rows"], choices
    assert choices["story"] == ["path", "columns", "rows"], choices
    print("Synthetic preference effects:", choices)
    dense = brief["pages"][-1]
    dense["items"] += [
        ["灯光", "辨明是店铺、路灯还是车辆照亮了行人的脚下。"],
        ["声音", "记下是否能从声音分辨街角有哪些活动。"],
        ["天气", "拍下路面，区分雨后反光和灯光本身的影响。"],
        ["同伴", "两个人各自标出最难辨认方向的位置。"],
    ]
    compose.build({"scope": "容量", "pages": [dense]}, out / "stress", {})
    result = json.loads((out / "stress/decisions.json").read_text())
    assert len(result["rounds"]) == 2 and result["verified_pages"] == 2
    audit = compose.design_lab.audit(out / "stress/final/presentation.pptx")
    for i, (label, body) in enumerate(dense["items"]):
        assert f"{i + 1:02}\n{label}\n{body}" in audit["slides"][i // 5]["text"]
    print("Automatic repair preserved all ten items in sequence.")


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve())
