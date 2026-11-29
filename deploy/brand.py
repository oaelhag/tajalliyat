#!/usr/bin/env python3
"""الهوية البصرية: (1) صفحة /brand/ (دليل + ملفات) مغلقة أمام الفهرسة، (2) تطبيق الهوية على الموقع (BRAND=1: أيقونات، رمز الرأس، صورة المشاركة).
الاستعمال: brand.py <مجلد-الإخراج> [--apply]"""
import sys, shutil, pathlib, re, io

HERE = pathlib.Path(__file__).parent
SRC = HERE.parent / 'brand'
OUT = pathlib.Path(sys.argv[1])
APPLY = '--apply' in sys.argv[2:]


def die(m):
    sys.exit('brand: ' + m)

# ───── 1) صفحة /brand/ ─────
B = OUT / 'brand'
if B.exists():
    shutil.rmtree(B)
B.mkdir()
for d in ('logo', 'icons', 'patterns', 'social', 'email', 'appicons'):
    shutil.copytree(SRC / d, B / d, ignore=shutil.ignore_patterns('*.js', '*.py', '__pycache__'))
for f in ('tokens.css', 'tokens.json'):
    shutil.copy(SRC / f, B / f)
g = (SRC / 'GUIDELINES.html').read_text(encoding='utf-8')
if g.count('<meta charset="utf-8">') != 1:
    die('charset anchor not found')
g = g.replace('<meta charset="utf-8">', '<meta charset="utf-8"><meta name="robots" content="noindex,nofollow">', 1)
(B / 'index.html').write_text(g, encoding='utf-8')
rb = OUT / 'robots.txt'
if rb.exists():
    t = rb.read_text(encoding='utf-8')
    if 'Disallow: /brand/' not in t:
        rb.write_text(t.rstrip('\n') + '\nDisallow: /brand/\n', encoding='utf-8')
print('brand: /brand/ page + assets copied')

# ───── 2) تطبيق الهوية (معاينة أو نشر) ─────
if not APPLY:
    sys.exit(0)
for n in ('icon-512', 'icon-192', 'favicon-48', 'icon-maskable-512', 'icon-maskable-192', 'apple-touch-icon'):
    shutil.copy(SRC / 'appicons' / (n + '.png'), OUT / (n + '.png'))
shutil.copy(SRC / 'logo' / 'app-icon.svg', OUT / 'icon.svg')
# صورة المشاركة الافتراضية
from PIL import Image
Image.open(SRC / 'social' / 'og-ar.png').convert('RGB').save(OUT / 'og' / 'default.jpg', quality=88, optimize=True)
# رمز الرأس في التطبيق العربي: نجمة بنقطة النور
MARK = ('<svg viewBox="0 0 64 64" fill="none" stroke="currentColor" stroke-width="2.6" aria-hidden="true"><rect x="14" y="14" width="36" height="36"/>'
        '<rect x="14" y="14" width="36" height="36" transform="rotate(45 32 32)"/><circle cx="32" cy="32" r="5.2" fill="currentColor" stroke="none"/></svg>')
ip = OUT / 'index.html'
s = ip.read_text(encoding='utf-8')
pat = re.compile(r'(<a class="brand" href="#today">)<svg.*?</svg>', re.S)
if len(pat.findall(s)) != 1:
    die('header brand svg not found')
ip.write_text(pat.sub(lambda m: m.group(1) + MARK, s, count=1), encoding='utf-8')
# الصفحة الإنجليزية: النقطة في رمز الرأس
ep = OUT / 'en' / 'index.html'
if ep.exists():
    e = ep.read_text(encoding='utf-8')
    a = '<rect x="14" y="14" width="36" height="36" transform="rotate(45 32 32)"/></g></svg>'
    if a in e and 'r="5.2"' not in e:
        e = e.replace(a, '<rect x="14" y="14" width="36" height="36" transform="rotate(45 32 32)"/></g><circle cx="32" cy="32" r="5.2" fill="currentColor"/></svg>')
        ep.write_text(e, encoding='utf-8')
print('brand: identity applied (icons, header mark, default share image)')
