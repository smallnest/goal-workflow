#!/usr/bin/env python3
"""Render a walkthrough Markdown file as a self-contained HTML page.

Style: light "Claude" palette — warm off-white, serif headings, terracotta accent.
Layout: fixed table-of-contents sidebar on the left, content column on the right.

Usage:
    python3 md2html.py <input.md> [output.html] [--title "Page Title"]

The output is a single self-contained file: no CDN, no external assets, no build step.
Existing `data:` image URIs in the Markdown pass straight through, so embedded
screenshots keep working.
"""
from __future__ import annotations

import argparse
import html as _html
import re
import sys
from pathlib import Path

try:
    import markdown
    from markdown.extensions.toc import slugify_unicode
    HAS_MARKDOWN = True
except ImportError:  # pragma: no cover - optional dependency
    HAS_MARKDOWN = False

MD_EXTENSIONS = [
    "tables",
    "fenced_code",
    "toc",
    "attr_list",
    "sane_lists",
    "md_in_html",
]

CSS = """
:root {
  --bg:          #FAF9F5;
  --surface:     #FFFFFF;
  --surface-alt: #F5F4EF;
  --rail:        #F3F1EA;
  --ink:         #1F1E1D;
  --ink-soft:    #5C5A56;
  --ink-faint:   #8A8880;
  --rule:        #E5E4DF;
  --accent:      #C15F3C;
  --accent-soft: #F0E4DE;
  --ok:          #2F6F4E;
  --code-bg:     #F3F1EA;
  --serif: "Copernicus", "Tiempos Text", Georgia, "Songti SC", "Noto Serif SC", serif;
  --sans:  "Styrene B", -apple-system, BlinkMacSystemFont, "Segoe UI",
           "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", sans-serif;
  --mono:  "SF Mono", ui-monospace, "JetBrains Mono", Menlo, Consolas, monospace;
  --rail-w: 272px;
}
* { box-sizing: border-box; }
html { -webkit-text-size-adjust: 100%; scroll-behavior: smooth; }
body {
  margin: 0; background: var(--bg); color: var(--ink);
  font-family: var(--sans); font-size: 16px; line-height: 1.75;
  font-feature-settings: "kern" 1;
}

/* ---------- fixed left rail ---------- */
nav.toc {
  position: fixed; top: 0; left: 0; bottom: 0; width: var(--rail-w);
  background: var(--rail); border-right: 1px solid var(--rule);
  padding: 32px 20px 40px; overflow-y: auto; overscroll-behavior: contain;
}
nav.toc .rail-title {
  font-family: var(--serif); font-size: 15px; font-weight: 600;
  line-height: 1.4; color: var(--ink); margin: 0 0 4px;
}
nav.toc .rail-meta {
  font-size: 11.5px; color: var(--ink-faint); margin: 0 0 22px;
  padding-bottom: 16px; border-bottom: 1px solid var(--rule);
}
nav.toc ol { list-style: none; margin: 0; padding: 0; counter-reset: sec; }
nav.toc li { margin: 0; }
nav.toc a {
  display: block; padding: 5px 10px 5px 12px; margin: 1px 0;
  color: var(--ink-soft); text-decoration: none; font-size: 13.5px;
  line-height: 1.45; border-left: 2px solid transparent; border-radius: 0 4px 4px 0;
  transition: background .12s, color .12s, border-color .12s;
}
nav.toc a:hover { background: rgba(193,95,60,.07); color: var(--ink); }
nav.toc a.active {
  color: var(--accent); font-weight: 600;
  border-left-color: var(--accent); background: var(--accent-soft);
}
nav.toc .lvl-3 a { padding-left: 26px; font-size: 12.5px; color: var(--ink-faint); }
nav.toc .lvl-3 a.active { color: var(--accent); }
nav.toc .rail-foot {
  margin-top: 24px; padding-top: 14px; border-top: 1px solid var(--rule);
  font-size: 11px; color: var(--ink-faint);
}

/* ---------- content column ---------- */
.page {
  margin-left: var(--rail-w);
  padding: 0 40px 120px;
}
main { max-width: 860px; margin: 0 auto; }

header.doc { padding: 64px 0 30px; border-bottom: 1px solid var(--rule); margin-bottom: 38px; }
header.doc .eyebrow {
  font-size: 12px; letter-spacing: .1em; text-transform: uppercase;
  color: var(--accent); font-weight: 600; margin-bottom: 12px;
}
header.doc h1 {
  font-family: var(--serif); font-size: 38px; line-height: 1.2;
  font-weight: 500; margin: 0 0 14px; letter-spacing: -.01em;
}
header.doc .sub { color: var(--ink-soft); font-size: 14.5px; margin: 0; }
header.doc .sub code { font-size: 13px; }

main h2 {
  font-family: var(--serif); font-size: 26px; font-weight: 500;
  margin: 60px 0 18px; padding-bottom: 10px; border-bottom: 1px solid var(--rule);
  letter-spacing: -.005em; scroll-margin-top: 24px;
}
main h3 { font-size: 18px; font-weight: 600; margin: 38px 0 13px; scroll-margin-top: 24px; }
main h4 { font-size: 15px; font-weight: 600; margin: 26px 0 10px; color: var(--ink-soft); scroll-margin-top: 24px; }
main h2:first-child, main h3:first-child { margin-top: 0; }

p { margin: 0 0 16px; }
a { color: var(--accent); text-decoration: none; border-bottom: 1px solid var(--accent-soft); }
a:hover { border-bottom-color: var(--accent); }
strong { font-weight: 600; }
hr { border: 0; border-top: 1px solid var(--rule); margin: 46px 0; }

ul, ol { margin: 0 0 16px; padding-left: 24px; }
li { margin: 6px 0; }
li > ul, li > ol { margin: 6px 0; }

blockquote {
  margin: 20px 0; padding: 14px 20px; background: var(--accent-soft);
  border-left: 3px solid var(--accent); border-radius: 0 6px 6px 0;
  color: var(--ink-soft); font-size: 14.5px;
}
blockquote p:last-child { margin-bottom: 0; }

code {
  font-family: var(--mono); font-size: 13.5px; background: var(--code-bg);
  padding: 2px 6px; border-radius: 4px; color: #7A3B22;
}
pre {
  background: var(--surface); border: 1px solid var(--rule); border-radius: 10px;
  padding: 18px 20px; overflow-x: auto; margin: 18px 0;
  box-shadow: 0 1px 2px rgba(31,30,29,.04);
}
pre code {
  background: none; padding: 0; color: var(--ink); font-size: 13px;
  line-height: 1.65; display: block; white-space: pre;
}

.table-wrap {
  overflow-x: auto; margin: 20px 0;
  border: 1px solid var(--rule); border-radius: 10px;
}
table { border-collapse: collapse; width: 100%; font-size: 14.5px; background: var(--surface); }
th, td { text-align: left; padding: 10px 14px; border-bottom: 1px solid var(--rule); vertical-align: top; }
th {
  background: var(--surface-alt); font-weight: 600; font-size: 13px;
  letter-spacing: .02em; color: var(--ink-soft); white-space: nowrap;
}
tr:last-child td { border-bottom: 0; }
td code { white-space: nowrap; }

img { max-width: 100%; height: auto; border-radius: 8px; border: 1px solid var(--rule); }

.cb { font-family: var(--mono); }
.cb.done { color: var(--ok); }
.cb.todo { color: var(--ink-faint); }

/* ---------- responsive / print ---------- */
@media (max-width: 1080px) {
  nav.toc { position: static; width: auto; border-right: 0; border-bottom: 1px solid var(--rule);
            padding: 20px 24px; max-height: none; }
  nav.toc .rail-foot { display: none; }
  .page { margin-left: 0; padding: 0 24px 80px; }
  header.doc { padding-top: 36px; }
  header.doc h1 { font-size: 29px; }
  main h2 { font-size: 22px; margin-top: 44px; }
}
@media print {
  body { background: #fff; }
  nav.toc { display: none; }
  .page { margin-left: 0; padding: 0; }
  pre, blockquote, .table-wrap { break-inside: avoid; }
  main h2 { break-after: avoid; }
}
"""

