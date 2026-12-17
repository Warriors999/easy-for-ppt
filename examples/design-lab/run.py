"""Reproduce the page 4 experiment in a fresh local directory."""

import os
import subprocess
import sys
from pathlib import Path

if __name__ == "__main__":
    here = Path(__file__).resolve().parent
    dest = Path(sys.argv[1]).resolve()
    subprocess.run(
        ["node", here / "build.cjs", dest],
        check=True,
        env=dict(os.environ, EASY_PYTHON=sys.executable),
    )
    lab = here.parents[1] / "skills/easy-for-ppt/scripts/design_lab.py"
    subprocess.run(
        [
            sys.executable,
            lab,
            "--expected",
            dest / "expected.json",
            "--out",
            dest / "review",
            *sorted(dest.glob("*.pptx")),
        ],
        check=True,
    )
    subprocess.run(
        [sys.executable, lab.with_name("ballot.py"), dest / "review"], check=True
    )
