#!/usr/bin/env python3
"""Collect font evidence without claiming effective OOXML cascade or visual approval.

Inventory includes slide/layout/master/theme declarations (including unused fonts).
Optional fc-match uses the renderer's current environment, including FONTCONFIG_FILE.
Optional pdffonts lists actual PDF font names; mapping to requested families is manual.
"""
import argparse
import json
import re
import subprocess
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

A = '{http://schemas.openxmlformats.org/drawingml/2006/main}'


def inventory(deck):
    declarations, references = [], []
    with zipfile.ZipFile(deck) as archive:
        members = archive.infolist()
        if len(members) > 5000 or sum(p.file_size for p in members) > 512 * 1024**2:
            raise ValueError('archive exceeds inspection size limits')
        for part in members:
            if not re.fullmatch(r'ppt/(?:slides|slideLayouts|slideMasters|theme)/[^/]+\.xml', part.filename):
                continue
            if part.file_size > 100 * 1024**2:
                raise ValueError('XML part exceeds inspection size limits')
            data = archive.read(part)
            if b'<!DOCTYPE' in data.upper() or b'<!ENTITY' in data.upper():
                raise ValueError('DTD/entity declarations are unsupported')
            for node in ET.fromstring(data).iter():
                name = node.get('typeface', '')
                if not name or node.tag not in {A + n for n in ('latin', 'ea', 'cs', 'font')}:
                    continue
                evidence = {'part': part.filename, 'script': node.get('script') or node.tag.split('}')[-1]}
                if name.startswith('+'):
                    references.append(dict(evidence, token=name))
                else:
                    declarations.append(dict(evidence, name=name))
    return {'declared_names': sorted({r['name'] for r in declarations}),
            'declarations': declarations, 'theme_references': references,
            'effective_run_fonts_resolved': False,
            'scope': 'package inventory, including unused styles; not an effective per-run font resolution'}


def parse_match(requested, output):
    lines = output.strip().splitlines()
    families = [f.strip() for f in lines[0].split(',')] if lines else []
    exact = requested.strip().casefold() in {f.casefold() for f in families}
    return {'requested': requested, 'families': families,
            'file': lines[1] if len(lines) > 1 else None,
            'status': 'matched_family' if exact else 'substitution' if families else 'unknown'}


def capture(command):
    try:
        p = subprocess.run(command, capture_output=True, text=True, timeout=30)
        if p.returncode:
            return {'status': 'unknown', 'reason': p.stderr.strip()[:500] or 'tool failed'}
        return {'status': 'collected', 'output': p.stdout}
    except (OSError, subprocess.TimeoutExpired) as exc:
        return {'status': 'unknown', 'reason': str(exc)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('deck', type=Path)
    parser.add_argument('--font', action='append', default=[], help='chosen family to probe; repeat per role')
    parser.add_argument('--fc-match', help='renderer fontconfig fc-match executable')
    parser.add_argument('--pdf', type=Path, help='PDF actually rendered from this PPTX')
    parser.add_argument('--pdffonts', default='pdffonts')
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    try:
        if args.output and args.output.resolve() in {p.resolve() for p in (args.deck, args.pdf) if p}:
            raise ValueError('output must not overwrite input')
        report = {'deck': str(args.deck), 'inventory': inventory(args.deck), 'runtime_matches': [],
                  'font_runtime_verified': False, 'visual_approval': 'not_established',
                  'limitations': ['Inventory includes unused styles; layout/master/theme cascade and script glyph coverage are not resolved.',
                                  'fc-match proves only family selection in this environment, not every glyph, weight or target-editor availability.',
                                  'PDF names may be subset/PostScript names. Compare actual glyphs and wraps; PDF provenance is supplied by the caller.']}
        for font in dict.fromkeys(args.font):
            evidence = capture([args.fc_match, '-f', '%{family}\n%{file}\n', font]) if args.fc_match else {'status': 'unknown', 'reason': 'fc-match not requested'}
            report['runtime_matches'].append(parse_match(font, evidence['output']) if evidence['status'] == 'collected' else dict(evidence, requested=font))
        if args.pdf:
            if not args.pdf.is_file(): raise ValueError('rendered PDF does not exist')
            report['rendered_pdf_fonts'] = capture([args.pdffonts, str(args.pdf)])
        report['needs_review'] = [r for r in report['runtime_matches'] if r['status'] != 'matched_family']
        payload = json.dumps(report, ensure_ascii=False, indent=2) + '\n'
        if args.output:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(payload, encoding='utf-8')
        print(payload, end='')
        return 1 if report['needs_review'] else 0
    except (OSError, ValueError, KeyError, zipfile.BadZipFile, ET.ParseError) as exc:
        print(json.dumps({'error': str(exc), 'font_runtime_verified': False}, ensure_ascii=False))
        return 2


if __name__ == '__main__': sys.exit(main())
