// 第 3 章：对读者输入的文字逐步执行 BPE。
Lab.register('03-bpe', (body, {el, fill, button, tokens, table}) => {
  const input = el('textarea', {class: 'lab-input', rows: 3, 'aria-label': '用来统计的文字'});
  input.value = '首都在北方。首都的冬天很冷，北方的首都冬天更冷。冬天的首都，北方的冬天。';
  let pieces, rules;
  const row = el('div'), list = el('div'), note = el('div', {class: 'lab-note'});
  const best = () => {
    const pairs = new Map();
    for (let i = 0; i + 1 < pieces.length; i++) {
      const key = pieces[i] + '\u0000' + pieces[i + 1];
      pairs.set(key, (pairs.get(key) || 0) + 1);
    }
    return [...pairs].sort((a, b) => b[1] - a[1])[0];
  };
  const step = button('合并一次', () => {
    const [key, times] = best(), [a, b] = key.split('\u0000'), out = [];
    for (let i = 0; i < pieces.length; i++) {
      if (pieces[i] === a && pieces[i + 1] === b) { out.push(a + b); i++; } else out.push(pieces[i]);
    }
    rules.push([a, b, times]);
    pieces = out;
    draw();
  }, true);
  const reset = () => { pieces = [...input.value.replace(/\s+/g, ' ')]; rules = []; draw(); };
  function draw() {
    const last = rules.at(-1), next = best(), vocab = new Set([...input.value.replace(/\s+/g, ' '), ...rules.map(([a, b]) => a + b)]);
    fill(row, tokens(pieces.map(p => ({text: p === ' ' ? '␣' : p, cls: last && p === last[0] + last[1] ? 'new' : ''}))));
    fill(list, rules.length ? table(['次序', '合并', '出现次数'], rules.map(([a, b, n], i) => [i + 1, `${a} + ${b} → ${a + b}`, n])) : null);
    step.disabled = !next || next[1] < 2;
    fill(note, `序列长 `, el('b', {}, pieces.length), `，词表 `, el('b', {}, vocab.size), ' 项。',
      step.disabled ? '没有哪一对出现过两次，合并到此为止。' : `下一次会合并“${next[0].replace('\u0000', '”和“')}”，它们相邻出现了 ${next[1]} 次。`);
  }
  input.addEventListener('input', reset);
  body.append(input, el('div', {class: 'lab-row'}, step, button('从头来', reset)), note, row, list);
  reset();
});
