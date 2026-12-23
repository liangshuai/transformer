// 第 4 章：拖动 w、b，让直线贴近六个实测点；旁边是损失在参数平面上的地形。
Lab.register('04-fit-line', (body, {el, svg, fill, slider, plot, stats, fixed}) => {
  const X = [0.5, 1, 1.5, 2, 2.5, 3], Y = [1.5, 1.8, 2.0, 2.1, 2.3, 2.7];
  const loss = (w, b) => X.reduce((s, x, i) => s + (w * x + b - Y[i]) ** 2, 0) / 6;
  let w = 1.2, b = 0.2;
  const chart = plot({x: [0, 3.3], y: [0, 4.2], w: 360, h: 300, xlabel: '长度', ylabel: '耗时', xticks: [1, 2, 3], yticks: [1, 2, 3, 4]});
  const map = plot({x: [-1, 2], y: [-1, 3], w: 360, h: 300, xlabel: 'w', ylabel: 'b', xticks: [-1, 0, 1, 2], yticks: [0, 1, 2, 3]});
  const n = 24;
  for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) {
    const a = -1 + 3 * i / n, c = -1 + 4 * j / n;
    const dark = Math.max(0, 1 - Math.log10(loss(a + 1.5 / n, c + 2 / n) / 0.0047) / 3.2);
    map.root.prepend(svg('rect', {x: map.X(a), y: map.Y(c + 4 / n), width: map.X(a + 3 / n) - map.X(a) + .4, height: map.Y(c) - map.Y(c + 4 / n) + .4, style: `fill: color-mix(in srgb, var(--brand) ${(dark * 88).toFixed(0)}%, var(--fill))`}));
  }
  const mark = svg('circle', {r: 7, style: 'fill: var(--ink); stroke: var(--paper); stroke-width: 2'});
  map.layer.append(mark);
  const out = el('div');
  const sw = slider({label: 'w：每十个字增加的时间', min: -1, max: 2, step: 0.01, value: w, format: v => fixed(v)}, v => { w = v; draw(); });
  const sb = slider({label: 'b：固定开销', min: -1, max: 3, step: 0.01, value: b, format: v => fixed(v)}, v => { b = v; draw(); });
  map.drag((x, y) => { w = Math.min(2, Math.max(-1, x)); b = Math.min(3, Math.max(-1, y)); sw.set(w); sb.set(b); draw(); });
  function draw() {
    fill(chart.layer, chart.line([[0, b], [3.3, w * 3.3 + b]]),
      X.map((x, i) => svg('path', {class: 'line brand', style: 'stroke-width: 4', d: `M${chart.X(x)} ${chart.Y(Y[i])}V${chart.Y(w * x + b)}`})),
      X.map((x, i) => svg('circle', {class: 'dot good', r: 5.5, cx: chart.X(x), cy: chart.Y(Y[i])})));
    mark.setAttribute('cx', map.X(w)); mark.setAttribute('cy', map.Y(b));
    const l = loss(w, b);
    fill(out, stats([['损失', fixed(l, 4)], ['离最小值', l < 0.0052 ? '已经到底' : '还差 ' + fixed(l - 0.0047, 4)]]));
  }
  chart.root.style.overflow = 'hidden';
  body.append(sw, sb, out, el('div', {class: 'lab-grid'}, chart.root, map.root));
  draw();
});
