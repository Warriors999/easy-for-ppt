import json
import tempfile
import unittest
from pathlib import Path
from PIL import Image
import ballot


class BallotTest(unittest.TestCase):
    def test_blind_and_bound_to_renders(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            for letter, color in [('A','blue'), ('B','orange')]:
                Image.new('RGB', (16,9), color).save(folder/(letter+'.png'))
            (folder/'key.json').write_text(json.dumps({'A':'original.pptx','B':'new.pptx'}))
            ballot.build(folder)
            self.assertNotIn('original.pptx', (folder/'review.html').read_text())
            vote = dict(trial=ballot.read_trial(folder)[2], choice='A')
            self.assertEqual(ballot.decode(folder, vote),'original.pptx')
            self.assertEqual(ballot.decode(folder, dict(vote, choice='平局')),'平局')
            Image.new('RGB', (16,9), 'green').save(folder/'B.png')
            with self.assertRaisesRegex(ValueError, 'different trial'):
                ballot.decode(folder, vote)
