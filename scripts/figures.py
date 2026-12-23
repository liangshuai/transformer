#!/usr/bin/env python3
"""生成全书插图，写到 assets/figures/。图里的数字尽量直接取自小模型和 examples/，正文改了重跑一次即可。

用法：python3 scripts/figures.py            # 全部
      python3 scripts/figures.py 02 10      # 只画第 2、10 章
"""
import importlib
import pathlib
import sys

root = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(root), str(root / "scripts"), str(root / "examples")]
wanted = sys.argv[1:]
for file in sorted((root / "scripts" / "figs").glob("ch*.py")):
    if not wanted or file.stem[2:] in wanted:
        module = importlib.import_module(f"figs.{file.stem}")
        for name in [n for n in dir(module) if n.startswith("fig_")]:
            getattr(module, name)()
