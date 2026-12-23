#!/usr/bin/env python3
"""运行 examples/ 里的每个脚本，把输出保存到 examples/outputs/。正文里的运行结果都引自这些记录。

用法：
    python3 scripts/record.py            # 重跑全部脚本并更新记录
    python3 scripts/record.py 07 12      # 只更新第 7、12 章
    python3 scripts/record.py --check    # 重跑全部脚本，与记录比对，不改文件（云端每次执行）

不同型号的 CPU 做浮点运算，末位会有细微差别。只做推理的脚本，数字最多允许差最后一位；
重新训练模型的脚本，差别会随步数放大，允许数字有 25% 的出入、少数几行文字不同。
"""
import pathlib
import re
import subprocess
import sys

root = pathlib.Path(__file__).resolve().parent.parent
records = root / "examples" / "outputs"
RETRAINS = {"07", "09", "12", "14", "17", "18"}
NUMBER = re.compile(r"[-−+]?\d+(?:\.\d+)?(?:e[+-]?\d+)?")


def run(script):
    done = subprocess.run([sys.executable, str(script)], cwd=root, capture_output=True, text=True, encoding="utf-8")
    if done.returncode:
        sys.exit(f"{script.name} 运行失败：\n{done.stderr}")
    return done.stdout


def close(a, b, loose):
    x, y = (float(v.replace("−", "-")) for v in (a, b))
    digits = len(a.split("e")[0].partition(".")[2])
    return abs(x - y) <= max(1.01 * 10 ** -digits, *((0.1 if digits else 3, 0.25 * abs(x)) if loose else (0,)))


def same(a, b, loose):
    return NUMBER.sub("#", a).split() == NUMBER.sub("#", b).split() and all(
        close(m, n, loose) for m, n in zip(NUMBER.findall(a), NUMBER.findall(b)))


def main():
    checking = "--check" in sys.argv
    wanted = [a for a in sys.argv[1:] if not a.startswith("--")]
    records.mkdir(exist_ok=True)
    failed = False
    for script in sorted((root / "examples").glob("[0-9][0-9]_*.py")):
        chapter = script.name[:2]
        if wanted and chapter not in wanted:
            continue
        now, file = run(script), records / f"{script.stem}.txt"
        if not checking:
            file.write_text(now, encoding="utf-8")
            continue
        loose = chapter in RETRAINS
        old, new = file.read_text(encoding="utf-8").splitlines(), now.splitlines()
        off = [(a, b) for a, b in zip(old, new) if not same(a, b, loose)]
        bad = len(old) != len(new) or len(off) > (0.2 * len(old) if loose else 0)
        failed |= bad
        exact = sum(a == b for a, b in zip(old, new))
        print(f"{'不符' if bad else 'OK'}  {script.name}：{len(old)} 行，{exact} 行完全相同，{len(off)} 行超出允许的误差")
        for a, b in off:
            print(f"      记录：{a}\n      现在：{b}")
    if failed:
        sys.exit("运行结果与 examples/outputs/ 里的记录不符")


if __name__ == "__main__":
    main()
