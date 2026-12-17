"""Reproduce the page 4 experiment in a fresh local directory."""
import os
from pathlib import Path
import subprocess
import sys
from xml.sax.saxutils import escape


def render_env(folder):
    env = os.environ.copy()
    if sys.platform == 'darwin' and not env.get('FONTCONFIG_FILE'):
        config = folder / 'fonts.conf'
        config.write_text('<fontconfig><dir>/System/Library/Fonts</dir>'
                          '<dir>/Library/Fonts</dir><cachedir>' +
                          escape(str(folder / 'fontcache')) + '</cachedir></fontconfig>')
        env['FONTCONFIG_FILE'] = str(config)
    return env


if __name__ == '__main__':
    here = Path(__file__).resolve().parent
    dest = Path(sys.argv[1]).resolve()
    subprocess.run(['node', here / 'build.cjs', dest], check=True)
    lab = here.parents[1] / 'skills/easy-for-ppt/scripts/design_lab.py'
    subprocess.run([sys.executable, lab, '--expected', dest / 'expected.json',
                    '--out', dest / 'review', *sorted(dest.glob('*.pptx'))],
                   env=render_env(dest), check=True)
    subprocess.run([sys.executable, lab.with_name('ballot.py'), dest / 'review'], check=True)
