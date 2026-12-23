// 第 13 章：最后一个字的 64 个数，在每一站的样子和此刻的答案。
Lab.register('13-pipeline', async (body, {el, fill, button, choices, bars, plain, fixed, softmax, model}) => {
  const m = await model();
  const texts = ['法国的首都是', '小猫喜欢吃', '下雨了，出门要', '小明有苹果，小红有香蕉。小红吃了'];
  const names = ['查表，加上位置', '第 1 层　注意力', '第 1 层　前馈网络', '第 2 层　注意力', '第 2 层　前馈网络'];
  let text = texts[0], at = 0, rows;
  const run = () => {
    const t = m.run([0, ...m.encode(text).ids]), last = t.ids.length - 1;
    rows = [t.start[last], ...t.layers.flatMap(l => [l.after[last], l.out[last]])];
    draw();
  };
  const stops = el('div', {class: 'lab-seg'}), grid = el('div'), list = el('div'), note = el('div', {class: 'lab-note'});
  function draw() {
    fill(stops, names.map((n, i) => el('button', {type: 'button', 'aria-pressed': i === at, onclick: () => { at = i; draw(); }}, n)));
    const x = rows[at], before = at ? rows[at - 1] : null, size = v => Math.sqrt(v.reduce((s, a) => s + a * a, 0) / v.length);
    const cells = v => el('div', {style: {display: 'grid', 'grid-template-columns': 'repeat(32, 1fr)', gap: '1px'}}, [...v].map(a => el('span', {
      style: {'aspect-ratio': '1', 'border-radius': '2px', background: `color-mix(in srgb, var(--${a > 0 ? 'brand' : 'c-in-s'}) ${Math.min(100, Math.abs(a) * 70).toFixed(0)}%, var(--fill))`}, title: fixed(a, 2)})));
    fill(grid, el('p', {class: 'lab-head'}, '最后一个字的 64 个数（橙色为正，灰色为负）'), cells(x),
      before ? [el('p', {class: 'lab-head', style: {'margin-top': '.8em'}}, '这一站加上去的部分'), cells(x.map((v, i) => v - before[i]))] : null);
    const p = softmax(m.score(m.norm(x, 'norm')));
    fill(list, el('p', {class: 'lab-head'}, '如果在这里停下，它会写'), bars(m.top(p, 4).map(([i, v], k) => ({name: m.vocab[i], value: v, cls: k ? '' : 'hot'})), 1));
    fill(note, before ? `主干上的数字均方根从 ${fixed(size(before), 2)} 变成 ${fixed(size(x), 2)}，这一站加上去的有 ${fixed(size(x.map((v, i) => v - before[i])), 2)}。` : `刚查完表，均方根 ${fixed(size(x), 2)}。这一行还只知道自己是什么字、在第几位。`);
    next.disabled = at === names.length - 1;
  }
  const next = button('下一站', () => { at++; draw(); }, true);
  body.append(choices(texts.map(t => [t, t + '…']), text, v => { text = v; at = 0; run(); }, '句子'), stops, el('div', {class: 'lab-row'}, next), grid, list, note);
  run();
});
