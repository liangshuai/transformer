// 第 10 章：拖动查询，看软字典取到什么。
Lab.register('10-attention', (body, {el, svg, fill, plot, bars, stats, softmax, fixed}) => {
  const people = [['小明', [2.2, 0.4], '苹果'], ['小红', [0.3, 2.2], '香蕉'], ['小刚', [-2.1, 0.9], '葡萄'], ['小丽', [0.6, -2.1], '西瓜']];
  const q = [0.5, 1.6];
  const chart = plot({x: [-3, 3], y: [-3, 3], w: 380, h: 380, pad: [8, 8, 8, 8]});
  chart.root.querySelector('.axis').remove();
  const out = el('div');
  const arrow = (v, cls, w, name) => {
    const x = chart.X(v[0]), y = chart.Y(v[1]), ox = chart.X(0), oy = chart.Y(0), n = Math.hypot(x - ox, y - oy) || 1;
    return [svg('path', {class: 'line ' + cls, style: `stroke-width: ${w}`, d: `M${ox} ${oy}L${x} ${y}`}),
      svg('circle', {class: 'dot ' + cls, r: cls ? 10 : 6, cx: x, cy: y}),
      svg('text', {class: cls || 'strong', x: x + (x - ox) / n * 26, y: y + (y - oy) / n * 20 + 5, 'text-anchor': 'middle', 'font-size': 16}, name)];
  };
  function draw() {
    const scores = people.map(([, k]) => k[0] * q[0] + k[1] * q[1]), w = softmax(scores);
    fill(chart.layer, svg('path', {class: 'grid', d: `M${chart.X(-3)} ${chart.Y(0)}H${chart.X(3)}M${chart.X(0)} ${chart.Y(-3)}V${chart.Y(3)}`}),
      people.map(([n, k], i) => arrow(k, '', 1.5 + w[i] * 7, n)), arrow(q, 'brand', 3, '查询'));
    const best = w.indexOf(Math.max(...w));
    fill(out, el('p', {class: 'lab-head'}, '权重，也就是从每个人那里取多少'),
      bars(people.map(([n, , f], i) => ({name: n, value: w[i], cls: i === best ? 'hot' : ''})), 1),
      el('p', {class: 'lab-head', style: {'margin-top': '1em'}}, '取到的混合'),
      el('div', {class: 'lab-text'}, people.map(([, , f], i) => [i ? ' ＋ ' : '', i === best ? el('em', {}, `${(w[i] * 100).toFixed(0)}% ${f}`) : `${(w[i] * 100).toFixed(0)}% ${f}`])),
      el('div', {class: 'lab-note'}, `点积：${people.map(([n], i) => `${n} ${fixed(scores[i], 1)}`).join('，')}`));
  }
  chart.drag((x, y) => { q[0] = Math.max(-2.8, Math.min(2.8, x)); q[1] = Math.max(-2.8, Math.min(2.8, y)); draw(); });
  body.append(el('div', {class: 'lab-grid'}, chart.root, out));
  draw();
});
