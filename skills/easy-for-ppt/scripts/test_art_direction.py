import unittest
from pathlib import Path
from copy import deepcopy

try:
    import art_direction as art
except ModuleNotFoundError as exc:
    if exc.name not in {"pptx", "pymupdf"}:
        raise
    raise unittest.SkipTest("install requirements-v2.txt")


class Directions(unittest.TestCase):
    def setUp(self):
        self.page = dict(
            kind="steps",
            section="节",
            title="测试标题",
            lead="说明",
            items=[["开始", "正文"]],
        )
        self.brief = dict(scope="test", pages=[self.page])
        self.spec = dict(
            bg="FFFFFF",
            text={
                k: [1, i, 3, 0.5, 18, "000000", 0, "L"]
                for i, k in enumerate(art.copy_for(self.page, 1))
            },
        )

    def deck(self, spec):
        return art.build(self.brief, [spec], Path("."))

    def test_cosmetic_changes(self):
        other = deepcopy(self.spec)
        other.update(
            bg="BBBBBB", layers=[["rect", "EEEEEE", 1, 1, 6, 6]], breaks={"title": 2}
        )
        for box in other["text"].values():
            box[5] = "122236"
        self.assertEqual(
            art.difference(self.deck(self.spec).slides[0], self.deck(other).slides[0]),
            0,
        )

    def test_transfer(self):
        other = deepcopy(self.spec)
        for box in other["text"].values():
            box[0] += 5
        decks = dict(a=self.deck(self.spec), b=self.deck(other))
        a, b = [d.slides[0] for d in decks.values()]
        self.assertEqual(art.difference(a, b), 1)
        events = {
            "id": dict(kind="reference", scope="test", preferred=art.taste.features(b))
        }
        self.assertEqual(next(iter(art.rank(decks, events, "test"))), "b")
        self.assertEqual(art.rank(decks, events, "other"), {"a": 0, "b": 0})

    def test_missing(self):
        del self.spec["text"]["name0"]
        with self.assertRaisesRegex(ValueError, "role mismatch"):
            self.deck(self.spec)

    def test_bounds(self):
        self.spec["text"]["name0"][1] = 8
        with self.assertRaisesRegex(ValueError, "outside canvas"):
            self.deck(self.spec)
