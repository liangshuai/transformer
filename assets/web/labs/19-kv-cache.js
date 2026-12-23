// 第 19 章：两种写法每一步要算的格子。
Lab.register('19-kv-cache', (body, {el, fill, button, stats}) => {
  const text = '小明有苹果，小红有香蕉。小红吃了香蕉。'.split('');
  let step = 6, timer;
  const out = el('div', {class: 'lab-grid'}), sum = el('div'), note = el('div', {class: 'lab-note'});
  const n = text.length;
  function grid(cached) {
    const g = el('div', {class: 'lab-heat', style: {'grid-template-columns': `repeat(${n}, minmax(0, 1.05em))`, gap: '2px', width: '100%'}});
    for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) {
      const on = i < step && j <= i, fresh = on && (!cached || j === i);
      g.append(el('span', {class: 'cell' + (on ? '' : ' void'), style: {'--w': fresh ? (i === step - 1 ? 1 : .45) : 0, visibility: j > i ? 'hidden' : 'visible', ...(on && !fresh ? {background: 'var(--fill-2)'} : {})}}));
    }
    return g;
  }
  function draw() {
    const all = step * (step + 1) / 2;
    fill(out, el('div', {}, el('p', {class: 'lab-head'}, `每次从头算：这一步算 ${step} 个字，累计 ${all}`), grid(false)),
      el('div', {}, el('p', {class: 'lab-head'}, `留下键和值：这一步算 1 个字，累计 ${step}`), grid(true)));
    fill(sum, stats([['已经写到', text.slice(0, step).join('')], ['省掉', step > 1 ? Math.round((1 - step / all) * 100) + '%' : '0%'], ['缓存里有', step + ' 份键和值']]));
    fill(note, '每一行是一步，每一格是一个字的向量。橙色要计算，灰色直接从缓存取用。');
    next.disabled = step >= n;
  }
  const next = button('写下一个字', () => { step = Math.min(n, step + 1); draw(); }, true);
  body.append(el('div', {class: 'lab-row'}, next, button('自动写完', () => { clearInterval(timer); timer = setInterval(() => { if (step >= n) return clearInterval(timer); step++; draw(); }, 220); }),
    button('重来', () => { clearInterval(timer); step = 1; draw(); })), sum, out, note);
  draw();
});
