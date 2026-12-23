-- 三种输出共用的排版处理，不改书稿。
--
-- 1. 代码块上的出处。```{.python file="mini/model.py"} 是仓库里的代码摘录，网页上显示路径并链接到文件；
--    ```{.text run="02_ngram"} 是脚本的输出，网页上显示运行它的命令。
--    scripts/check.mjs 核对它们与仓库一致。
-- 2. 交互工具 ::: {.lab data-lab="名字"}。网页上给出锚点，由 reader.html 装入操作界面；
--    PDF 和 EPUB 里不能操作，保留说明文字，并附上网页地址。
-- 3. 公式后面的标点不落到下一行开头。
local REPO = "https://github.com/liangshuai/transformer/blob/main/"
local SITE = "https://liangshuai.github.io/transformer/chapters/"

local function is_web() return quarto.doc.is_format("html:js") end

local function path_inlines(path)
  local out = pandoc.List()
  for part in path:gmatch("[^/]+/?") do
    if #out > 0 then out:insert(pandoc.RawInline("html", "<wbr>")) end
    out:insert(pandoc.Str(part))
  end
  return out
end

function CodeBlock(block)
  local file, run = block.attributes["file"], block.attributes["run"]
  if not (file or run) then return nil end
  block.attributes["file"], block.attributes["run"] = nil, nil
  if not is_web() then return block end
  local label
  if file then
    label = { pandoc.Link(path_inlines(file), REPO .. file) }
  else
    local target = run:match("^mini%.") and run:gsub("%.", "/") .. ".py" or "examples/" .. run .. ".py"
    local command = run:match("^mini%.") and "python3 -m " .. run or "python3 " .. target
    label = { pandoc.Link({ pandoc.Str(command) }, REPO .. target), pandoc.Str("\u{00A0}的输出") }
  end
  return pandoc.Div({ pandoc.Para(label), block }, pandoc.Attr("", { "source-listing" }))
end

function Div(div)
  local name = div.classes:includes("lab") and div.attributes["data-lab"] or div.attributes["lab"]
  if not name then return nil end
  div.identifier = "lab-" .. name
  if is_web() then return div end
  local url = SITE .. name:sub(1, 2) .. ".html#lab-" .. name   -- 名字以两位章号开头
  div.content:insert(pandoc.Para({ pandoc.Str("这个工具在网页版里可以操作："), pandoc.Link({ pandoc.Str(url) }, url) }))
  return pandoc.BlockQuote(div.content)
end

local CLOSING = { ["，"] = true, ["。"] = true, ["、"] = true, ["；"] = true, ["："] = true, ["）"] = true, ["”"] = true, ["？"] = true, ["！"] = true }

function Inlines(inlines)
  if not is_web() then return nil end
  local out = pandoc.List()
  local i = 1
  while i <= #inlines do
    local el, after = inlines[i], inlines[i + 1]
    local mark = nil
    if el.t == "Math" and after and after.t == "Str" then
      mark = after.text:sub(1, (utf8.offset(after.text, 2) or #after.text + 1) - 1)
    end
    if mark and CLOSING[mark] then
      out:insert(pandoc.Span({ el, pandoc.Str(mark) }, pandoc.Attr("", { "nowrap" })))
      local rest = after.text:sub(#mark + 1)
      if rest ~= "" then out:insert(pandoc.Str(rest)) end
      i = i + 2
    else
      out:insert(el)
      i = i + 1
    end
  end
  return out
end
