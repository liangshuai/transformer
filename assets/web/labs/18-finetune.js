// 第 18 章：微调前后的两份参数，对同一个问题各自怎样接话。
Lab.register('18-finetune', async (body, {el, fill, choices, bars, plain, model}) => {
  const [before, after] = await Promise.all([model('pretrained'), model('finetuned')]);
  const ask = q => `<问>${q}<答>`;
  const list = [['法国', ask('法国的首都是哪里？')], ['日本（没教过）', ask('日本的首都是哪里？')], ['德国（没教过）', ask('德国的首都是哪里？')], ['巴西（没见过）', ask('巴西的首都是哪里？')], ['小狗', ask('小狗喜欢吃什么？')], ['不带记号', '法国的首都是哪里？'], ['接话', '法国的首都是']];
  let text = list[0][1];
  const input = el('input', {class: 'lab-input', value: '法国的首都是哪里？', 'aria-label': '自己提一个问题'});
  const shown = el('div', {class: 'lab-text'}), out = el('div', {class: 'lab-grid'}), warn = el('div', {class: 'lab-note'});
  function draw() {
    const unknown = before.encode(text).unknown;
    fill(warn, unknown.length ? `小模型不认识：${[...new Set(unknown)].join(' ')}，已跳过。` : '');
    fill(shown, '送进模型的文字：', el('b', {}, plain(text)));
    fill(out, [['只经过预训练', before], ['又看了 18 条问答', after]].map(([name, m]) => {
      const p = m.probs([0, ...m.encode(text).ids]);
      return el('div', {}, el('p', {class: 'lab-head'}, name), el('div', {class: 'lab-text', style: {'margin-bottom': '.6em'}}, el('span', {class: 'new'}, plain(m.write(text)))),
        bars(m.top(p, 4).map(([i, v], k) => ({name: m.vocab[i], value: v, cls: k ? '' : 'hot'})), 1));
    }));
  }
  input.addEventListener('change', () => { text = ask(input.value.trim()); draw(); });
  body.append(choices(list.map(([n, t]) => [t, n]), text, v => { text = v; draw(); }, '问题'), input, warn, shown, out);
  draw();
});