# Scroll-spy: highlight the rail entry for the section currently in view.
SCRIPT = """
(function () {
  var links = Array.prototype.slice.call(document.querySelectorAll('nav.toc a[href^="#"]'));
  if (!links.length) return;
  var byId = {};
  links.forEach(function (a) { byId[decodeURIComponent(a.getAttribute('href').slice(1))] = a; });
  var targets = Object.keys(byId)
    .map(function (id) { return document.getElementById(id); })
    .filter(Boolean);
  if (!targets.length) return;

  var current = null;
  function setActive(el) {
    if (current === el) return;
    if (current) current.classList.remove('active');
    current = el;
    if (el) el.classList.add('active');
  }
  function onScroll() {
    // The section whose top is the last one above the 25% viewport line wins.
    var line = window.scrollY + window.innerHeight * 0.25;
    var best = null;
    for (var i = 0; i < targets.length; i++) {
      if (targets[i].offsetTop <= line) best = targets[i];
      else break;
    }
    setActive(best ? byId[best.id] : null);
  }
  window.addEventListener('scroll', onScroll, { passive: true });
  window.addEventListener('resize', onScroll);
  onScroll();
})();
"""


def split_title(md_text: str) -> tuple[str, str]:
    """Pull the leading `# Title` off the document. Returns (title, rest)."""
    m = re.match(r"#\s+(.+?)\s*\n", md_text)
    if not m:
        return "Walkthrough", md_text
    return m.group(1).strip(), md_text[m.end():]


