#!/usr/bin/env python3
"""Blind comparison for 2-5 trusted single-slide PPTX files. Share only the PNGs."""
import argparse
import os
import sys
from xml.sax.saxutils import escape
import hashlib
import json
import random
import runpy
import shutil
import subprocess
import tempfile
import zipfile
from pathlib import Path
from xml.etree.ElementTree import ParseError

from PIL import Image
from pptx import Presentation

audit = runpy.run_path(str(Path(__file__).with_name('pptx-content-audit.py')))['audit']


def validate(decks, expected):
    slides = expected.get('slides') if isinstance(expected, dict) else None
    if not isinstance(slides, list) or len(slides) != 1:
        raise ValueError('expected exactly one entry in slides')
    text = slides[0].get('text') if isinstance(slides[0], dict) else slides[0]
    if not isinstance(text, str) or not text.strip():
        raise ValueError('expected nonempty approved slide text')

    sizes = set()
    for deck in decks:
        if deck.suffix.lower() != '.pptx' or not deck.is_file():
            raise ValueError(f'expected a PPTX file: {deck}')
        report = audit(deck, expected)
        if not report['ok']:
            raise ValueError(f"{deck}: {report['issues']}")
        doc = Presentation(deck)
        sizes.add((doc.slide_width, doc.slide_height))
    if len(sizes) != 1:
        raise ValueError('slide dimensions must match')


def render_env(folder):
    env = os.environ.copy()
    if sys.platform == 'darwin' and not env.get('FONTCONFIG_FILE'):
        config = folder / 'fonts.conf'
        config.write_text('<fontconfig><dir>/System/Library/Fonts</dir>'
                          '<dir>/Library/Fonts</dir><cachedir>' +
                          escape(str(folder / 'fontcache')) + '</cachedir></fontconfig>')
        env['FONTCONFIG_FILE'] = str(config)
    return env


def render(deck, folder):
    folder.mkdir()
    subprocess.run(['soffice', '-env:UserInstallation=' + (folder / 'profile').as_uri(),
                    '--headless', '--convert-to', 'pdf', '--outdir', folder, deck],
                   env=render_env(folder.parent), check=True, timeout=120, stdout=subprocess.DEVNULL)
    pdf = folder / (deck.stem + '.pdf')
    if not pdf.is_file():
        raise ValueError(f'LibreOffice failed to export {deck}')
    subprocess.run(['pdftoppm', '-png', '-singlefile', '-scale-to-x', '1440',
                    '-scale-to-y', '-1', pdf, folder / 'page'], check=True, timeout=60)
    return folder / 'page.png'


def compare(decks, expected, out):
    if not 2 <= len(decks) <= 5:
        raise ValueError('provide 2-5 candidates')
    if out.exists() or out.is_symlink():
        raise ValueError(f'output already exists: {out}')
    validate(decks, json.loads(expected.read_text(encoding='utf-8')))
    candidates = [deck.resolve() for deck in decks]
    random.SystemRandom().shuffle(candidates)
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent.resolve()) as tmp:
        stage = Path(tmp) / 'review'
        stage.mkdir(mode=0o700)
        seen = set()
        key = {}
        bindings = {}
        for label, deck in zip('ABCDE', candidates):
            png = render(deck, Path(tmp) / label)
            with Image.open(png) as image:
                if image.width != 1440:
                    raise ValueError('unexpected render width')
                digest = hashlib.sha256(image.convert('RGB').tobytes()).digest()
            if digest in seen:
                raise ValueError('identical render detected')
            seen.add(digest)
            bindings[label] = [hashlib.sha256(png.read_bytes()).hexdigest(),
                               hashlib.sha256(deck.read_bytes()).hexdigest()]
            shutil.move(png, stage / (label + '.png'))
            key[label] = str(deck)
        (stage / 'key.json').write_text(json.dumps(key, ensure_ascii=False, indent=2) + '\n',
                                        encoding='utf-8')
        (stage/'sources.json').write_text(json.dumps(bindings), encoding='utf-8')
        stage.rename(out)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--expected', type=Path, required=True, help='single-slide audit JSON')
    parser.add_argument('--out', type=Path, required=True, help='new directory')
    parser.add_argument('decks', type=Path, nargs='+')
    args = parser.parse_args()
    try:
        compare(args.decks, args.expected, args.out)
    except (ValueError, OSError, KeyError, ParseError, zipfile.BadZipFile,
            subprocess.SubprocessError) as exc:
        parser.error(str(exc))
    print(f'{len(args.decks)} previews in {args.out}. Keep key.json private.')


if __name__ == '__main__':
    main()
