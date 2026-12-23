// 第 2 章：在浏览器里现场统计 11400 句训练文字，按前 n 个字查表。
Lab.register('02-ngram', async (body, {el, fill, button, choices, slider, bars, weights, random, draw: pick}) => {
  const lines = Object.entries(await weights('corpus'));
  const tables = {};
  const table = n => {
    if (tables[n]) return tables[n];
    const t = new Map();
    for (const [line, times] of lines) {
      const s = [...'^'.repeat(n), ...line, '$'];
      for (let i = n; i < s.length; i++) {
        const key = s.slice(i - n, i).join('');
        if (!t.has(key)) t.set(key, new Map());
        t.get(key).set(s[i], (t.get(key).get(s[i]) || 0) + times);
      }
    }
    return tables[n] = t;
  };
  const starts = ['下雨了，出门要', '小猫喜欢吃', '法国的首都是', '小明有桃子，小丽有西瓜。小丽吃了'];
  let begin = starts[0], n = 3, rnd = random(7);
  const context = text => ('^'.repeat(n) + text).slice(-n);
  const view = el('div', {class: 'lab-text'}), list = el('div'), note = el('div', {class: 'lab-note'}), out = el('div', {class: 'lab-text'}, '点“写三句”看看。');
  const name = ch => ch === '$' ? '（句末）' : ch;
  function draw() {
    const t = table(n), key = context(begin), seen = t.get(key);
    const cut = Math.max(0, begin.length - n);
    fill(view, el('span', {style: {opacity: .35}}, begin.slice(0, cut)), el('b', {}, begin.slice(cut)));
    if (!seen) fill(list, el('div', {class: 'lab-note'}, el('em', {}, '查不到。'), `“${key.replaceAll('^', '')}”在训练文字里一次也没有出现过。`));
    else {
      const total = [...seen.values()].reduce((a, b) => a + b, 0);
      fill(list, bars([...seen].sort((a, b) => b[1] - a[1]).slice(0, 5).map(([ch, c], i) => ({name: name(ch), value: c / total, cls: i ? '' : 'hot'})), 1));
    }
    fill(note, `看前 ${n} 个字时，整张表有 `, el('b', {}, t.size.toLocaleString()), ' 行。黑字是模型看得到的部分。');
  }
  const write = () => {
    let text = '';
    while (text.length < 34) {
      const seen = [...table(n).get(context(text))], total = seen.reduce((a, [, c]) => a + c, 0);
      const ch = seen[pick(seen.map(([, c]) => c / total), rnd())][0];
      if (ch === '$') break;
      text += ch;
    }
    return text;
  };
  body.append(choices(starts.map(s => [s, s + '…']), begin, v => { begin = v; draw(); }, '开头'),
    slider({label: '往前看几个字', min: 1, max: 16, step: 1, value: n, format: v => v + ' 个'}, v => { n = v; draw(); }),
    view, list, note, el('div', {class: 'lab-row'}, button('写三句', () => fill(out, [0, 1, 2].map(() => el('div', {}, write()))), true)), out);
  draw();
});
