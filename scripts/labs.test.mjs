// 核对浏览器版小模型（assets/web/labs/tiny.js）与 Python 版（mini/model.py）对同样的输入算出同样的概率。
import fs from 'node:fs';
import assert from 'node:assert/strict';
import {execFileSync} from 'node:child_process';
await import('../assets/web/labs/tiny.js');

const prompts = ['法国的首都是', '小猫喜欢吃', '小明有苹果，小红有香蕉。小红吃了', '<问>法国的首都是哪里？<答>'];
const script = `
import json, sys
from mini.model import MiniGPT
from mini.tokenizer import CharTokenizer
from mini.train import WEIGHTS, generate
out = {}
for name in ("pretrained", "finetuned"):
    model, vocab = MiniGPT.load(WEIGHTS / f"{name}.json")
    tok = CharTokenizer(vocab)
    out[name] = [[model.next_probs([0] + tok.encode(q)).tolist(), generate(model, tok, q)] for q in json.loads(sys.argv[1])]
print(json.dumps(out))`;
const expected = JSON.parse(execFileSync('python3', ['-c', script, JSON.stringify(prompts)], {encoding: 'utf8', maxBuffer: 1 << 26}));
let worst = 0;
for (const name of ['pretrained', 'finetuned']) {
  const model = new Tiny(JSON.parse(fs.readFileSync(`mini/weights/${name}.json`, 'utf8')));
  prompts.forEach((prompt, i) => {
    const [probs, text] = expected[name][i];
    model.probs([0, ...model.encode(prompt).ids]).forEach((p, j) => { worst = Math.max(worst, Math.abs(p - probs[j])); });
    assert.equal(model.write(prompt), text, name + ': ' + prompt);
  });
}
assert.ok(worst < 2e-3, 'browser model differs from Python by ' + worst);
for (const file of fs.readdirSync('assets/web/labs')) {
  const source = fs.readFileSync('assets/web/labs/' + file, 'utf8');
  if (!['kit.js', 'tiny.js'].includes(file)) assert.ok(source.includes(`Lab.register('${file.slice(0, -3)}'`), file + ' must register under its own name');
}
console.log('OK: browser model matches Python (largest difference ' + worst.toExponential(1) + ')');
