// 按 VS Code Markdown 预览的方式（markdown-it，html: true，加 @vscode/markdown-it-katex）
// 解析讲解或学习文档，报告预览里会出错的地方。由 check_render.sh 调用。
// 检查：
//   1. 解析后的普通文本里还有 $、\命令、^{、_{：公式没被识别，预览会显示原文
//      （金额写成 \$5、代码和变量放进反引号，就不算）
//   2. HTML 块里有 $：<div> 和内容之间没空行，公式被吞进 HTML
//   3. <span> 等行内标签包着 $…$
//   4. 每个公式交给 katex.renderToString(..., {throwOnError: true}) 不报错
//   5. 表格每一行的单元格数和表头一致（公式和代码里的 | 都会被当成列分隔符）
// 用法：node check_render.cjs 文档1.md 文档2.md ...（NODE_PATH 指向装好依赖的 node_modules）
"use strict";
const fs = require("fs");
const MarkdownIt = require("markdown-it");
const katexPluginModule = require("@vscode/markdown-it-katex");
const katexPlugin = katexPluginModule.default || katexPluginModule;
const katex = require("katex");

const md = new MarkdownIt({ html: true }).use(katexPlugin);
// 不把转义字符并进普通文本：\$ 解析成单独的 text_special，写成 \$5 的金额不算“公式没被识别”
md.core.ruler.disable("text_join");

const LEFTOVER = [
  [/\$/, "$"],
  [/\\[A-Za-z]+/, "\\命令"],
  [/\^\{/, "^{"],
  [/_\{/, "_{"],
];
const INLINE_TAG_MATH = /<(span|font|b|i|em|strong|small|sub|sup|mark|u)\b[^>]*>[^<]*\$/i;

function short(s) {
  s = s.replace(/\s+/g, " ").trim();
  return s.length > 70 ? s.slice(0, 70) + "…" : s;
}

// 和 markdown-it 14 一样切表格行：按没转义的 | 切。反引号和 $…$ 里的 | 也会切列，只有 \| 不切
function splitRow(line) {
  let s = line.trim();
  if (s.startsWith("|")) s = s.slice(1);
  if (s.endsWith("|") && !s.endsWith("\\|")) s = s.slice(0, -1);
  const cells = [];
  let cur = "";
  for (let i = 0; i < s.length; i++) {
    const ch = s[i];
    if (ch === "\\" && s[i + 1] === "|") { cur += "\\|"; i++; continue; }
    if (ch === "|") { cells.push(cur); cur = ""; continue; }
    cur += ch;
  }
  cells.push(cur);
  return cells.length;
}

function checkFile(path) {
  const src = fs.readFileSync(path, "utf8");
  const lines = src.split("\n");
  const problems = [];
  const add = (line, kind, text) => problems.push(`${path}:${line}  ${kind}  ${short(text)}`);

  // 3. 行内标签包公式（按源码查，代码块里的不算）
  let inFence = false;
  lines.forEach((l, i) => {
    if (/^\s*(```|~~~)/.test(l)) inFence = !inFence;
    if (!inFence && INLINE_TAG_MATH.test(l)) add(i + 1, "行内标签包着公式", l);
  });

  const tokens = md.parse(src, {});
  let mathCount = 0;
  let blockLine = 1;
  for (const t of tokens) {
    if (t.map) blockLine = t.map[0] + 1;

    if (t.type === "html_block" && /\$/.test(t.content)) {
      add(blockLine, "公式被吞进 HTML 块（<div> 前后要空一行）", t.content);
    }
    if (t.type === "math_block" || t.type === "math_block_eqno") {
      mathCount++;
      try { katex.renderToString(t.content, { throwOnError: true, displayMode: true }); }
      catch (e) { add(blockLine, "公式报错", `${e.message} ← ${t.content}`); }
    }
    if (t.type === "table_open" && t.map) {
      const [start, end] = t.map;
      const want = splitRow(lines[start]);
      for (let i = start + 2; i < end; i++) {
        if (!lines[i].trim()) continue;
        const got = splitRow(lines[i]);
        if (got !== want) add(i + 1, `表格这一行 ${got} 格、表头 ${want} 格（公式里的 | 换成 \\mid、\\lvert \\rvert，代码里的 | 写成 \\|）`, lines[i]);
      }
    }
    if (t.type !== "inline" || !t.children) continue;
    for (const c of t.children) {
      if (c.type === "math_inline") {
        mathCount++;
        try { katex.renderToString(c.content, { throwOnError: true, displayMode: false }); }
        catch (e) { add(blockLine, "公式报错", `${e.message} ← ${c.content}`); }
      } else if (c.type === "text") {
        for (const [re, name] of LEFTOVER) {
          if (re.test(c.content)) { add(blockLine, `文本里有 ${name}（公式没被识别）`, c.content); break; }
        }
      } else if (c.type === "html_inline" && /\$/.test(c.content)) {
        add(blockLine, "公式在行内 HTML 里", c.content);
      }
    }
  }
  return { problems, mathCount };
}

const files = process.argv.slice(2);
if (!files.length) {
  console.error("用法：bash check_render.sh 文档1.md 文档2.md ...");
  process.exit(2);
}
let total = 0;
for (const f of files) {
  const { problems, mathCount } = checkFile(f);
  problems.forEach((p) => console.log(p));
  console.log(`${f}：${mathCount} 个公式，${problems.length} 处问题`);
  total += problems.length;
}
process.exit(total ? 1 : 0);
