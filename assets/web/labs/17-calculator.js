// 第 17 章：由维数、层数、词表估算参数、空间与计算量。
Lab.register('17-calculator', (body, {el, fill, choices, slider, stats, bars}) => {
  const presets = {'小模型': [153, 64, 2, 3.07e6, 2], 'GPT-2 最小款': [50257, 768, 12, 0, 2], 'GPT-3': [50257, 12288, 96, 3e11, 2]};
  let [V, d, L, tokens, bytes] = presets['GPT-3'];
  if (!tokens) tokens = 1e10;
  const big = n => n >= 1e12 ? (n / 1e12).toPrecision(3) + ' 万亿' : n >= 1e8 ? Number((n / 1e8).toPrecision(4)) + ' 亿' : n >= 1e4 ? (n / 1e4).toPrecision(3) + ' 万' : String(Math.round(n));
  const space = b => b >= 1e12 ? (b / 1e12).toPrecision(3) + ' TB' : b >= 1e9 ? (b / 1e9).toPrecision(3) + ' GB' : b >= 1e6 ? (b / 1e6).toPrecision(3) + ' MB' : (b / 1e3).toPrecision(3) + ' KB';
  const days = x => x >= 365 ? (x / 365).toPrecision(2) + ' 年' : x >= 1 ? x.toPrecision(2) + ' 天' : x * 24 >= 1 ? (x * 24).toPrecision(2) + ' 小时' : x * 86400 >= 1 ? (x * 86400).toPrecision(2) + ' 秒' : '不到 1 秒';
  const power = n => { const [a, e] = n.toExponential(1).split('e+'); return `${a} × 10${[...e].map(c => '⁰¹²³⁴⁵⁶⁷⁸⁹'[c]).join('')}`; };
  const out = el('div'), parts = el('div'), note = el('div', {class: 'lab-note'});
  const dims = [32, 64, 128, 256, 512, 768, 1024, 2048, 4096, 7168, 8192, 12288, 16384];
  const sd = slider({label: '每个 token 的维数 d', min: 0, max: dims.length - 1, step: 1, value: dims.indexOf(d), format: i => dims[i]}, i => { d = dims[i]; draw(); });
  const sl = slider({label: '层数 L', min: 1, max: 120, step: 1, value: L}, v => { L = v; draw(); });
  const sv = slider({label: '词表 V', min: 0, max: 5, step: 1, value: 3, format: i => [153, 5000, 32000, 50257, 129280, 248320][i].toLocaleString()}, i => { V = [153, 5000, 32000, 50257, 129280, 248320][i]; draw(); });
  const st = slider({label: '训练用的 token', min: 6, max: 14, step: 0.1, value: Math.log10(tokens), format: v => big(10 ** v)}, v => { tokens = 10 ** v; draw(); });
  const sb = choices([[2, '16 位'], [1, '8 位'], [0.5, '4 位']], bytes, v => { bytes = v; draw(); }, '每个参数的位数');
  function draw() {
    const table = V * d, attention = 4 * d * d * L, feed = 8 * d * d * L, n = table + attention + feed, ops = 6 * n * tokens;
    fill(out, stats([['参数', big(n)], ['存放空间', space(n * bytes)], ['训练计算量', power(ops) + ' 次'], ['1 块卡要训练', days(ops / 4e14 / 86400)], ['1000 块卡', days(ops / 4e17 / 86400)]]));
    fill(parts, bars([['嵌入表', table], ['注意力', attention], ['前馈', feed]].map(([k, v]) => ({name: k, value: v / n, text: big(v)})), 1));
    fill(note, `每写一个 token，大约要做 ${big(2 * n)}次运算。显卡速度按每秒有效 4 × 10¹⁴ 次假设。`);
  }
  body.append(choices(Object.keys(presets), 'GPT-3', k => {
    [V, d, L, tokens, bytes] = presets[k]; if (!tokens) tokens = 1e10;
    sd.set(dims.indexOf(d)); sl.set(L); sv.set([153, 5000, 32000, 50257, 129280, 248320].indexOf(V)); st.set(Math.log10(tokens)); sb.set(bytes); draw();
  }, '现成的配置'), el('div', {class: 'lab-grid'}, sd, sl, sv, st), sb, out, parts, note);
  draw();
});
