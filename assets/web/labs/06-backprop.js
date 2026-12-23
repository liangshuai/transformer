// 第 6 章：一个数据点的计算图，往前得到值，往回得到坡度。
Lab.register('06-backprop', (body, {el, svg, fill, button, slider, fixed}) => {
  const v = {w: 0.5, b: 1, x: 2, y: 2.1};
  let shown = 0;
  const graph = el('div'), note = el('div', {class: 'lab-note'});
  const rows = () => {
    const p = v.w * v.x, s = p + v.b, e = s - v.y;
    return [['w × x', p, 2 * e], ['+ b', s, 2 * e], ['− y', e, 2 * e], ['平方 = 损失', e * e, 1]];
  };
  function draw() {
    const r = rows(), e = r[2][1], W = 520, box = (x, y, w, t, val, cls = '') => [
      svg('rect', {class: 'box ' + cls, x, y, width: w, height: 46, rx: 7}),
      svg('text', {x: x + 10, y: y + 20}, t), svg('text', {class: 'strong', x: x + w - 10, y: y + 36, 'text-anchor': 'end', 'font-size': 16}, val)];
    const grad = (i, x, y, val, w = 92) => shown >= i ? box(x, y, w, '坡度', val, 'on') : [];
    const arrow = (x1, y1, x2, y2, on = false) => svg('path', {class: 'line' + (on ? ' brand' : ''), d: `M${x1} ${y1}L${x2} ${y2}`, 'marker-end': `url(#lab6${on ? 'h' : 'a'})`});
    const root = svg('svg', {class: 'lab-plot', viewBox: `0 0 ${W} 330`, role: 'img', 'aria-label': '计算图'});
    root.append(svg('defs', {}, ['a', 'h'].map(k => svg('marker', {id: 'lab6' + k, viewBox: '0 0 10 10', refX: 8, refY: 5, markerWidth: 5, markerHeight: 5, orient: 'auto'},
      svg('path', {d: 'M0 0L10 5L0 10z', style: `fill: var(--${k === 'a' ? 'ink' : 'brand'})`})))));
    r.forEach(([name, val, g], i) => {
      const y = 8 + i * 92;
      root.append(...box(112, y, 130, name, fixed(val, 3), shown ? '' : 'done'), ...grad(4 - i, 280, y, fixed(g, 3)));
      if (i < 3) {
        root.append(arrow(177, y + 48, 177, y + 88));
        if (shown >= 4 - i) root.append(arrow(326, y + 90, 326, y + 50, true), svg('text', {class: 'brand', x: 336, y: y + 74}, i === 2 ? `× 2e = ${fixed(2 * e, 2)}` : '× 1'));
      }
    });
    root.append(...box(4, 8, 74, 'w', fixed(v.w)), arrow(80, 31, 109, 31), ...box(4, 100, 74, 'b', fixed(v.b)), arrow(80, 123, 109, 123));
    if (shown >= 5) root.append(arrow(374, 123, 422, 123, true), svg('text', {class: 'brand', x: 386, y: 115}, '× 1'), ...box(425, 100, 92, 'b 的坡度', fixed(2 * e, 3), 'on'));
    if (shown >= 6) root.append(arrow(374, 31, 422, 31, true), svg('text', {class: 'brand', x: 378, y: 23}, `× ${fixed(v.x, 1)}`), ...box(425, 8, 92, 'w 的坡度', fixed(2 * e * v.x, 3), 'on'));
    fill(graph, root);
    next.disabled = shown >= 6;
    fill(note, ['往前已经算完，损失是 ' + fixed(e * e, 4) + '。点“往回一步”。', '损失对自己的坡度是 1，从这里开始往回走。',
      '平方这一步的倍数是误差的两倍：1 × 2e。', '减去 y：倍数是 1，坡度原样往回传。', '加上 b：倍数是 1，同样原样传给两个输入。',
      'b 直接参与这次加法，它的坡度就是 ' + fixed(2 * e, 3) + '。',
      ['w 还要再乘上 x，得到 ', fixed(2 * e * v.x, 3), '。', e === 0 ? '误差为 0，不需要调整。' : 2 * e * v.x > 0 ? 'w 应该减小。' : 'w 应该增大。']][shown]);
  }
  const next = button('往回一步', () => { shown++; draw(); }, true);
  const field = (name, min, max) => slider({label: name, min, max, step: 0.1, value: v[name], format: x => fixed(x, 1)}, x => { v[name] = x; draw(); });
  body.append(el('div', {class: 'lab-grid'}, field('w', -2, 2), field('b', -2, 2), field('x', -3, 3), field('y', -3, 3)), graph,
    el('div', {class: 'lab-row'}, next, button('重来', () => { shown = 0; draw(); })), note);
  draw();
});
