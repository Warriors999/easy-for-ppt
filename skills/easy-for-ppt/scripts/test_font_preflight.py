import importlib.util
import tempfile
import unittest
import zipfile
from pathlib import Path

SCRIPT = Path(__file__).with_name('pptx-font-preflight.py')

class FontPreflightTests(unittest.TestCase):
    def tool(self):
        self.assertTrue(SCRIPT.exists(), 'missing font evidence tool: theme references and renderer substitution cannot currently be inspected together')
        spec = importlib.util.spec_from_file_location('font_preflight', SCRIPT)
        tool = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(tool)
        return tool

    def test_theme_tokens_are_not_mistaken_for_installed_fonts(self):
        tool = self.tool()
        with tempfile.TemporaryDirectory() as folder:
            deck = Path(folder) / 'inherited.pptx'
            a = 'http://schemas.openxmlformats.org/drawingml/2006/main'
            with zipfile.ZipFile(deck, 'w') as z:
                z.writestr('ppt/slides/slide1.xml', f'<a:rPr xmlns:a="{a}"><a:latin typeface="+mj-lt"/><a:ea typeface="+mn-ea"/></a:rPr>')
                z.writestr('ppt/theme/theme1.xml', f'<a:theme xmlns:a="{a}"><a:themeElements><a:fontScheme><a:majorFont><a:latin typeface="Georgia"/><a:font script="Hans" typeface="Heiti SC"/></a:majorFont></a:fontScheme></a:themeElements></a:theme>')
                z.writestr('ppt/slideMasters/slideMaster1.xml', f'<a:rPr xmlns:a="{a}"><a:ea typeface="Songti SC"/></a:rPr>')
            result = tool.inventory(deck)
            self.assertEqual(set(result['declared_names']), {'Georgia', 'Heiti SC', 'Songti SC'})
            self.assertEqual({r['token'] for r in result['theme_references']}, {'+mj-lt', '+mn-ea'})
            self.assertFalse(result['effective_run_fonts_resolved'])
            self.assertTrue(any(r['part'].startswith('ppt/slideMasters/') for r in result['declarations']))

    def test_fallback_is_not_an_exact_font_match(self):
        tool = self.tool()
        self.assertEqual(tool.parse_match('Heiti SC', 'Heiti SC,黑体-简\n/System/Fonts/a.ttc\n')['status'], 'matched_family')
        result = tool.parse_match('Missing SC', 'Hiragino Sans\n/System/Fonts/b.ttc\n')
        self.assertEqual(result['status'], 'substitution')
        self.assertEqual(result['requested'], 'Missing SC')
        self.assertFalse(tool.parse_match('Heiti SC', '')['status'] == 'matched_family')

    def test_dtd_is_rejected(self):
        tool = self.tool()
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'bad.pptx'
            with zipfile.ZipFile(path, 'w') as z:
                z.writestr('ppt/theme/theme1.xml', '<!DOCTYPE a [<!ENTITY x "font">]><a/>')
            with self.assertRaises(ValueError): tool.inventory(path)

if __name__ == '__main__': unittest.main()
