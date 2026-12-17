"""Exercise the blind comparison CLI with native, single-slide fixtures."""
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image

try:
    from pptx import Presentation
    from pptx.util import Inches
except ImportError:
    Presentation = None


@unittest.skipUnless(Presentation, 'requires python-pptx')
class DesignLabTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.out = self.root / 'review'
        self.expected = self.root / 'approved.json'
        self.approve('Approved')
        self.first = self.deck('first', 1)
        self.second = self.deck('second', 4)

    def approve(self, text, **requirements):
        self.expected.write_text(json.dumps({'slides': [dict(text=text, **requirements)]}))

    def deck(self, name, left, width=10, count=1):
        path = self.root / (name + '.pptx')
        deck = Presentation()
        deck.slide_width = Inches(width)
        for _ in range(count):
            slide = deck.slides.add_slide(deck.slide_layouts[6])
            slide.shapes.add_textbox(Inches(left), Inches(2), Inches(4), Inches(1)).text = 'Approved'
        deck.save(path)
        return path

    def cli(self, *decks):
        return subprocess.run([sys.executable, Path(__file__).with_name('design_lab.py'),
                               '--expected', self.expected, '--out', self.out, *decks],
                              capture_output=True, text=True)

    def reject(self, message, *decks):
        result = self.cli(*decks)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(message, result.stderr)
        self.assertFalse(self.out.exists())

    def test_input_count(self):
        self.reject('2-5', self.first)
        self.reject('2-5', *([self.first] * 6))

    def test_approved_text(self):
        self.approve('  ')
        self.reject('nonempty', self.first, self.second)
        self.approve('Approved ')
        self.reject('source_text', self.first, self.second)

    def test_thresholds(self):
        self.approve('Approved', min_text_shapes=2)
        self.reject('min_text_shapes', self.first, self.second)

    def test_slide_count_and_size(self):
        self.reject('source_slide_count', self.first, self.deck('multi', 2, count=2))
        self.reject('dimensions', self.first, self.deck('wide', 2, width=12))

    def test_existing_output(self):
        self.out.mkdir()
        result = self.cli(self.first, self.second)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('already exists', result.stderr)
        self.assertEqual(list(self.out.iterdir()), [])

    @unittest.skipUnless(shutil.which('soffice') and shutil.which('pdftoppm'), 'requires renderers')
    def test_duplicate_pixels(self):
        self.reject('identical', self.first, self.deck('duplicate', 1))

    @unittest.skipUnless(shutil.which('soffice') and shutil.which('pdftoppm'), 'requires renderers')
    def test_render_and_reveal(self):
        result = self.cli(self.first, self.second)
        self.assertEqual(result.returncode, 0, result.stderr)
        key = json.loads((self.out / 'key.json').read_text())
        self.assertEqual(set(key), {'A', 'B'})
        self.assertEqual(set(key.values()), {str(self.first), str(self.second)})
        for label, original in key.items():
            with Image.open(self.out / (label + '.png')) as im:
                self.assertEqual(im.size, (1440, 1080))
                left = im.convert('L').point(lambda p: 255 - p).getbbox()[0]
                self.assertEqual(left < 500, original == str(self.first))
