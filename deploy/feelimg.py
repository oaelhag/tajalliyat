#!/usr/bin/env python3
"""صور المشاعر (brand/feelings/*.webp): لافتة أعلى بطاقة الشعور في التطبيق، وصورة بعد رأس صفحة كل شعور الثابتة.
علم FEELIMG=1. الشعور بلا صورة لا يتغيّر. الاستعمال: feelimg.py <مجلد-الإخراج>"""
import sys, json, pathlib, shutil, html

HERE = pathlib.Path(__file__).parent
SRC = HERE.parent / 'brand' / 'feelings'
OUT = pathlib.Path(sys.argv[1])
ALT = json.loads((SRC / 'alt.json').read_text(encoding='utf-8'))


def die(m):
    sys.exit('feelimg: ' + m)

(OUT / 'images' / 'feel').mkdir(parents=True, exist_ok=True)
for k in ALT:
    shutil.copy(SRC / f'{k}.webp', OUT / 'images' / 'feel' / f'{k}.webp')

# التطبيق
ip = OUT / 'index.html'
s = ip.read_text(encoding='utf-8')
A = "h('div',{class:'fcard '+f.hue},\n      h('p',{class:'eyebrow'},'حين تشعر أنك '+f.label),"
if s.count(A) != 1 or s.count('function feel(id){') != 1:
    die('feel() anchors not found')
s = s.replace(A, "h('div',{class:'fcard '+f.hue},\n      feelImg(f.id),h('p',{class:'eyebrow'},'حين تشعر أنك '+f.label),", 1)
JS = ("const FIMG=" + json.dumps(ALT, ensure_ascii=False) + ";\n"
      "function feelImg(id){return FIMG[id]?h('img',{class:'fimg',src:'images/feel/'+id+'.webp',alt:FIMG[id],width:1200,height:900,decoding:'async'}):null;}\n"
      "function feel(id){")
s = s.replace('function feel(id){', JS, 1)
CSS = '<style id="fimg-css">.fimg{display:block;width:100%;height:auto;aspect-ratio:4/3;max-height:340px;object-fit:cover;border-radius:14px;background:var(--lapis-soft)}</style>'
i = s.rfind('</style>') + len('</style>')
s = s[:i] + '\n' + CSS + s[i:]
ip.write_text(s, encoding='utf-8')

# الصفحات الثابتة /feel/<id>/
n = 0
for k, alt in ALT.items():
    p = OUT / 'feel' / k / 'index.html'
    if not p.exists():
        continue
    t = p.read_text(encoding='utf-8')
    if t.count('</header>') < 1 or t.count('</style>') != 1:
        die('static page anchors not found: ' + k)
    fig = (f'<figure class="fimgfig"><img src="/images/feel/{k}.webp" alt="{html.escape(alt, quote=True)}" width="1200" height="900" loading="lazy" decoding="async"></figure>')
    t = t.replace('</header>', '</header>\n' + fig, 1)
    t = t.replace('</style>', '.fimgfig{margin:0 0 6px}.fimgfig img{display:block;width:100%;height:auto;aspect-ratio:4/3;max-height:360px;object-fit:cover;border-radius:16px}</style>', 1)
    p.write_text(t, encoding='utf-8')
    n += 1
print(f'feelimg: {len(ALT)} images; app banner + {n} static pages')
