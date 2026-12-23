// 第 7 章：在浏览器里训练一个只有一层神经元的网络，去贴近一条可以自己画的曲线。
Lab.register('07-neurons', (body, {el, svg, fill, button, choices, plot, stats, fixed, random}) => {
  const N = 61, xs = Array.from({length: N}, (_, i) => -3 + i * 0.1), wave = xs.map(x => Math.sin(2 * x) + 0.3 * x);
  let goal = [...wave], n = 8, bend = true, p, m, v, t, running = false, last = null;
  const chart = plot({x: [-3, 3], y: [-2.2, 2.2], w: 560, h: 320, xticks: [-3, -2, -1, 0, 1, 2, 3], yticks: [-2, -1, 0, 1, 2]});
  chart.root.style.overflow = 'hidden';
  const out = el('div');
  const reset = () => {
    const r = random(5);
    p = {w: [], b: [], o: [], c: [0]};
    for (let i = 0; i < n; i++) {
      const w = (r() < .5 ? -1 : 1) * (0.5 + r());
      p.w.push(w); p.b.push(-w * (-3 + 5.5 * (n > 1 ? i / (n - 1) : .5))); p.o.push((r() - .5) * .8);
    }
    m = {}; v = {}; t = 0;
    for (const k in p) { m[k] = p[k].map(() => 0); v[k] = p[k].map(() => 0); }
  };
  const guess = x => p.w.reduce((s, w, i) => { const h = w * x + p.b[i]; return s + (bend && h < 0 ? 0 : h * p.o[i]); }, p.c[0]);
  const loss = () => xs.reduce((s, x, i) => s + (guess(x) - goal[i]) ** 2, 0) / N;
  const step = () => {
    const g = {w: p.w.map(() => 0), b: p.w.map(() => 0), o: p.w.map(() => 0), c: [0]};
    xs.forEach((x, i) => {
      const d = 2 * (guess(x) - goal[i]) / N;
      g.c[0] += d;
      for (let j = 0; j < n; j++) {
        const h = p.w[j] * x + p.b[j];
        if (bend && h < 0) continue;
        g.o[j] += d * h; g.b[j] += d * p.o[j]; g.w[j] += d * p.o[j] * x;
      }
    });
    t++;
    const rate = 0.02 * Math.max(0.05, 1 - t / 4000);
    for (const k in p) p[k].forEach((_, i) => {
      m[k][i] = .9 * m[k][i] + .1 * g[k][i]; v[k][i] = .99 * v[k][i] + .01 * g[k][i] ** 2;
      p[k][i] -= rate * (m[k][i] / (1 - .9 ** t)) / (Math.sqrt(v[k][i] / (1 - .99 ** t)) + 1e-8);
    });
  };
  function draw() {
    fill(chart.layer, svg('path', {d: chart.line(xs.map((x, i) => [x, goal[i]])).getAttribute('d'), style: 'fill: none; stroke: var(--ink-3); stroke-width: 6; opacity: .45'}),
      chart.line(Array.from({length: 241}, (_, i) => -3 + i * .025).map(x => [x, guess(x)]), 'brand'),
      bend ? p.w.map((w, i) => -p.b[i] / w).filter(x => Math.abs(x) < 3).map(x => svg('circle', {class: 'dot', style: 'fill: var(--ink)', r: 4, cx: chart.X(x), cy: chart.Y(guess(x))})) : []);
    fill(out, stats([['参数', 3 * n + 1 + ' 个'], ['训练了', t + ' 步'], ['损失', fixed(loss(), 4)]]));
  }
  const toggle = button('开始训练', () => { running = !running; toggle.textContent = running ? '暂停' : '继续训练'; if (running) tick(); }, true);
  const tick = () => { if (!running) return; for (let i = 0; i < 12; i++) step(); draw(); requestAnimationFrame(tick); };
  const again = () => { running = false; toggle.textContent = '开始训练'; reset(); draw(); };
  chart.drag((x, y, first) => {
    const at = i => Math.min(N - 1, Math.max(0, Math.round((i + 3) * 10))), k = at(x), h = Math.min(2.1, Math.max(-2.1, y));
    if (first || last === null) goal[k] = h;
    else { const [k0, h0] = last, s = Math.abs(k - k0) || 1; for (let i = 0; i <= s; i++) goal[Math.round(k0 + (k - k0) * i / s)] = h0 + (h - h0) * i / s; }
    last = [k, h]; draw();
  });
  body.append(el('div', {class: 'lab-row'}, choices([[2, '2 个'], [4, '4 个'], [8, '8 个'], [16, '16 个'], [32, '32 个']], n, x => { n = x; again(); }, '神经元个数')),
    el('div', {class: 'lab-row'}, choices([[true, '中间有 if'], [false, '没有 if']], bend, x => { bend = x; again(); }, '中间的 if')),
    chart.root, el('div', {class: 'lab-row'}, toggle, button('重新随机', again), button('恢复波浪', () => { goal = [...wave]; draw(); })), out);
  reset(); draw();
});
