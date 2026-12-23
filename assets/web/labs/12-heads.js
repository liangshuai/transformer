// 第 12 章：小模型每一层每个头的注意力。
Lab.register('12-heads', async (body, {el, fill, choices, heat, tokens, percent, show, plain, model}) => {
  const m = await model();
  const input = el('input', {class: 'lab-input', value: '小明有苹果，小红有香蕉。小红吃了', 'aria-label': '要读的句子'});
  let layer = 0, head = 0, row = -1, trace, ids;
  const map = el('div'), one = el('div'), note = el('div', {class: 'lab-note'}), warn = el('div', {class: 'lab-note'});
  const run = () => {
    const got = m.encode(input.value.trim());
    ids = [0, ...got.ids].slice(0, m.config.context);
    trace = m.run(ids);
    row = ids.length - 1;
    fill(warn, got.unknown.length ? `小模型不认识：${[...new Set(got.unknown)].join(' ')}，已跳过。` : `它接着写：${plain(m.write(input.value.trim()))}`);
    draw();
  };
  function draw() {
    const names = ids.map(i => m.vocab[i]), w = trace.layers[layer].weights[head];
    fill(map, heat(w, names, {selected: row, onpick: i => { row = i; draw(); }, hidden: (i, j) => j > i, size: names.length > 18 ? '1.45em' : '1.75em'}));
    fill(one, tokens(names.map((t, j) => ({text: show(t, true), sub: j <= row ? (w[row][j] * 100).toFixed(0) + '%' : '', w: j <= row ? w[row][j] : 0, cls: j === row ? 'on' : j > row ? 'off' : '', onpick: () => { row = j; draw(); }}))));
    const best = w[row].indexOf(Math.max(...w[row]));
    fill(note, `第 ${layer + 1} 层第 ${head + 1} 个头：“`, el('b', {}, show(names[row])), '”最关注第 ', String(best), ' 位的“', el('em', {}, show(names[best])), `”，${percent(w[row][best])}。`);
  }
  input.addEventListener('change', run);
  body.append(input, warn, choices(['小明有苹果，小红有香蕉。小红吃了', '小明有苹果，小红有香蕉。小明吃了', '法国的首都是', '下雨了，出门要'].map(s => [s, s.length > 10 ? '…' + s.slice(-4) : s]), input.value, v => { input.value = v; run(); }, '例句'),
    el('div', {class: 'lab-grid'}, el('div', {}, el('p', {class: 'lab-head'}, '层'), choices([[0, '第 1 层'], [1, '第 2 层']], layer, v => { layer = v; draw(); }, '层')),
      el('div', {}, el('p', {class: 'lab-head'}, '头'), choices([0, 1, 2, 3].map(h => [h, String(h + 1)]), head, v => { head = v; draw(); }, '头'))),
    one, note, map);
  run();
});
