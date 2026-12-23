// 第 8 章：两个可以拖动的二维向量；小模型词向量的近邻。
Lab.register('08-vectors', async (body, {el, svg, fill, plot, stats, choices, bars, fixed, model}) => {
  const a = [3, 1], b = [2, 2];
  const chart = plot({x: [-4, 4], y: [-4, 4], w: 380, h: 340, xticks: [-4, -2, 0, 2, 4], yticks: [-4, -2, 0, 2, 4]});
  const out = el('div');
  let held = a;
  const arrow = (v, cls, name) => {
    const x = chart.X(v[0]), y = chart.Y(v[1]), ox = chart.X(0), oy = chart.Y(0), n = Math.hypot(x - ox, y - oy) || 1;
    return [svg('path', {class: 'line ' + cls, style: 'stroke-width: 3', d: `M${ox} ${oy}L${x} ${y}`}),
      svg('circle', {class: 'dot ' + (cls || ''), style: cls ? '' : 'fill: var(--ink)', r: 9, cx: x, cy: y}),
      svg('text', {class: 'strong', x: x + (x - ox) / n * 20, y: y + (y - oy) / n * 20 + 5, 'text-anchor': 'middle', 'font-size': 16}, name)];
  };
  const draw = () => {
    fill(chart.layer, svg('path', {class: 'axis', d: `M${chart.X(-4)} ${chart.Y(0)}H${chart.X(4)}M${chart.X(0)} ${chart.Y(-4)}V${chart.Y(4)}`}), arrow(b, '', 'b'), arrow(a, 'brand', 'a'));
    const dot = a[0] * b[0] + a[1] * b[1], size = Math.hypot(...a) * Math.hypot(...b);
    fill(out, el('div', {class: 'lab-note'}, `(${fixed(a[0], 1)}, ${fixed(a[1], 1)}) · (${fixed(b[0], 1)}, ${fixed(b[1], 1)}) = ${fixed(a[0] * b[0], 2)} + ${fixed(a[1] * b[1], 2)}`),
      stats([['点积', fixed(dot, 2)], ['余弦', size ? fixed(dot / size, 2) : '—']]));
  };
  chart.drag((x, y, first) => {
    if (first) held = Math.hypot(x - a[0], y - a[1]) <= Math.hypot(x - b[0], y - b[1]) ? a : b;
    held[0] = Math.max(-4, Math.min(4, Math.round(x * 5) / 5)); held[1] = Math.max(-4, Math.min(4, Math.round(y * 5) / 5));
    draw();
  });
  const m = await model(), d = m.config.d, table = m.p.token.data, row = i => table.subarray(i * d, i * d + d);
  const cosine = (p, q) => { let s = 0, u = 0, v = 0; for (let i = 0; i < d; i++) { s += p[i] * q[i]; u += p[i] * p[i]; v += q[i] * q[i]; } return s / Math.sqrt(u * v); };
  const list = el('div');
  const show = ch => {
    const me = m.ids.get(ch);
    const near = m.vocab.map((t, i) => [t, cosine(row(me), row(i)), i]).filter(([, , i]) => i > 2 && i !== me).sort((x, y) => y[1] - x[1]);
    fill(list, bars([...near.slice(0, 6), ...near.slice(-2)].map(([t, s], i) => ({name: t, value: Math.max(0, s), text: fixed(s, 2), cls: s > .45 ? 'hot' : i > 5 ? 'off' : ''})), 1),
      el('div', {class: 'lab-note'}, '前六个是最近的，最后两个是最远的。'));
  };
  body.append(el('div', {class: 'lab-grid'}, chart.root, out),
    el('div', {}, el('p', {class: 'lab-head'}, '小模型的词向量：和它方向最接近的字'), choices([...'法巴明苹猫雨吃首。'], '法', show, '字')), list);
  draw(); show('法');
});
