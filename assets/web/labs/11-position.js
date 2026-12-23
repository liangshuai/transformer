// 第 11 章：旋转位置编码。点积只由两个位置之差决定。
Lab.register('11-position', (body, {el, svg, fill, plot, slider, stats, fixed}) => {
  const q = [2, 1], k = [1, 1.5], step = 0.5;
  let a = 7, b = 5;
  const chart = plot({x: [-2.8, 2.8], y: [-2.8, 2.8], w: 360, h: 360, pad: [8, 8, 8, 8]});
  chart.root.querySelector('.axis').remove();
  const out = el('div');
  const turn = ([x, y], n) => { const t = n * step; return [x * Math.cos(t) - y * Math.sin(t), x * Math.sin(t) + y * Math.cos(t)]; };
  const arrow = (v, cls, name, faint) => {
    const x = chart.X(v[0]), y = chart.Y(v[1]), ox = chart.X(0), oy = chart.Y(0), n = Math.hypot(x - ox, y - oy);
    return svg('g', {opacity: faint ? .25 : 1}, svg('path', {class: 'line ' + cls, style: 'stroke-width: 3', d: `M${ox} ${oy}L${x} ${y}`}),
      svg('circle', {class: 'dot ' + cls, style: cls ? '' : 'fill: var(--ink)', r: 7, cx: x, cy: y}),
      faint ? null : svg('text', {class: cls || 'strong', x: x + (x - ox) / n * 24, y: y + (y - oy) / n * 18 + 5, 'text-anchor': 'middle', 'font-size': 16}, name));
  };
  function draw() {
    const p = turn(q, a), r = turn(k, b);
    fill(chart.layer, svg('circle', {class: 'grid', cx: chart.X(0), cy: chart.Y(0), r: chart.X(Math.hypot(...q)) - chart.X(0)}),
      arrow(q, 'brand', '', true), arrow(k, '', '', true), arrow(p, 'brand', '查询'), arrow(r, '', '键'));
    fill(out, stats([['相距', a - b + ' 位'], ['点积', fixed(p[0] * r[0] + p[1] * r[1], 3)]]),
      el('div', {class: 'lab-note'}, '淡色是没有转动时的方向。每往后一位，多转 0.5 弧度。'));
  }
  const sa = slider({label: '查询在第几位', min: 0, max: 40, step: 1, value: a, format: v => '第 ' + v + ' 位'}, v => { a = v; draw(); });
  const sb = slider({label: '键在第几位', min: 0, max: 40, step: 1, value: b, format: v => '第 ' + v + ' 位'}, v => { b = v; draw(); });
  const both = d => { if (a + d < 0 || b + d < 0 || a + d > 40 || b + d > 40) return; a += d; b += d; sa.set(a); sb.set(b); draw(); };
  body.append(el('div', {class: 'lab-grid'}, chart.root, el('div', {class: 'lab-body'}, sa, sb,
    el('div', {class: 'lab-row'}, el('button', {type: 'button', class: 'lab-button primary', onclick: () => both(1)}, '一起往后移'), el('button', {type: 'button', class: 'lab-button', onclick: () => both(-1)}, '一起往前移')), out)));
  draw();
});
