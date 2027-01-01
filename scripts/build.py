#!/usr/bin/env python3
"""Generate the website from the sections of CV/myresume.tex."""
from pathlib import Path
import html
import re

ROOT = Path(__file__).resolve().parent.parent
tex = (ROOT / 'CV/myresume.tex').read_text(encoding='utf-8')

def group(s, pos):
    while pos < len(s) and s[pos].isspace(): pos += 1
    if pos >= len(s) or s[pos] != '{': raise ValueError(f'Expected group near {s[pos:pos+60]!r}')
    start = pos + 1
    depth = 1
    pos += 1
    while pos < len(s):
        if s[pos] == '{' and (pos == 0 or s[pos-1] != '\\'): depth += 1
        if s[pos] == '}' and (pos == 0 or s[pos-1] != '\\'):
            depth -= 1
            if depth == 0: return s[start:pos], pos + 1
        pos += 1
    raise ValueError('Unclosed LaTeX group')

def render(s):
    out = []
    i = 0
    while i < len(s):
        if s[i] == '\\':
            if s[i:i+2] == '\\\\': out.append('<br>'); i += 2; continue
            m = re.match(r'\\([a-zA-Z]+|.)', s[i:])
            if not m: raise ValueError('Invalid LaTeX command')
            cmd = m.group(1); i += len(m.group(0))
            if cmd in ('href',):
                url, i = group(s, i); label, i = group(s, i)
                if not url.startswith(('https://', 'http://', 'mailto:')): raise ValueError('Unexpected link protocol')
                out.append(f'<a href="{html.escape(url, quote=True)}">{render(label)}</a>')
            elif cmd in ('textit', 'textbf', 'texttt'):
                content, i = group(s, i); tag = {'textit':'em', 'textbf':'strong', 'texttt':'code'}[cmd]
                out.append(f'<{tag}>{render(content)}</{tag}>')
            elif cmd == "'":
                content, i = group(s, i); out.append(html.escape({'a':'á', 'e':'é', 'i':'í', 'o':'ó', 'u':'ú'}.get(content, content)))
            elif cmd in ('&', '%', '#', '_', '$'): out.append(html.escape(cmd))
            else: raise ValueError(f'Unsupported LaTeX command: \\{cmd}')
        elif s[i] in '{}': i += 1
        elif s[i] == '~': out.append(' '); i += 1
        elif s[i:i+2] == '--': out.append('–'); i += 2
        else: out.append(html.escape(s[i])); i += 1
    return re.sub(r'\s+', ' ', ''.join(out)).strip()

def section(name):
    match = re.search(r'\\section\{' + re.escape(name) + r'\}(.*?)(?=\\section\{|\\end\{document\})', tex, re.S)
    if not match: raise ValueError(f'Missing section: {name}')
    return match.group(1)

def items(s, command='resumeSubItem'):
    result = []
    for m in re.finditer(r'\\' + command + r'\s*\{\}', s):
        value, _ = group(s, m.end()); result.append(render(value))
    return result

def grouped(s):
    markers = list(re.finditer(r'\\textbf\{\{([^{}]+)\}\}', s))
    if not markers: raise ValueError('No section groups found')
    out = []
    for n, m in enumerate(markers):
        part = s[m.end():markers[n+1].start() if n+1 < len(markers) else len(s)]
        entries = items(part)
        if not entries: raise ValueError(f'No entries in {m.group(1)}')
        out.append(f'<section><h2>{html.escape(m.group(1))}</h2><ul class="entries">' + ''.join(f'<li>{v}</li>' for v in entries) + '</ul></section>')
    return ''.join(out)

teaching = items(section('Teaching'), 'resumeItem')
if not teaching: raise ValueError('No teaching entries found')
teaching_html = '<p>Teaching Assistant, KAIST</p>' + ''.join(f'<section><h2>{html.escape(m.group(1))}</h2><ul class="entries"><li>{m.group(2)}</li></ul></section>' for item in teaching if (m := re.match(r'(\d{4}):\s*(.*)', item)))
if teaching_html.count('<section>') != len(teaching): raise ValueError('Teaching entries must start with a year')

home = '''<div class="home-layout"><div><h2>About me</h2>
<p>Hello, I am Haesong Seo.</p>
<p>I am a postdoctoral researcher at the <a href="https://ribs.snu.ac.kr/">Research Institute of Basic Sciences</a> at Seoul National University, working under the supervision of Prof. Dano Kim.</p>
<p>Previously, I was a Ph.D. student at the Department of Mathematical Sciences at KAIST, where I was supervised by Prof. Yongnam Lee. I also worked as a student research assistant at the Center for Complex Geometry in IBS.</p>
<p>Here is my <a href="CV/myresume.pdf">Curriculum Vitae</a>.</p>
<p>I am interested in complex geometry, specifically:</p><ul><li>syzygies of secant varieties;</li><li>Kobayashi hyperbolicity and algebraic hyperbolicity;</li><li>Nevanlinna theory.</li></ul>
<p>Address: Room 120, Building 25, Seoul National University<br>1, Gwanak-ro, Gwanak-gu, Seoul 08826, Republic of Korea.</p></div>
<figure><img src="butterfly.png" alt="An illustration of the butterfly lemma"><figcaption><a href="https://en.wikipedia.org/wiki/Butterfly_lemma">Butterfly lemma</a>, my favorite picture.</figcaption></figure></div>'''

pages = {'index.html': ('Haesong Seo', home), 'publications.html': ('Publications', grouped(section('Publications'))), 'talks.html': ('Talks', grouped(section('Talks'))), 'teaching.html': ('Teaching', teaching_html)}
for filename, (title, content) in pages.items():
    nav = ''.join(f'<a href="{path}"{(" aria-current=\"page\"" if path == filename else "")}>{label}</a>' for path, label in [('index.html','Home'),('publications.html','Publications'),('talks.html','Talks'),('teaching.html','Teaching')])
    page = f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{title} | Haesong Seo</title><link rel="stylesheet" href="style.css"></head>
<body><header><div class="header-inner"><a class="site-name" href="index.html">Haesong Seo</a><nav aria-label="Main navigation">{nav}</nav></div></header>
<main><h1>{title}</h1>{'<p class="email">e-mail: <a href="mailto:hss1721@snu.ac.kr">hss1721 at snu dot ac dot kr</a></p>' if filename == 'index.html' else ''}{content}</main>
<footer>Haesong Seo · <a href="CV/myresume.pdf">Curriculum Vitae</a></footer></body></html>'''
    (ROOT / filename).write_text(page + '\n', encoding='utf-8')
print('Generated ' + ', '.join(pages))
