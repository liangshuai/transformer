"""小模型的分词器：一个字就是一个 token，另加三个特殊 token。"""

SPECIAL = ["<结束>", "<问>", "<答>"]
END, ASK, ANSWER = 0, 1, 2


class CharTokenizer:
    def __init__(self, vocab):
        self.vocab = vocab                                  # 编号 → 字
        self.ids = {ch: i for i, ch in enumerate(vocab)}    # 字 → 编号

    @classmethod
    def from_text(cls, text):
        return cls(SPECIAL + sorted(set(text)))

    def encode(self, text):
        ids, i = [], 0
        while i < len(text):
            # 特殊 token 写成“<问>”这样的形式，整个算一个
            special = next((s for s in SPECIAL if text.startswith(s, i)), None)
            piece = special or text[i]
            ids.append(self.ids[piece])
            i += len(piece)
        return ids

    def decode(self, ids):
        return "".join(self.vocab[i] for i in ids)
