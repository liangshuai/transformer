// 第 20 章：单步执行一个智能体循环。模型的话是预先写好的剧本，循环和工具是真的在运行。
Lab.register('20-agent', (body, {el, fill, button}) => {
  const files = {'sales.csv': '月份,金额\n10,48200\n11,51730\n12,63905'};
  const tools = {
    list_files: () => Object.keys(files).join(', '),
    read_file: ({name}) => files[name] ?? '没有这个文件',
    sum: ({numbers}) => String(numbers.reduce((a, b) => a + b, 0)),
  };
  // 剧本：根据上下文里已经有什么，决定下一句话
  const model = messages => {
    const got = messages.filter(m => m.role === 'tool'), last = got.at(-1)?.content ?? '';
    if (last.startsWith('用户拒绝')) return '好的，没有得到许可，我就停在这里。现在还不能给出合计。';
    if (!got.length) return '{"tool": "list_files", "args": {}}';
    if (got.length === 1) return '{"tool": "read_file", "args": {"name": "sales.csv"}}';
    if (got.length === 2) return '{"tool": "sum", "args": {"numbers": [48200, 51730, 63905]}}';
    return `第四季度合计 ${Number(last).toLocaleString()}，其中 12 月最高，为 63,905。`;
  };
  let messages, stage, pending;
  const log = el('div', {class: 'lab-body', style: {gap: '.5em'}}), note = el('div', {class: 'lab-note', 'aria-live': 'polite'});
  const names = {system: '工具说明', user: '用户', assistant: '模型写出', tool: '程序写回'};
  const reset = () => {
    messages = [{role: 'system', content: '可用工具：list_files()、read_file(name)、sum(numbers)。需要时输出 JSON。'}, {role: 'user', content: '第四季度一共卖了多少？'}];
    stage = 'model'; pending = null; draw('上下文里现在有工具说明和用户的问题。下一步：把全部文字交给模型。');
  };
  const go = () => {
    if (stage === 'model') {
      const text = model(messages);
      messages.push({role: 'assistant', content: text});
      try { pending = JSON.parse(text); stage = 'tool'; draw(`模型写了一段 JSON。它没有执行任何东西，要不要执行 ${pending.tool}，由程序决定。`); }
      catch { stage = 'done'; draw('这一段不是工具请求，循环结束，把它交给用户。'); }
    } else if (stage === 'tool') {
      messages.push({role: 'tool', content: tools[pending.tool](pending.args)});
      stage = 'model'; draw('程序执行了工具，把结果写进上下文。下一步：带着更长的上下文再调用一次模型。');
    }
  };
  const next = button('', go, true), deny = button('拒绝这次调用', () => { messages.push({role: 'tool', content: '用户拒绝了这次操作。'}); stage = 'model'; draw('拒绝也是一种结果，同样写进上下文，由模型决定怎么办。'); });
  function draw(text) {
    fill(log, messages.map((m, i) => el('div', {class: 'lab-text', style: {'border-left': `3px solid var(--${m.role === 'assistant' ? 'brand' : m.role === 'tool' ? 'c-hit' : 'line'})`, 'white-space': 'pre-wrap', opacity: i === messages.length - 1 ? 1 : .8}},
      el('small', {style: {display: 'block', color: 'var(--ink-2)'}}, names[m.role]), m.content)));
    next.textContent = stage === 'tool' ? '程序：执行工具' : '调用模型'; next.disabled = stage === 'done'; deny.hidden = stage !== 'tool';
    fill(note, text, ` 上下文共 ${messages.reduce((s, m) => s + m.content.length, 0)} 个字。`);
  }
  body.append(el('div', {class: 'lab-row'}, next, deny, button('重来', reset)), note, log);
  reset();
});
