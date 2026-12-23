// 小模型的浏览器版：读同一份权重（mini/weights/*.json），逐步对应 mini/model.py 的 forward。
// scripts/labs.test.mjs 核对它与 Python 版算出的概率一致。
class Tiny {
  constructor(doc) {
    this.config = doc.config;
    this.vocab = doc.vocab;
    this.ids = new Map(doc.vocab.map((t, i) => [t, i]));
    this.p = {};
    for (const [name, {shape, data}] of Object.entries(doc.params)) {
      const bytes = Uint8Array.from(atob(data), c => c.charCodeAt(0));
      const view = new DataView(bytes.buffer), out = new Float32Array(bytes.length / 2);
      for (let i = 0; i < out.length; i++) out[i] = Tiny.half(view.getUint16(i * 2, true));
      this.p[name] = {shape, data: out};
    }
  }
  // 16 位浮点数 → 普通数字
  static half(h) {
    const s = h >> 15 ? -1 : 1, e = h >> 10 & 31, f = h & 1023;
    return e === 0 ? s * f * 2 ** -24 : e === 31 ? (f ? NaN : s * Infinity) : s * (1 + f / 1024) * 2 ** (e - 15);
  }
  // 文字 → 编号；遇到词表里没有的字，记在 unknown 里并跳过
  encode(text) {
    const out = [], unknown = [];
    for (const [piece] of text.matchAll(/<结束>|<问>|<答>|[\s\S]/gu)) {
      if (this.ids.has(piece)) out.push(this.ids.get(piece)); else unknown.push(piece);
    }
    return {ids: out, unknown};
  }
  decode(ids) { return ids.map(i => this.vocab[i]).join(''); }

  times(x, name) {                       // 一行数字乘一个矩阵
    const {shape: [rows, cols], data} = this.p[name], out = new Float32Array(cols);
    for (let r = 0; r < rows; r++) if (x[r]) for (let c = 0; c < cols; c++) out[c] += x[r] * data[r * cols + c];
    return out;
  }
  norm(x, name) {
    let sum = 0;
    for (const v of x) sum += v * v;
    const scale = Math.sqrt(sum / x.length + 1e-5), gain = this.p[name].data;
    return x.map((v, i) => v / scale * gain[i]);
  }
  // 返回最后一行的分数，以及沿途每一步的中间结果。off 是被关掉的头，形如 '0.2'。
  run(ids, {off = new Set()} = {}) {
    const {d, heads, layers, context} = this.config, head = d / heads;
    ids = ids.slice(-context);
    const T = ids.length, token = this.p.token.data, position = this.p.position.data;
    let x = ids.map((id, t) => Float32Array.from({length: d}, (_, i) => token[id * d + i] + position[t * d + i]));
    const trace = {ids, start: x, layers: []};
    for (let l = 0; l < layers; l++) {
      const n = x.map(r => this.norm(r, l + '.norm1'));
      const [q, k, v] = ['q', 'k', 'v'].map(m => n.map(r => this.times(r, l + '.' + m)));
      const weights = [];
      const mixed = x.map(() => new Float32Array(d));
      for (let h = 0; h < heads; h++) {
        const at = h * head, rows = [];
        for (let i = 0; i < T; i++) {
          const scores = [];
          for (let j = 0; j <= i; j++) {
            let s = 0;
            for (let c = at; c < at + head; c++) s += q[i][c] * k[j][c];
            scores.push(s / Math.sqrt(head));
          }
          const m = Math.max(...scores), e = scores.map(s => Math.exp(s - m)), sum = e.reduce((a, b) => a + b, 0);
          const row = Array.from({length: T}, (_, j) => j <= i ? e[j] / sum : 0);
          rows.push(row);
          if (!off.has(l + '.' + h)) for (let j = 0; j <= i; j++) for (let c = at; c < at + head; c++) mixed[i][c] += row[j] * v[j][c];
        }
        weights.push(rows);
      }
      const add = mixed.map(r => this.times(r, l + '.out'));
      const seen = x.map((r, i) => r.map((v0, c) => v0 + add[i][c]));
      const bias = this.p[l + '.bias'].data;
      const more = seen.map(r => this.times(this.times(this.norm(r, l + '.norm2'), l + '.up').map((v0, c) => Math.max(0, v0 + bias[c])), l + '.down'));
      const next = seen.map((r, i) => r.map((v0, c) => v0 + more[i][c]));
      trace.layers.push({weights, attention: add, after: seen, forward: more, out: next});
      x = next;
    }
    trace.final = x.map(r => this.norm(r, 'norm'));
    trace.scores = this.score(trace.final[T - 1]);
    return trace;
  }
  score(row) {
    const {d, vocab} = this.config, token = this.p.token.data;
    return Array.from({length: vocab}, (_, i) => { let s = 0; for (let c = 0; c < d; c++) s += row[c] * token[i * d + c]; return s; });
  }
  probs(ids, options = {}) {
    const {scores} = this.run(ids, options), t = options.temperature || 1, m = Math.max(...scores);
    const e = scores.map(s => Math.exp((s - m) / t)), sum = e.reduce((a, b) => a + b, 0);
    return e.map(x => x / sum);
  }
  top(probs, n = 6) { return probs.map((p, i) => [i, p]).sort((a, b) => b[1] - a[1]).slice(0, n); }
  // 每次取概率最大的一个，直到〈结束〉
  write(prompt, limit = 16, options = {}) {
    const ids = [0, ...this.encode(prompt).ids], start = ids.length;
    while (ids.length - start < limit) {
      ids.push(this.top(this.probs(ids, options), 1)[0][0]);
      if (ids.at(-1) === 0) break;
    }
    return this.decode(ids.slice(start));
  }
}
if (typeof globalThis !== 'undefined') globalThis.Tiny = Tiny;
