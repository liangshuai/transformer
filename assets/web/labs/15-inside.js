// 第 15 章：关掉任意几个注意力头，看哪些句子写错。
Lab.register('15-inside', async (body, {el, fill, button, bars, plain, stats, model}) => {
  const m = await model(), off = new Set();
  const tests = [['法国的首都是', '巴黎'], ['德国的首都是', '柏林'], ['泰国的首都是', '曼谷'], ['巴黎是', '法国'], ['下雨了，出门要', '带雨伞'], ['下雪了，出门要', '穿棉衣'],
    ['小明有苹果，小红有香蕉。小红吃了', '香蕉'], ['小明有苹果，小红有香蕉。小明吃了', '苹果'], ['小刚有桃子，小丽有葡萄。小刚吃了', '桃子']];
  const grid = el('div', {class: 'lab-body'}), out = el('div', {class: 'lab-body', style: {gap: '.4em'}}), sum = el('div', {class: 'lab-note'});
  function draw() {
    fill(grid, [0, 1].map(l => el('div', {class: 'lab-row'}, el('span', {style: {'min-width': '4em'}}, `第 ${l + 1} 层`), [0, 1, 2, 3].map(h => {
      const id = l + '.' + h, on = !off.has(id);
      return el('button', {type: 'button', class: 'lab-button', 'aria-pressed': on, style: {opacity: on ? 1 : .45, 'text-decoration': on ? 'none' : 'line-through'}, onclick: () => { on ? off.add(id) : off.delete(id); draw(); }}, '头 ' + (h + 1));
    }))));
    let right = 0;
    fill(out, tests.map(([q, a]) => {
      const said = m.write(q, 8, {off}), ok = said.startsWith(a);
      right += ok;
      return el('div', {class: 'lab-text'}, q, ok ? el('b', {}, plain(said.replace('<结束>', ''))) : el('span', {class: 'new'}, plain(said.replace('<结束>', '')), `　（应为 ${a}）`));
    }));
    fill(sum, off.size ? `关掉了 ${off.size} 个头，` : '全部打开，', el('b', {}, `${tests.length} 句里写对 ${right} 句`), '。写错的用橙色标出。');
  }
  body.append(grid, el('div', {class: 'lab-row'}, button('全部打开', () => { off.clear(); draw(); })), sum, out);
  draw();
});