def render_toc(toc_tokens: list[dict], title: str, meta_html: str) -> str:
    """Build the sidebar list from the toc extension's token tree (h2/h3 only)."""
    items: list[str] = []

    def walk(tokens: list[dict]) -> None:
        for tok in tokens:
            if tok["level"] in (2, 3):
                # toc_tokens' name is already HTML-escaped by the extension; unescape
                # first so we escape exactly once and never emit `&amp;amp;`.
                name = _html.escape(_html.unescape(tok["name"]))
                items.append(
                    f'<li class="lvl-{tok["level"]}">'
                    f'<a href="#{tok["id"]}">{name}</a></li>'
                )
            walk(tok.get("children", []))

    walk(toc_tokens)
    return (
        '<nav class="toc">\n'
        f'  <p class="rail-title">{_html.escape(title)}</p>\n'
        f'  <p class="rail-meta">{meta_html}</p>\n'
        f'  <ol>{"".join(items)}</ol>\n'
        '  <div class="rail-foot">Generated by the walkthrough skill</div>\n'
        "</nav>"
    )


PAGE = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<style>{css}</style>
</head>
<body>
{toc}
<div class="page">
  <header class="doc">
    <div class="eyebrow">{eyebrow}</div>
    <h1>{title}</h1>
    <p class="sub">{sub}</p>
  </header>
  <main>
{body}
  </main>
