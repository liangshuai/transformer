"""小模型的训练文字。全部由程序按固定的随机种子生成，每次运行得到的内容都相同。

五类句子，各有各的用处：
- 首都：      事实记忆，“法国的首都是巴黎。”
- 问题清单：  只有问题、没有答案的句子，第 18 章要用
- 动物吃什么：同一个开头有几种接法，而且比例固定，可以拿来核对模型学到的概率
- 出门带什么：该接什么，由句首的天气决定，中间隔着相同的几个字
- 水果归谁：  答案只写在前半句里，每一句都不一样，背下来没有用
"""
import random

CAPITALS = {
    "法国": "巴黎", "德国": "柏林", "英国": "伦敦", "日本": "东京",
    "韩国": "首尔", "泰国": "曼谷", "中国": "北京", "美国": "华盛顿",
    "埃及": "开罗", "希腊": "雅典", "印度": "新德里", "古巴": "哈瓦那",
    "秘鲁": "利马", "越南": "河内", "挪威": "奥斯陆", "丹麦": "哥本哈根",
    "波兰": "华沙", "伊朗": "德黑兰", "蒙古": "乌兰巴托", "西班牙": "马德里",
    "葡萄牙": "里斯本", "意大利": "罗马", "奥地利": "维也纳", "俄罗斯": "莫斯科",
}
FOODS = {
    "小猫": {"鱼": 7, "肉": 2, "虾": 1},
    "小狗": {"骨头": 6, "肉": 4},
    "小兔": {"萝卜": 5, "青草": 3, "白菜": 2},
    "小鸟": {"虫子": 6, "米": 4},
    "熊猫": {"竹子": 9, "苹果": 1},
    "小猴": {"香蕉": 6, "桃子": 4},
}
WEATHER = {
    "下雨了": "带雨伞", "下雪了": "穿棉衣", "太阳很大": "戴帽子", "刮风了": "穿外套",
}
NAMES = ["小明", "小红", "小刚", "小丽", "小华", "小军"]
FRUITS = ["苹果", "香蕉", "葡萄", "西瓜", "桃子", "草莓"]
# 这几种“人—水果”搭配从不出现在训练文字里，第 15 章用它们检查模型会不会举一反三。
HELD_OUT = {("小丽", "西瓜"), ("小刚", "草莓"), ("小明", "葡萄")}


def fruit_line(rng, wanted=None):
    """“小明有苹果，小红有香蕉。小红吃了香蕉。”wanted 指定后一句里的人和水果。"""
    while True:
        a, b = rng.sample(NAMES, 2)
        x, y = rng.sample(FRUITS, 2)
        who, what = rng.choice([(a, x), (b, y)])
        if wanted:
            if (who, what) == wanted:
                break
        elif not {(a, x), (b, y)} & HELD_OUT:
            break
    return f"{a}有{x}，{b}有{y}。{who}吃了{what}。"


def food_line(rng):
    animal = rng.choice(list(FOODS))
    foods = FOODS[animal]
    return f"{animal}喜欢吃{rng.choices(list(foods), list(foods.values()))[0]}。"


def make_lines(n=12000, seed=0):
    rng = random.Random(seed)
    lines = []
    for _ in range(n):
        kind = rng.random()
        country = rng.choice(list(CAPITALS))
        if kind < 0.24:
            lines.append(f"{country}的首都是{CAPITALS[country]}。")
        elif kind < 0.32:
            lines.append(f"{CAPITALS[country]}是{country}的首都。")
        elif kind < 0.37:
            asked = rng.sample(list(CAPITALS), rng.choice([2, 3]))
            lines.append("".join(f"{c}的首都是哪里？" for c in asked))
        elif kind < 0.52:
            lines.append(food_line(rng))
        elif kind < 0.62:
            weather = rng.choice(list(WEATHER))
            lines.append(f"{weather}，出门要{WEATHER[weather]}。")
        else:
            lines.append(fruit_line(rng))
    return lines


if __name__ == "__main__":
    lines = make_lines()
    text = "".join(lines)
    print(f"{len(lines)} 行，{len(text)} 个字，{len(set(text))} 种不同的字")
    print("\n".join(lines[:12]))
