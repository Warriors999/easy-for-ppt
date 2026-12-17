"""Integration checks using python-pptx as an independent producer."""
import tempfile
import unittest
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

from test_slide_audits import load

try:
    from pptx import Presentation
    from pptx.chart.data import ChartData
    from pptx.enum.chart import XL_CHART_TYPE
    from pptx.util import Inches
except ImportError:
    Presentation = None


@unittest.skipUnless(Presentation, 'requires python-pptx')
class ChartTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / 'fixture.pptx'
        self.tool = load('audit', 'pptx-content-audit.py')
        deck = Presentation()
        page = deck.slides.add_slide(deck.slide_layouts[6])
        page.shapes.add_textbox(0, 0, Inches(4), Inches(1)).text = '年度\n增长84%'
        data = ChartData()
        data.categories = ['甲', '乙']
        data.add_series('增长', (68, 84))
        page.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, 0, Inches(1), Inches(5), Inches(3), data)
        deck.slides.add_slide(deck.slide_layouts[6]).shapes.add_table(1, 1, 0, 0, Inches(2), Inches(1))
        deck.save(self.path)
        self.expected = {'slides': [{'text': '年度\n增长84%', 'min_embedded_charts': 1,
                                     'min_charts': 1, 'min_text_shapes': 1}, {'text': '', 'min_tables': 1}]}

    def test_real_package(self):
        result = self.tool.audit(self.path, self.expected)
        self.assertTrue(result['ok'], result['issues'])
        self.assertEqual(result['slides'][0]['charts'][0]['data'], 'embedded')

    def test_page_specific_and_difference(self):
        self.expected['slides'][1]['min_charts'] = 1
        self.expected['slides'][0]['text'] = '年度\n增长82%'
        result = self.tool.audit(self.path, self.expected)
        diff = result['slides'][0]['first_difference']
        self.assertEqual((diff['line'], diff['column'], diff['actual_next']), (2, 4, '4%'))
        self.assertIn({'slide': 2, 'check': 'min_charts', 'minimum': 1, 'actual': 0}, result['issues'])

    def test_missing_or_external_workbook(self):
        for mode in ('broken', 'external', 'no_workbook'):
            dest = self.path.with_name(mode+'.pptx')
            with zipfile.ZipFile(self.path) as src, zipfile.ZipFile(dest, 'w') as out:
                for name in src.namelist():
                    if name.endswith('.xlsx'):
                        continue
                    blob = src.read(name)
                    if mode == 'external' and name.endswith('chart1.xml.rels'):
                        tree = ET.fromstring(blob)
                        tree[0].attrib.update(TargetMode='External', Target='https://example.invalid/a.xlsx')
                        blob = ET.tostring(tree)
                    if mode == 'no_workbook' and name.endswith('chart1.xml'):
                        tree = ET.fromstring(blob)
                        tree.remove(tree.find(self.tool.C+'externalData'))
                        blob = ET.tostring(tree)
                    out.writestr(name, blob)
            report = self.tool.audit(dest, self.expected)
            self.assertFalse(report['ok'])
            self.assertEqual(report['slides'][0]['charts'][0]['data'], mode)
            self.assertEqual(self.tool.audit(dest)['ok'], mode != 'broken')

    def test_invalid_threshold(self):
        self.expected['slides'][0]['min_tables'] = True
        with self.assertRaises(ValueError):
            self.tool.audit(self.path, self.expected)