</div>
<script>{script}</script>
</body>
</html>
"""


def _slugify_unicode(text: str, seen: dict[str, int]) -> str:
    slug = re.sub(r"[^\w\s-]", "", text.strip().lower(), flags=re.UNICODE)
    slug = re.sub(r"[\s_]+", "-", slug).strip("-") or "section"
    count = seen.get(slug, 0)
    seen[slug] = count + 1
    return slug if count == 0 else f"{slug}-{count}"


def _render_inline_stdlib(text: str) -> str:
    tokens: list[str] = []

    def stash(html_fragment: str) -> str:
        tokens.append(html_fragment)
        return f"\x00TOK{len(tokens) - 1}\x00"

    # Preserve inline code and links/images before escaping plain text.
    text = re.sub(
        r"`([^`]+)`",
        lambda m: stash(f"<code>{_html.escape(m.group(1))}</code>"),
        text,
    )
    text = re.sub(
        r"!\[([^\]]*)\]\(([^)]+)\)",
        lambda m: stash(
            f'<img alt="{_html.escape(m.group(1))}" src="{_html.escape(m.group(2), quote=True)}">'
        ),
        text,
    )
    text = re.sub(
        r"\[([^\]]+)\]\(([^)]+)\)",
        lambda m: stash(
            f'<a href="{_html.escape(m.group(2), quote=True)}">{_html.escape(m.group(1))}</a>'
        ),
        text,
    )

    escaped = _html.escape(text)
    escaped = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", escaped)
    escaped = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<em>\1</em>", escaped)
    for idx, frag in enumerate(tokens):
        escaped = escaped.replace(f"\x00TOK{idx}\x00", frag)
    return escaped


def _is_table_sep(line: str) -> bool:
    s = line.strip()
    return "|" in s and bool(re.match(r"^\|?[\s:|-]+\|?$", s)) and "-" in s


def _split_row(line: str) -> list[str]:
    s = line.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|"):
        s = s[:-1]
    return [cell.strip() for cell in s.split("|")]


def _render_markdown_stdlib(md_text: str) -> tuple[str, list[dict]]:
    lines = md_text.splitlines()
    n = len(lines)
    i = 0
    out: list[str] = []
    toc_tokens: list[dict] = []
    seen_slugs: dict[str, int] = {}

    while i < n:
        line = lines[i]
        stripped = line.strip()

        if not stripped:
            i += 1
            continue

        # Fenced code blocks (``` or ````)
        fm = re.match(r"^(`{3,}|~{3,})(.*)$", stripped)
        if fm:
            fence = fm.group(1)
            lang = fm.group(2).strip().split()[0] if fm.group(2).strip() else ""
            code_lines: list[str] = []
            i += 1
            while i < n and not re.match(
                rf"^{re.escape(fence[0])}{{{len(fence)},}}\s*$", lines[i].strip()
            ):
                code_lines.append(lines[i])
                i += 1
            i += 1  # consume closing fence
            cls = f' class="language-{_html.escape(lang)}"' if lang else ""
            code_html = _html.escape("\n".join(code_lines))
            out.append(f"<pre><code{cls}>{code_html}</code></pre>")
            continue

        # Headings
        hm = re.match(r"^(#{1,6})\s+(.+?)\s*#*$", stripped)
        if hm:
            lvl = len(hm.group(1))
            raw = hm.group(2).strip()
            plain = re.sub(r"[`*_]", "", raw)
            slug = _slugify_unicode(plain, seen_slugs)
            out.append(f'<h{lvl} id="{slug}">{_render_inline_stdlib(raw)}</h{lvl}>')
            if lvl in (2, 3):
                toc_tokens.append(
                    {"level": lvl, "id": slug, "name": _html.escape(plain), "children": []}
                )
            i += 1
            continue

        # Horizontal rule
        if re.match(r"^([-*_])(?:\s*\1){2,}\s*$", stripped):
            out.append("<hr>")
            i += 1
            continue

        # Blockquote
        if stripped.startswith(">"):
            bq_lines: list[str] = []
            while i < n and lines[i].strip().startswith(">"):
                bq_lines.append(re.sub(r"^>\s?", "", lines[i].lstrip()))
                i += 1
            inner = "<br>\n".join(_render_inline_stdlib(l) for l in bq_lines if l.strip())
            out.append(f"<blockquote><p>{inner}</p></blockquote>")
            continue

        # Pipe table
        if "|" in stripped and i + 1 < n and _is_table_sep(lines[i + 1]):
            headers = _split_row(lines[i])
            i += 2
            rows: list[list[str]] = []
            while i < n and "|" in lines[i] and lines[i].strip():
                rows.append(_split_row(lines[i]))
                i += 1
            th = "".join(f"<th>{_render_inline_stdlib(c)}</th>" for c in headers)
            tb = "".join(
                "<tr>" + "".join(f"<td>{_render_inline_stdlib(c)}</td>" for c in r) + "</tr>"
                for r in rows
            )
            out.append(f"<table><thead><tr>{th}</tr></thead><tbody>{tb}</tbody></table>")
            continue

        # Unordered / ordered lists
        lm = re.match(r"^(\s*)([-*+]|\d+\.)\s+(.*)$", line)
        if lm:
            ordered = lm.group(2)[0].isdigit()
            tag = "ol" if ordered else "ul"
            items: list[str] = []
            pat = r"^(\s*)(\d+\.)\s+(.*)$" if ordered else r"^(\s*)([-*+])\s+(.*)$"
            while i < n:
                m = re.match(pat, lines[i])
                if not m:
                    break
                items.append(f"<li>{_render_inline_stdlib(m.group(3))}</li>")
                i += 1
            out.append(f"<{tag}>{''.join(items)}</{tag}>")
            continue

        # Paragraph
        para: list[str] = []
        while i < n and lines[i].strip():
            cur_s = lines[i].strip()
            if (
                re.match(r"^(#{1,6})\s+", cur_s)
                or re.match(r"^(`{3,}|~{3,})", cur_s)
                or cur_s.startswith(">")
                or re.match(r"^([-*_])(?:\s*\1){2,}\s*$", cur_s)
                or re.match(r"^\s*([-*+]|\d+\.)\s+", lines[i])
            ):
                break
            para.append(cur_s)
            i += 1
        out.append(f"<p>{_render_inline_stdlib(' '.join(para))}</p>")

    return "\n".join(out), toc_tokens


def _replace_task_checkboxes(body_html: str) -> str:
    return re.sub(
        r"(<li[^>]*>\s*)\[([ xX])\] ",
        lambda m: m.group(1)
        + (
            '<span class="cb done">☑</span> '
            if m.group(2).lower() == "x"
            else '<span class="cb todo">☐</span> '
        ),
        body_html,
    )


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(
        description="Render a walkthrough Markdown file as a self-contained HTML page."
    )
    parser.add_argument("src", help="Input Markdown file")
    parser.add_argument("dst", nargs="?", default=None, help="Optional output HTML path")
    parser.add_argument("--title", default=None, help="Override page title")
    ns = parser.parse_args(argv)

    src = Path(ns.src)
    if not src.is_file():
        sys.exit(f"error: no such file: {src}")
    dst = Path(ns.dst) if ns.dst else src.with_suffix(".html")

    md_text = src.read_text(encoding="utf-8")
    doc_title, body_md = split_title(md_text)
    if ns.title:
        doc_title = ns.title

    if HAS_MARKDOWN:
        md = markdown.Markdown(
            extensions=MD_EXTENSIONS,
            extension_configs={
                # slugify_unicode keeps CJK in the anchor (#先说人话) instead of
                # collapsing every Chinese heading to the same unusable `#_1`, `#_2`.
                "toc": {"permalink": False, "slugify": slugify_unicode}
            },
        )
        body = md.convert(body_md)
        toc_tokens = md.toc_tokens
    else:
        body, toc_tokens = _render_markdown_stdlib(body_md)

    body = _replace_task_checkboxes(body)

    # Wrap tables so wide ones scroll instead of overflowing the column.
    body = body.replace("<table>", '<div class="table-wrap"><table>').replace(
        "</table>", "</table></div>"
    )

    # The leading blockquote's first line doubles as the subtitle under the H1.
    sub_html = ""
    sub_match = re.search(r'<blockquote>\s*<p>(.*?)</p>', body, re.S)
    if sub_match:
        sub_html = sub_match.group(1).strip()

    page = PAGE.format(
        title=_html.escape(doc_title),
        css=CSS,
        script=SCRIPT,
        toc=render_toc(toc_tokens, doc_title, sub_html),
        eyebrow="Walkthrough",
        sub=sub_html,
        body=body,
    )
    dst.write_text(page, encoding="utf-8")
    print(f"wrote {dst} ({len(page):,} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
