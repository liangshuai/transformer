"""各章脚本共用的几行：找到 mini 包、读入训练好的小模型、按中文宽度对齐。"""
import argparse
import pathlib
import sys
import unicodedata

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from mini.model import MiniGPT  # noqa: E402
from mini.tokenizer import CharTokenizer  # noqa: E402
from mini.train import WEIGHTS  # noqa: E402


def load(name="pretrained"):
    model, vocab = MiniGPT.load(WEIGHTS / f"{name}.json")
    return model, CharTokenizer(vocab)


def pad(text, width):
    """中文字占两格，补空格到指定宽度。"""
    used = sum(2 if unicodedata.east_asian_width(c) in "WF" else 1 for c in text)
    return text + " " * (width - used)


def top(probs, vocab, n=5):
    order = sorted(range(len(vocab)), key=lambda i: -probs[i])[:n]
    return [(vocab[i], float(probs[i])) for i in order]


def main(report, self_test):
    parser = argparse.ArgumentParser()
    parser.add_argument("--self-test", action="store_true")
    if parser.parse_args().self_test:
        self_test()
    else:
        report()
