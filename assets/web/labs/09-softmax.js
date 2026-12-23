// 第 9 章：分数、概率、损失与推力。
Lab.register('09-softmax', (body, {el, fill, button, choices, slider, table, stats, softmax, fixed, percent}) => {
  const names = ['鱼', '肉', '虾', '伞'], start = [3, 1, 0, -1];
  let s = [...start], answer = 0;
  const out = el('div'), sum = el('div');
  const sliders = names.map((n, i) => slider({label: `“${n}”的分数`, min: -5, max: 5, step: 0.1, value: s[i], format: v => fixed(v, 1)}, v => { s[i] = v; draw(); }));
  function draw() {
    const p = softmax(s);
    fill(out, table(['', '概率', '', '坡度', '推力'], names.map((n, i) => {
      const g = p[i] - (i === answer);
      return [el('b', {}, n), percent(p[i]), el('span', {class: 'lab-bar', style: {display: 'block', width: '7em'}}, el('span', {class: 'track', style: {display: 'block'}}, el('span', {class: 'fill', style: {width: p[i] * 100 + '%', background: i === answer ? 'var(--c-hit)' : ''}}))),
        fixed(g, 3), Math.abs(g) < 0.005 ? '几乎不动' : g < 0 ? el('span', {class: 'hot'}, '往上推') : '往下压'];
    })));
    fill(sum, stats([['正确答案', names[answer]], ['损失', fixed(-Math.log(p[answer]), 3)], ['瞎猜的损失', fixed(Math.log(4), 3)]]));
  }
  const step = () => { const p = softmax(s); s = s.map((v, i) => Math.max(-5, Math.min(5, v - (p[i] - (i === answer))))); sliders.forEach((x, i) => x.set(s[i])); draw(); };
  body.append(el('div', {class: 'lab-grid'}, sliders), el('div', {class: 'lab-row'}, '正确答案是', choices(names.map((n, i) => [i, n]), answer, v => { answer = v; draw(); }, '正确答案')),
    out, sum, el('div', {class: 'lab-row'}, button('沿坡走一步', step, true), button('恢复', () => { s = [...start]; sliders.forEach((x, i) => x.set(s[i])); draw(); })));
  draw();
});
