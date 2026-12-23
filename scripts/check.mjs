// 书稿检查：目录与构建配置一致、章节标题、插图、交互工具、交叉引用、链接、用词，
// 并核对正文里的代码摘录与仓库里的文件一致、正文里的运行结果与脚本的实际输出一致。
// 带 --output 时，改为检查 quarto render 的产物：网页、PDF（含中文字体）和 EPUB。
import fs from 'node:fs';
import path from 'node:path';
import assert from 'node:assert/strict';
import {execFileSync} from 'node:child_process';
import {createHash} from 'node:crypto';

const book = JSON.parse(fs.readFileSync('book.json', 'utf8'));
const ids = book.chapters.map(ch => ch[0]);
ids.forEach((id, i) => assert.equal(id, String(i + 1).padStart(2, '0'), 'book.json: chapter IDs must run 01, 02, ...'));

// 每一部覆盖连续的章，各部首尾相接，覆盖全部章节。
let expectFirst = 1;
for (const [name, first, last] of book.parts) {
  assert.equal(+first, expectFirst, 'book.json: part ' + name + ' must start at chapter ' + expectFirst);
  assert.ok(+last >= +first, 'book.json: part ' + name + ' is empty');
  expectFirst = +last + 1;
}
assert.equal(expectFirst, ids.length + 1, 'book.json: parts must cover every chapter');

// 已写的章必须是目录的前缀：一次只增加最早缺失的一章。
const written = ids.filter(id => fs.existsSync(path.join('chapters', id + '.md')));
assert.ok(written.length > 0, 'no chapters written');
assert.deepEqual(written, ids.slice(0, written.length), 'chapters/ must hold the first N chapters of book.json');

// _quarto.yml 的分部和章节列表与 book.json 一致，只列已写的章。
const quarto = fs.readFileSync('_quarto.yml', 'utf8');
const listed = [...quarto.matchAll(/^\s*-\s*chapters\/(\d{2})\.md\s*$/gm)].map(m => m[1]);
assert.deepEqual(listed, written, '_quarto.yml must list exactly the written chapters, in order');
const partNames = [...quarto.matchAll(/^\s*-\s*part:\s*"([^"]+)"\s*$/gm)].map(m => m[1]);
const expectParts = book.parts.filter(([, first]) => written.includes(first)).map(([name]) => name);
assert.deepEqual(partNames, expectParts, '_quarto.yml parts must match book.json for the written chapters');
quarto.split(/^\s*-\s*part:/m).slice(1).forEach((block, i) => {
  const [, first, last] = book.parts[i];
  for (const [, id] of block.matchAll(/chapters\/(\d{2})\.md/g)) {
    assert.ok(id >= first && id <= last, '_quarto.yml: chapter ' + id + ' is under the wrong part');
  }
});

