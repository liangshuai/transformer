// 第 5 章：一个参数的梯度下降。b 固定为 1，学习率由读者选。
Lab.register('05-descent', (body, {el, svg, fill, button, choices, plot, stats, fixed}) => {
  const X = [0.5, 1, 1.5, 2, 2.5, 3], Y = [1.5, 1.8, 2.0, 2.1, 2.3, 2.7];
  const loss = w => X.reduce((s, x, i) => s + (w * x + 1 - Y[i]) ** 2, 0) / 6;
  const slope = w => (loss(w + 1e-4) - loss(w - 1e-4)) / 2e-4;
  const chart = plot({x: [-1.2, 2.4], y: [0, 12], w: 560, h: 330, xlabel: 'w', ylabel: '损失', xticks: [-1, 0, 1, 2], yticks: [0, 4, 8, 12]});
  chart.root.style.overflow = 'hidden';
  let rate = 0.1, path = [2.2], timer;
  const out = el('div'), note = el('div', {class: 'lab-note'});
  const step = () => { const w = path.at(-1); if (Math.abs(w) < 1e4) path.push(w - rate * slope(w)); draw(); };
  const start = w => { clearInterval(timer); path = [w]; draw(); };
  chart.drag(x => start(Math.min(2.4, Math.max(-1.2, x))));
  function draw() {
    const w = path.at(-1), s = slope(w), d = 0.45;
    const curve = Array.from({length: 91}, (_, i) => -1.2 + i * 0.04).map(v => [v, loss(v)]);
    fill(chart.layer, chart.line(curve),
      chart.line([[w - d, loss(w) - d * s], [w + d, loss(w) + d * s]], 'soft'),
      path.slice(1).map((v, i) => chart.line([[path[i], loss(path[i])], [v, loss(v)]], 'brand')),
      path.map((v, i) => svg('circle', {class: 'dot brand', r: i === path.length - 1 ? 7 : 3.5, cx: chart.X(v), cy: chart.Y(loss(v)), opacity: i === path.length - 1 ? 1 : .55})));
    fill(out, stats([['走了', path.length - 1 + ' 步'], ['w', fixed(w, 3)], ['坡度', fixed(s, 3)], ['损失', loss(w) > 1e5 ? '超过十万' : fixed(loss(w), 4)]]));
    fill(note, Math.abs(w) > 2.6 ? '步子太大，已经荡出了图外，而且一次比一次远。' : Math.abs(s) < 0.01 ? '坡度接近 0，到谷底了。' : `下一步：w = ${fixed(w, 3)} − ${rate} × ${fixed(s, 3)} = ${fixed(w - rate * s, 3)}`);
  }
  const ten = () => { clearInterval(timer); let n = 10; timer = setInterval(() => { step(); if (--n === 0) clearInterval(timer); }, 180); };
  body.append(choices([[0.01, '0.01'], [0.05, '0.05'], [0.1, '0.1'], [0.2, '0.2'], [0.28, '0.28']], rate, v => { rate = v; draw(); }, '学习率'),
    chart.root, el('div', {class: 'lab-row'}, button('走一步', step, true), button('连走十步', ten), button('回到起点', () => start(2.2))), out, note);
  draw();
});
