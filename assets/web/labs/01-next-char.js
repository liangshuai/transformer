// 第 1 章：真模型给出下一个字的概率，读者替它选字。
Lab.register('01-next-char', async (body, {el, fill, button, choices, bars, plain, percent, show, model}) => {
  const starts = ['法国的首都是', '小猫喜欢吃', '下雨了，出门要', '小明有苹果，小红有香蕉。小红吃了', '巴西的首都是'];
  const m = await model();
  let begin = starts[0], picked = [];
  const text = el('div', {class: 'lab-text', 'aria-live': 'polite'}), list = el('div'), note = el('div', {class: 'lab-note'});
  const add = id => { picked.push(id); draw(); };
  const auto = button('自动写到结束', async () => {
    auto.disabled = true;
    for (let i = 0; i < 24 && picked.at(-1) !== 0; i++) {
      add(m.top(probs(), 1)[0][0]);
      await new Promise(r => setTimeout(r, 260));
    }
    auto.disabled = false;
    draw();
  }, true);
  const undo = button('退一步', () => { picked.pop(); draw(); });
  const probs = () => m.probs([0, ...m.encode(begin).ids, ...picked]);
  let chance = 1;
  function draw() {
    const done = picked.at(-1) === 0;
    fill(text, begin, el('span', {class: 'new'}, plain(m.decode(picked))));
    undo.disabled = !picked.length;
    auto.disabled = done;
    if (done) {
      fill(list);
      fill(note, '选中了〈结束〉，外面的循环停下来。');
      return;
    }
    const p = probs();
    fill(list, bars(m.top(p, 6).map(([i, v], rank) => ({name: m.vocab[i], value: v, cls: rank ? '' : 'hot', onpick: () => add(i)})), 1));
    fill(note, `这一次调用给 ${m.vocab.length} 个候选都打了分，上面是前 6 个，合计 ${percent(m.top(p, 6).reduce((a, [, v]) => a + v, 0))}。`);
  }
  body.append(choices(starts.map(s => [s, s + '…']), begin, v => { begin = v; picked = []; draw(); }, '开头'),
    text, list, el('div', {class: 'lab-row'}, auto, undo, button('重来', () => { picked = []; draw(); })), note);
  draw();
});
