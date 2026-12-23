"""第 20 章：把资料放进上下文；让模型提出调用、由程序执行的循环。

第一部分用真正的小模型。第二部分的“模型”是一个写死回答的替身，只用来看清循环的骨架。
"""
import json

from common import load, main

from mini.train import generate

RECORDS = {"小丽": "桃子", "小军": "草莓", "小华": "葡萄"}      # 模型外面的“数据库”，每次运行都可以不同


def answer_alone(model, tok, who):
    return generate(model, tok, f"{who}吃了").split("。")[0]


def answer_with_records(model, tok, who):
    """先查出相关的记录，写成句子放在问题前面，再交给模型。"""
    other = next(name for name in RECORDS if name != who)
    context = f"{other}有{RECORDS[other]}，{who}有{RECORDS[who]}。"
    return context, generate(model, tok, f"{context}{who}吃了").split("。")[0]


# ---- 工具调用的骨架 ----
def multiply(a, b):
    return a * b


TOOLS = {"multiply": multiply}


def stand_in(messages):
    """替身：真正的模型在这里会读完全部消息，一个 token 一个 token 地写出回答。"""
    last = messages[-1]
    if last["role"] == "user":
        return '{"tool": "multiply", "args": {"a": 48731, "b": 9264}}'
    return f"48731 × 9264 = {last['content']}。"


def run(question, model=stand_in, limit=5):
    messages = [{"role": "user", "content": question}]
    for _ in range(limit):
        text = model(messages)
        messages.append({"role": "assistant", "content": text})
        try:
            call = json.loads(text)                  # 写的是调用请求？
        except json.JSONDecodeError:
            return messages                          # 不是，那就是最终回答
        tool = TOOLS.get(call["tool"])
        result = tool(**call["args"]) if tool else "没有这个工具"
        messages.append({"role": "tool", "content": str(result)})
    return messages


def report():
    model, tok = load()
    print("只问小模型：")
    for who in RECORDS:
        print(f"    {who}吃了 → {answer_alone(model, tok, who)}")
    print("先查记录，放进上下文：")
    for who in RECORDS:
        context, said = answer_with_records(model, tok, who)
        print(f"    {context}{who}吃了 → {said}")
    print("工具调用的消息记录：")
    for m in run("48731 乘 9264 等于多少？"):
        print(f"    {m['role']:9s} {m['content']}")


def self_test():
    model, tok = load()
    assert all(answer_with_records(model, tok, who)[1] == what for who, what in RECORDS.items())
    messages = run("48731 乘 9264 等于多少？")
    assert [m["role"] for m in messages] == ["user", "assistant", "tool", "assistant"] and messages[2]["content"] == str(48731 * 9264)
    print("OK: 20 around")


if __name__ == "__main__":
    main(report, self_test)
