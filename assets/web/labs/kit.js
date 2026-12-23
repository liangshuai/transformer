// 交互工具的公共部件。每个工具是一个文件，文件名就是正文里 data-lab 的名字：
//   Lab.register('02-ngram', (body, kit) => { …… })
// body 是空的容器，kit 是下面这些部件。样式都在 assets/book.scss 的“交互工具”一节。
const Lab = (() => {
  const registry = {};
  const SVG = 'http://www.w3.org/2000/svg';

  const append = (node, kids) => {
    kids.flat(3).forEach(k => { if (k !== null && k !== undefined && k !== false) node.append(k); });
    return node;
  };
  const el = (tag, attrs = {}, ...kids) => {
    const node = document.createElement(tag);
    for (const [k, v] of Object.entries(attrs)) {
      if (k.startsWith('on')) node.addEventListener(k.slice(2), v);
      else if (k === 'style' && typeof v === 'object') for (const [p, x] of Object.entries(v)) node.style.setProperty(p, x);
      else if (v === true) node.setAttribute(k, '');
      else if (v !== false && v !== null && v !== undefined) node.setAttribute(k, v);
    }
    return append(node, kids);
  };
  const svg = (tag, attrs = {}, ...kids) => {
    const node = document.createElementNS(SVG, tag);
    for (const [k, v] of Object.entries(attrs)) {
      if (k.startsWith('on')) node.addEventListener(k.slice(2), v);
      else node.setAttribute(k, v);
    }
    return append(node, kids);
  };
  const fill = (node, ...kids) => { node.replaceChildren(); return append(node, kids); };

  const button = (label, onclick, primary = false) =>
    el('button', {type: 'button', class: 'lab-button' + (primary ? ' primary' : ''), onclick}, label);

  // 一组互斥的选项。options 是 [值, 文字] 或直接是文字。
  const choices = (options, value, onchange, name = '选项') => {
    const box = el('div', {class: 'lab-seg', role: 'group', 'aria-label': name});
    const pairs = options.map(o => Array.isArray(o) ? o : [o, o]);
    const draw = now => [...box.children].forEach((b, i) => b.setAttribute('aria-pressed', pairs[i][0] === now));
    pairs.forEach(([v, text]) => box.append(el('button', {type: 'button', onclick: () => { draw(v); onchange(v); }}, text)));
    draw(value);
    box.set = draw;
    return box;
  };

  const slider = ({label, min, max, step, value, format = v => v}, oninput) => {
    const out = el('output', {}, format(value));
    const input = el('input', {type: 'range', min, max, step, value, 'aria-label': label});
    const box = el('label', {class: 'lab-field'}, el('span', {}, label), out, input);
    input.addEventListener('input', () => { out.textContent = format(+input.value); oninput(+input.value); });
    box.set = v => { input.value = v; out.textContent = format(+input.value); };
    return box;
  };

  // 横条图。rows: {name, value, text, cls, onpick}；max 不给时取最大值。
  const bars = (rows, max = Math.max(...rows.map(r => r.value))) => {
    const pick = rows.some(r => r.onpick);
    return el('div', {class: 'lab-bars' + (pick ? ' pick' : '')}, rows.map(r =>
      el(r.onpick ? 'button' : 'div', {class: 'lab-bar ' + (r.cls || ''), type: r.onpick ? 'button' : null, onclick: r.onpick || (() => {})},
        el('span', {class: 'name'}, show(r.name)),
        el('span', {class: 'track'}, el('span', {class: 'fill', style: {width: Math.max(0, Math.min(1, r.value / max)) * 100 + '%'}})),
        el('span', {class: 'value'}, r.text ?? percent(r.value)))));
  };

  // 一排 token。items: {text, sub, w, cls, onpick}
  const tokens = items => el('div', {class: 'lab-tokens'}, items.map(t =>
    el(t.onpick ? 'button' : 'span', {
      class: 'lab-token ' + (t.cls || ''), type: t.onpick ? 'button' : null,
      style: {'--w': t.w ?? 0}, onclick: t.onpick || (() => {}),
    }, show(t.text), t.sub !== undefined ? el('small', {}, t.sub) : null)));

  // 方阵热力图：行看列。void(i, j) 为真的格子画斜线。
  const heat = (matrix, names, {selected = null, onpick, hidden = () => false, size = '1.7em'} = {}) => {
    const n = names.length;
    const grid = el('div', {class: 'lab-heat', style: {'grid-template-columns': `repeat(${n + 1}, minmax(0, ${size}))`}});
    grid.append(el('span', {}));
    names.forEach(t => grid.append(el('span', {class: 'key'}, show(t, true))));
    matrix.forEach((row, i) => {
      grid.append(onpick
        ? el('button', {type: 'button', class: 'key' + (i === selected ? ' on' : ''), onclick: () => onpick(i)}, show(names[i], true))
        : el('span', {class: 'key'}, show(names[i], true)));
      row.forEach((w, j) => grid.append(el('span', {
        class: 'cell' + (hidden(i, j) ? ' void' : '') + (i === selected && !hidden(i, j) ? ' row' : ''),
        style: {'--w': w}, title: hidden(i, j) ? '后面的字，看不到' : `“${show(names[i])}”看“${show(names[j])}”：${percent(w)}`,
      })));
    });
    return el('div', {class: 'lab-scroll'}, grid);
  };

  const stats = pairs => el('div', {class: 'lab-stats'}, pairs.map(([k, v]) => el('div', {class: 'lab-stat'}, el('small', {}, k), el('b', {}, v))));
  const table = (head, rows) => el('div', {class: 'lab-scroll'}, el('table', {class: 'lab-table'},
    el('thead', {}, el('tr', {}, head.map(h => el('th', {}, h)))),
    el('tbody', {}, rows.map(r => el('tr', {}, r.map(c => el('td', {}, c)))))));

  // 坐标图：给出数据范围，返回画布和两个换算函数。
  const plot = ({x: [x0, x1], y: [y0, y1], w = 520, h = 300, pad = [14, 14, 30, 44], xlabel, ylabel, xticks = [], yticks = []}) => {
    const X = v => pad[3] + (v - x0) / (x1 - x0) * (w - pad[1] - pad[3]);
    const Y = v => h - pad[2] - (v - y0) / (y1 - y0) * (h - pad[0] - pad[2]);
    const root = svg('svg', {class: 'lab-plot', viewBox: `0 0 ${w} ${h}`, role: 'img', 'aria-label': [xlabel, ylabel].filter(Boolean).join('、')});
    yticks.forEach(t => root.append(svg('path', {class: 'grid', d: `M${X(x0)} ${Y(t)}H${X(x1)}`}), svg('text', {x: pad[3] - 7, y: Y(t) + 4, 'text-anchor': 'end'}, String(t))));
    xticks.forEach(t => root.append(svg('text', {x: X(t), y: h - pad[2] + 17, 'text-anchor': 'middle'}, String(t))));
    root.append(svg('path', {class: 'axis', d: `M${X(x0)} ${Y(y1)}V${Y(y0)}H${X(x1)}`}));
    if (xlabel) root.append(svg('text', {x: X(x1), y: h - pad[2] - 7, 'text-anchor': 'end'}, xlabel));
    if (ylabel) root.append(svg('text', {x: X(x0) + 7, y: pad[0] + 4}, ylabel));
    const layer = svg('g');
    root.append(layer);
    const line = (points, cls = '') => svg('path', {class: 'line ' + cls, d: 'M' + points.map(([a, b]) => X(a).toFixed(1) + ' ' + Y(b).toFixed(1)).join('L')});
    // 在图上按住拖动，回调数据坐标
    const drag = handler => {
      const at = e => {
        const r = root.getBoundingClientRect();
        const px = (e.clientX - r.left) * w / r.width, py = (e.clientY - r.top) * h / r.height;
        return [x0 + (px - pad[3]) / (w - pad[1] - pad[3]) * (x1 - x0), y0 + (h - pad[2] - py) / (h - pad[0] - pad[2]) * (y1 - y0)];
      };
      root.style.touchAction = 'none';
      root.addEventListener('pointerdown', e => { root.setPointerCapture(e.pointerId); handler(...at(e), true); });
      root.addEventListener('pointermove', e => { if (root.hasPointerCapture(e.pointerId)) handler(...at(e), false); });
    };
    return {root, layer, X, Y, line, drag};
  };

  const percent = p => p >= 0.9995 ? '100%' : p >= 0.0995 ? (p * 100).toFixed(1) + '%' : p >= 0.0005 ? (p * 100).toFixed(2) + '%' : '≈0';
  const show = (t, short = false) => typeof t !== 'string' ? t : t === '<结束>' ? (short ? '终' : '〈结束〉') : t === '<问>' ? '〈问〉' : t === '<答>' ? '〈答〉' : t;
  const plain = text => text.replace(/<(结束|问|答)>/g, '〈$1〉');
  const fixed = (v, n = 2) => (Object.is(v, -0) || Math.abs(v) < 0.5 * 10 ** -n ? 0 : v).toFixed(n).replace('-', '−');
  const softmax = (scores, t = 1) => {
    const m = Math.max(...scores), e = scores.map(s => Math.exp((s - m) / t)), sum = e.reduce((a, b) => a + b, 0);
    return e.map(x => x / sum);
  };
  // 固定种子的随机数，保证每次打开页面看到的结果相同
  const random = seed => () => {
    seed = seed + 0x6D2B79F5 | 0;
    let t = Math.imul(seed ^ seed >>> 15, 1 | seed);
    t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
    return ((t ^ t >>> 14) >>> 0) / 4294967296;
  };
  const draw = (probs, r) => { for (let i = 0; i < probs.length; i++) if ((r -= probs[i]) < 0) return i; return probs.length - 1; };

  const files = {};
  const weights = name => files[name] ??= fetch((document.querySelector('meta[name="quarto:offset"]')?.content || './') + 'mini/weights/' + name + '.json')
    .then(r => { if (!r.ok) throw Error(r.status); return r.json(); });
  // 真正的小模型：与 mini/model.py 同一份权重，在浏览器里计算
  const models = {};
  const model = (name = 'pretrained') => models[name] ??= weights(name).then(doc => new Tiny(doc));

  const kit = {el, svg, fill, button, choices, slider, bars, tokens, heat, stats, table, plot, percent, show, plain, fixed, softmax, random, draw, weights, model};
  return {
    register: (name, build) => { registry[name] = build; },
    // 滚到附近才开始计算，免得一打开页面就下载权重
    mount: box => {
      const body = el('div', {class: 'lab-body'});
      box.append(body);
      const start = () => Promise.resolve(registry[box.dataset.lab](body, kit)).catch(error => {
        console.error(box.dataset.lab, error);
        fill(body, el('div', {class: 'lab-note'}, '这个工具没有装载成功，刷新页面可以重试。'));
      }).finally(() => { box.dataset.ready = 'yes'; });
      new IntersectionObserver((entries, watcher) => {
        if (entries.some(e => e.isIntersecting)) { watcher.disconnect(); start(); }
      }, {rootMargin: '600px'}).observe(box);
    },
  };
})();
if (typeof globalThis !== 'undefined') globalThis.Lab = Lab;
