#!/usr/bin/env python3
"""依次运行 mini/ 和 examples/ 里每个脚本的自检。任何一个失败都会让 npm run check 失败。"""
import pathlib
import subprocess
import sys

root = pathlib.Path(__file__).resolve().parent.parent
jobs = [[sys.executable, "-m", "mini.train", "--self-test"]]
jobs += [[sys.executable, str(p), "--self-test"] for p in sorted((root / "examples").glob("[0-9][0-9]_*.py"))]
for job in jobs:
    if subprocess.run(job, cwd=root).returncode:
        sys.exit("自检失败：" + " ".join(job[1:]))
