// 第 14 章：训练记录回放。
Lab.register('14-training', async (body, {el, svg, fill, slider, plot, bars, stats, plain, fixed, weights}) => {
  const h = await weights('history');
  let at = 0;
  const loss = plot({x: [0, 3000], y: [0, 5.2], w: 560, h: 210, ylabel: '训练损失', xticks: [0, 1000, 2000, 3000], yticks: [0, 1, 2, 3, 4, 5]});
  const skill = plot({x: [0, 3000], y: [0, 1], w: 560, h: 170, ylabel: '“谁吃了什么”答对的比例', xticks: [0, 1000, 2000, 3000], yticks: [0, 0.5, 1]});
  const top = el('div'), text = el('div', {class: 'lab-body'}), sum = el('div');
  function draw() {
    const s = h.snapshots[at], x = s.step;
    fill(loss.layer, svg('path', {class: 'grid', style: 'stroke: var(--brand)', d: `M${loss.X(x)} ${loss.Y(0)}V${loss.Y(5.2)}`}), loss.line(h.curve));
    fill(skill.layer, svg('path', {class: 'grid', style: 'stroke: var(--brand)', d: `M${skill.X(x)} ${skill.Y(0)}V${skill.Y(1)}`}), skill.line(h.fruit, 'brand'));
    const near = h.fruit.reduce((a, b) => Math.abs(b[0] - x) < Math.abs(a[0] - x) ? b : a);
    fill(sum, stats([['步数', x], ['考试损失', fixed(s.exam_loss, 3)], ['谁吃了什么', x ? Math.round(near[1] * 100) + '%' : '还没开始']]));
    fill(top, el('p', {class: 'lab-head'}, '“法国的首都是”之后'), bars(s.top.slice(0, 5).map(([c, v], i) => ({name: c, value: v, cls: i ? '' : 'hot'})), 1));
    fill(text, el('p', {class: 'lab-head'}, '这时它会这样接话'), Object.entries(s.text).map(([q, a]) => el('div', {class: 'lab-text'}, q, el('span', {class: 'new'}, plain(a)))));
  }
  body.append(slider({label: '训练到第几步', min: 0, max: h.snapshots.length - 1, step: 1, value: 0, format: i => h.snapshots[i].step + ' 步'}, v => { at = v; draw(); }),
    sum, el('div', {class: 'lab-grid'}, top, el('div', {}, loss.root, skill.root)), text);
  draw();
});
