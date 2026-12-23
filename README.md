# 大语言模型原理

写给程序员的中文开源书，不预设任何 AI 或算法经验。从“给一段文字，猜下一个字”讲起，一步一步写出一个能训练、能说话的 Transformer，再把它和今天的大模型对照起来。

- 在线阅读：[GitHub Pages](https://liangshuai.github.io/transformer/)，每一章都有可以操作的工具，导航栏可下载 PDF 和 EPUB。
- 贯穿全书的小模型：110976 个参数，只用 Python 和 NumPy，普通电脑上不到两分钟训练好，代码在 [`mini/`](mini)。
- 书稿：`chapters/NN.md`；目录：`book.json`；配套脚本：`examples/`；插图：`scripts/figs/` 生成到 `assets/figures/`；交互工具：`assets/web/labs/`。

## 运行小模型

```sh
pip install numpy
python3 examples/01_next_char.py   # 用训练好的模型接话
python3 -m mini.train              # 从随机数开始重新训练
python3 -m mini.finetune           # 教它问答
```

## 构建

书用 [Quarto](https://quarto.org/) 构建，一份 Markdown 同时输出网页、PDF 和 EPUB。工具链与[《SGLang 源码解析》](https://github.com/liangshuai/sglang)相同。

```sh
npm run check                      # 书稿检查：逐行核对正文里的代码摘录和运行结果
npm run check:rerun                # 重跑全部脚本，与保存的运行记录比对
pip install quarto-cli==1.11.10    # 版本与 .github/workflows/book.yml 一致
quarto preview                     # 本地预览网页
quarto render && npm run check:output
```

出 PDF 需要 XeLaTeX、中文宏包、Noto CJK 字体和 `rsvg-convert`。Ubuntu 上：

```sh
sudo apt-get install texlive-xetex texlive-lang-chinese texlive-latex-recommended texlive-latex-extra \
  texlive-fonts-recommended lmodern librsvg2-bin fonts-noto-cjk poppler-utils
```

## 发布

推送到 `main` 后，`.github/workflows/book.yml` 自动检查、构建并部署到 GitHub Pages。仓库的 Settings → Pages → Build and deployment → Source 需要设为 GitHub Actions。

写作、核对与发布规范见 [AGENTS.md](AGENTS.md)（`CLAUDE.md` 是它的软链接）。