// 正文里的一段文字（去掉“……”行）必须按顺序逐行出现在 source 里。
function mustContain(block, source, where) {
  const lines = source.split('\n').map(l => l.trimEnd());
  let at = 0;
  for (const raw of block.split('\n')) {
    const line = raw.trimEnd();
    if (!line.trim() || /^\s*(#\s*)?……\s*$/.test(line)) continue;
    const found = lines.findIndex((l, i) => i >= at && l === line);
    // 摘录可以整体去掉外层缩进
    const loose = found >= 0 ? found : lines.findIndex((l, i) => i >= at && l.trimStart() === line.trimStart());
    assert.ok(loose >= 0, where + ': 找不到这一行（或顺序不对）：' + line);
    at = loose + 1;
  }
}
// 脚本、mini/ 和权重都没变时，直接用 .cache/ 里上一次的输出（云端每次都从头跑）。
const inputs = ['mini', 'mini/weights', 'examples'].flatMap(dir => fs.readdirSync(dir).filter(f => /\.(py|json)$/.test(f)).map(f => path.join(dir, f)));
const stamp = name => createHash('sha256').update(name + inputs.filter(f => !/^examples\/\d/.test(f) || f.includes(name) || fs.readFileSync(path.join('examples', name + '.py'), 'utf8').includes(path.basename(f, '.py')))
  .map(f => f + fs.readFileSync(f, 'utf8')).join('')).digest('hex').slice(0, 16);
function outputOf(name) {
  const cached = path.join('.cache', name + '-' + stamp(name) + '.txt');
  if (!fs.existsSync(cached)) {
    const text = execFileSync('python3', [path.join('examples', name + '.py')], {encoding: 'utf8', maxBuffer: 1 << 26});
    fs.mkdirSync('.cache', {recursive: true});
    fs.writeFileSync(cached, text);
  }
  return fs.readFileSync(cached, 'utf8');
}

// 规范第六节列出的填充语和交代写作安排的句子。
const BANNED = ['让我们', '值得注意的是', '需要指出的是', '总而言之', '综上所述', '不难发现', '显而易见', '众所周知',
  '接下来我们', '本节将', '本章将', '这一章将', '下一章将', '读完本章', '希望本章', '💡', '⚠️', '小结', '本章要点'];

let excerpts = 0, results = 0, labs = 0, figureCount = 0;
const rendering = process.argv.includes('--output');
for (const id of written) {
  const file = path.join('chapters', id + '.md');
  const text = fs.readFileSync(file, 'utf8');
  const title = book.chapters[+id - 1][1];
  assert.equal(text.split(/\r?\n/)[0], '# ' + title, file + ': first line must be "# ' + title + '"');
  for (const word of BANNED) assert.ok(!text.includes(word), file + ': 含有不用的说法“' + word + '”');

  // 至少一张本地 SVG 或 PNG 插图，带编号用的 #fig- 标签和替代文字，并在正文里被引用。
  const figures = [...text.matchAll(/!\[([^\]]+)\]\((\.\.\/assets\/figures\/[\w-]+\.(?:svg|png))\)\{#(fig-[\w-]+) fig-alt="([^"]+)"\}/g)];
  assert.ok(figures.length, file + ' lacks a local SVG or PNG figure with a #fig- label and fig-alt');
  assert.equal(figures.length, text.split('](../assets/figures/').length - 1, file + ': a figure lacks its label or fig-alt');
  const labels = new Set(figures.map(f => f[3]));
  for (const [, , src, label] of figures) {
    figureCount++;
    const svg = fs.readFileSync(path.join('chapters', src), 'utf8');
    if (src.endsWith('.svg')) assert.match(svg, /<svg[^>]+viewBox="[^"]+"/, src + ' needs a viewBox');
    assert.ok(text.includes('@' + label), file + ': figure ' + label + ' is never mentioned in the text');
  }
  for (const [, label] of text.matchAll(/@(fig-[\w-]+)/g)) {
    assert.ok(labels.has(label), file + ': @' + label + ' has no matching figure in this chapter');
  }

  // 至少一个交互工具，脚本存在。
  const names = [...text.matchAll(/^::: \{\.lab data-lab="([\w-]+)"\}$/gm)].map(m => m[1]);
  assert.ok(names.length, file + ' lacks an interactive lab');
  for (const name of names) {
    assert.ok(fs.existsSync(path.join('assets/web/labs', name + '.js')), file + ': missing lab script ' + name + '.js');
    labs++;
  }

  // 相对链接和指向本仓库的链接，都指向仓库里存在的文件。
  for (const [, url] of text.matchAll(/\]\(([^)\s]+)(?:\s+"[^"]*")?\)/g)) {
    const own = url.startsWith(book.repo + '/blob/main/') && url.slice(book.repo.length + 11);
    if (own) assert.ok(fs.existsSync(own.split('#')[0]), file + ': broken repository link ' + url);
    else if (!/^(https?:|#|mailto:)/.test(url)) {
      assert.ok(fs.existsSync(path.join('chapters', url.split('#')[0])), file + ': broken link ' + url);
    }
  }
  if (rendering) continue;

  // 代码摘录 ```{.python file="……"} 与运行结果 ```{.text run="……"}。
  for (const [, attrs, body] of text.matchAll(/^```\{([^}\n]+)\}\n([\s\S]*?)^```$/gm)) {
    const src = attrs.match(/file="([^"]+)"/), run = attrs.match(/run="([^"]+)"/);
    if (src) { mustContain(body, fs.readFileSync(src[1], 'utf8'), file + ' ← ' + src[1]); excerpts++; }
    if (run) { mustContain(body, outputOf(run[1]), file + ' ← ' + run[1]); results++; }
  }
}
if (!rendering) {
  console.log(written.length + ' chapters OK: ' + figureCount + ' figures, ' + labs + ' labs, ' +
    excerpts + ' code excerpts and ' + results + ' program outputs match the repository');
} else {
  const out = '_book';
  assert.ok(fs.existsSync(path.join(out, 'index.html')), 'run quarto render first');
  for (const id of written) {
    const html = fs.readFileSync(path.join(out, 'chapters', id + '.html'), 'utf8');
    assert.match(html, /<html[^>]+lang="zh-Hans"/);
    for (const [, src] of html.matchAll(/<img src="([^"]+)"/g)) {
      if (!/^(https?:|data:)/.test(src)) assert.ok(fs.existsSync(path.join(out, 'chapters', src)), id + '.html: missing image ' + src);
    }
    for (const [, name] of html.matchAll(/data-lab="([\w-]+)"/g)) {
      assert.ok(fs.existsSync(path.join(out, 'assets/web/labs', name + '.js')), id + '.html: lab script not published: ' + name);
    }
    assert.ok(!/\?@fig-|\?<var>/.test(html), id + '.html has an unresolved cross-reference');
  }
  assert.ok(fs.existsSync(path.join(out, 'mini/weights/pretrained.json')), 'model weights not published');
  const pdf = fs.readdirSync(out).find(f => f.endsWith('.pdf'));
  const epub = fs.readdirSync(out).find(f => f.endsWith('.epub'));
  assert.ok(pdf, 'PDF not built');
  assert.ok(epub, 'EPUB not built');
  // PDF 必须嵌入 Noto CJK 字体，章标题能抽出中文，没有缺字。
  const fonts = execFileSync('pdffonts', [path.join(out, pdf)], {encoding: 'utf8'});
  assert.match(fonts, /NotoSerifCJK/, 'PDF body font is not Noto Serif CJK');
  assert.match(fonts, /NotoSansCJK/, 'PDF heading font is not Noto Sans CJK');
  const pdfText = execFileSync('pdftotext', [path.join(out, pdf), '-'], {encoding: 'utf8', maxBuffer: 1 << 26});
  const flat = pdfText.replace(/\s+/g, '');
  for (const id of written) {
    assert.ok(flat.includes('第' + (+id) + '章'), 'PDF lacks the heading 第' + (+id) + '章');
    assert.ok(flat.includes(book.chapters[+id - 1][1].replace(/\s+/g, '').slice(0, 8)), 'PDF lacks the title of chapter ' + id);
  }
  assert.ok(!pdfText.includes('\uFFFD'), 'PDF has replacement characters: a glyph is missing');
  console.log('Output OK: ' + written.length + ' HTML chapters, ' + pdf + ', ' + epub);
}
