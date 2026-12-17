import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

try:
    import ballot
    import compose
    import taste
except ModuleNotFoundError as exc:
    if exc.name not in {"pptx", "pymupdf"}:
        raise
    raise unittest.SkipTest("install requirements-v2.txt")


class Tests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        self.page = {
            "kind": "steps",
            "title": "标题",
            "lead": "摘要",
            "section": "节",
            "items": [["一", "内容"], ["二", "内容"]],
        }
        self.keys = {}
        bindings = {}
        for label, mode in [("A", "path"), ("B", "rows")]:
            d = compose.deck()
            compose.draw(d, self.page, mode, True, "Heiti SC", 1)
            file = self.folder / (label + ".pptx")
            d.save(file)
            self.keys[label] = str(file)
            png = self.folder / (label + ".png")
            png.write_bytes(label.encode())
            bindings[label] = [taste.digest(png), taste.digest(file)]
        (self.folder / "key.json").write_text(json.dumps(self.keys))
        (self.folder / "sources.json").write_text(json.dumps(bindings))
        self.vote = {"trial": ballot.read_trial(self.folder)[2], "choice": "A"}

    def test_scoped_feedback(self):
        record = taste.learn(self.folder, self.vote)
        events = {"one": dict(record, scope="a")}
        self.assertGreater(taste.score(events, "a", record["preferred"]), 0)
        self.assertLess(taste.score(events, "a", record["others"][0]), 0)
        self.assertEqual(taste.score(events, "b", record["preferred"]), 0)
        self.assertNotIn("内容", json.dumps(events, ensure_ascii=False))

    def test_source_binding(self):
        Path(self.keys["B"]).write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError, "changed"):
            taste.learn(self.folder, self.vote)

    def test_no_false_winner(self):
        for choice in ["平局", "都需修改", "Z"]:
            with self.assertRaises(ValueError):
                taste.learn(self.folder, dict(self.vote, choice=choice))

    def test_reference_and_approval(self):
        profile = self.folder / "profile.json"
        cmd = [
            "taste",
            str(profile),
            "reference",
            "--scope",
            "city",
            "--file",
            self.keys["B"],
        ]
        with patch("sys.argv", cmd), patch("sys.stderr"), self.assertRaises(SystemExit):
            taste.main()
        self.assertFalse(profile.exists())
        with patch("sys.argv", cmd + ["--approved"]):
            taste.main()
        events = taste.read(profile)
        chosen = next(iter(events.values()))["preferred"]
        self.assertEqual(chosen["vertical"], 1)
        self.assertGreater(
            taste.score(events, "city", chosen),
            taste.score(events, "city", dict(chosen, dark=0)),
        )

    def test_hard_failure_dominates(self):
        bad = {"score": 99, "issues": ["clip"], "mode": "path", "dark": True}
        good = {"score": 0, "issues": [], "mode": "rows", "dark": False}
        self.assertEqual(compose.select([[bad, good]]), [good])
        with self.assertRaises(ValueError):
            compose.select([[bad]])

    def test_no_delivery_when_unfixable(self):
        out = self.folder / "rejected"
        page = dict(self.page, items=[["a", "b"]])
        with (
            patch.object(
                compose, "candidates", return_value=[[{"issues": ["overflow"]}]]
            ),
            self.assertRaisesRegex(ValueError, "unresolved"),
        ):
            compose.build({"pages": [page], "scope": "test"}, out, {})
        self.assertFalse((out / "final").exists())
        self.assertTrue((out / "decisions.json").exists())

    def test_scoped_inspection_and_deletion(self):
        profile = self.folder / "profile.json"
        events = {"one": {"scope": "internal"}, "two": {"scope": "other"}}
        taste.save(profile, events)
        with (
            patch("sys.argv", ["taste", str(profile), "show", "--scope", "other"]),
            patch("builtins.print") as output,
        ):
            taste.main()
            self.assertEqual(
                json.loads(output.call_args.args[0]), {"two": events["two"]}
            )
        with (
            patch(
                "sys.argv",
                ["taste", str(profile), "forget", "--scope", "other", "--id", "one"],
            ),
            patch("sys.stderr"),
            self.assertRaises(SystemExit),
        ):
            taste.main()
        self.assertEqual(taste.read(profile), events)

    def test_palette_transfer(self):
        source = compose.deck()
        slide = compose.draw(source, self.page, "path", True, "Heiti SC", 1)
        palette = taste.palette(slide)
        self.assertEqual(palette[0], "0B2634")
        self.assertEqual(palette[1], "F6F3E9")
        self.assertEqual(palette[3], "FFB778")
