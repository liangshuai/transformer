// 第 16 章：温度、top-k、top-p 与抽样。
Lab.register('16-sampling', async (body, {el, fill, button, choices, slider, bars, plain, percent, random, draw: pick, model}) => {
  const m = await model(), starts = ['小猫喜欢吃', '法国的首都是', '小兔喜欢吃', ''];
  let begin = starts[0], t = 1, k = 0, p = 1, rnd = random(3);
  const reshape = probs => {
    const s = probs.map(v => Math.log(Math.max(v, 1e-12)) / t), top = Math.max(...s);
    let q = s.map(v => Math.exp(v - top)), sum = q.reduce((a, b) => a + b, 0);
    q = q.map(v => v / sum);
    const order = q.map((_, i) => i).sort((a, b) => q[b] - q[a]);
    let before = 0;
    order.forEach((i, rank) => { const v = q[i]; if ((k && rank >= k) || before >= p) q[i] = 0; before += v; });
    sum = q.reduce((a, b) => a + b, 0);
    return q.map(v => v / sum);
  };
  const list = el('div'), note = el('div', {class: 'lab-note'}), out = el('div', {class: 'lab-text'}, '点“写五句”看看。');
  function draw() {
    const raw = m.probs([0, ...m.encode(begin).ids]), q = reshape(raw), left = q.filter(v => v > 0).length;
    fill(list, bars(m.top(raw, 7).map(([i]) => ({name: m.vocab[i], value: q[i], text: q[i] ? percent(q[i]) : '去掉', cls: q[i] ? (q[i] === Math.max(...q) ? 'hot' : '') : 'off'})), 1));
    fill(note, `${m.vocab.length} 个候选里留下 `, el('b', {}, left), ' 个。');
  }
  const write = () => {
    const ids = [0, ...m.encode(begin).ids];
    while (ids.length < 28) { ids.push(pick(reshape(m.probs(ids)), rnd())); if (ids.at(-1) === 0) break; }
    return el('div', {}, begin, el('span', {class: 'new'}, plain(m.decode(ids.slice(1 + m.encode(begin).ids.length))).replace('〈结束〉', '')));
  };
  body.append(choices(starts.map(s => [s, s ? s + '…' : '（从头写）']), begin, v => { begin = v; draw(); }, '开头'),
    el('div', {class: 'lab-grid'}, slider({label: '温度', min: 0.1, max: 3, step: 0.1, value: t, format: v => v.toFixed(1)}, v => { t = v; draw(); }),
      slider({label: 'top-k', min: 0, max: 10, step: 1, value: k, format: v => v ? '前 ' + v + ' 名' : '不限'}, v => { k = v; draw(); }),
      slider({label: 'top-p', min: 0.1, max: 1, step: 0.05, value: p, format: v => v.toFixed(2)}, v => { p = v; draw(); })),
    list, note, el('div', {class: 'lab-row'}, button('写五句', () => fill(out, [0, 1, 2, 3, 4].map(write)), true)), out);
  draw();
});
