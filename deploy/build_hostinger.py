"""يبني نسخة الاستضافة (فرع hostinger) من مخرجات main.
الاستعمال:  python3 deploy/build_hostinger.py <مجلد main> <مجلد hostinger>
ما يفعله: ينسخ الصفحات الثابتة المولَّدة (n/ وfeel/ وbooks/ وog/ وبيانات الموقع) من main ويضيف إلى رأس كل صفحة ما تختص به الاستضافة
(الأيقونات والمانيفست وعدّاد stats.js). ولا يمسّ index.html وen/ وbrand/ وvideo وrisala (يُعالَج كلٌّ بخطوته).
لا يعتمد على مسارات مطلقة: روابط الصفحات المولَّدة نسبية وتعمل على جذر النطاق."""
import sys, pathlib, shutil, re, hashlib
SRC, DST = map(pathlib.Path, sys.argv[1:3])
INJ = ('<link rel="icon" href="/icon.svg" type="image/svg+xml">\n<link rel="icon" href="/favicon-48.png" sizes="48x48" type="image/png">\n'
       '<link rel="apple-touch-icon" href="/apple-touch-icon.png">\n<link rel="manifest" href="/manifest.webmanifest">\n<script src="/stats.js" defer></script>\n')
def inject(h):
    h = h.replace('<link rel="icon" href="data:,">', '')
    if 'rel="manifest"' in h: return h
    return h.replace('</head>', INJ + '</head>', 1)
pages = [p for p in SRC.glob('n/*/index.html')] + [SRC/'feel/index.html'] + list(SRC.glob('feel/*/index.html')) + \
        [SRC/'books/index.html'] + list(SRC.glob('books/*/index.html'))
for p in pages:
    rel = p.relative_to(SRC); out = DST/rel; out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(inject(p.read_text(encoding='utf-8')), encoding='utf-8')
# غير المحقون: ملفات تُنسخ كما هي
for f in ['data.js', 'guide.html', 'og_list.json', 'stats.json', 'prod.js', 'news.js', 'bookx.js']:
    shutil.copyfile(SRC/f, DST/f)
shutil.rmtree(DST/'og', ignore_errors=True); shutil.copytree(SRC/'og', DST/'og')
shutil.copytree(SRC/'images', DST/'images', dirs_exist_ok=True)
# خريطة الموقع من main (النطاق نفسه) مع إضافة صفحات en إن وُجدت في خريطة الاستضافة الحالية
sm = (SRC/'sitemap.xml').read_text(encoding='utf-8')
old = (DST/'sitemap.xml').read_text(encoding='utf-8') if (DST/'sitemap.xml').exists() else ''
extra = [l for l in old.splitlines() if '<loc>' in l and '/en/' in l and l not in sm]
sm = sm.replace('</urlset>', '\n'.join(extra) + ('\n' if extra else '') + '</urlset>')
(DST/'sitemap.xml').write_text(sm, encoding='utf-8')
print('pages', len(pages))

# ───── بعد النسخ: الخلفية الكريمية (معتمدة) ثم رفع VERSION في sw.js حتى يتحدّث كاش الجوال ─────
# cream.py يعمل على الصفحات المنسوخة (n/ وfeel/ وindex وathar) ويمكن تكراره بلا أثر.
import subprocess, hashlib
subprocess.run([sys.executable, str(pathlib.Path(__file__).parent / 'cream.py'), str(DST)], check=True)
_sw = DST / 'sw.js'
if _sw.exists():
    _h = hashlib.sha1()
    for _f in sorted(DST.glob('n/*/index.html')) + sorted(DST.glob('feel/**/index.html')) + sorted(DST.glob('books/**/index.html')) + [DST / 'index.html', DST / 'data.js']:
        if _f.exists():
            _h.update(_f.read_bytes())
    _t = _sw.read_text(encoding='utf-8')
    _m = re.search(r"(const VERSION\s*=\s*')([^']+)(')", _t)
    if _m:
        _sw.write_text(_t.replace(_m.group(0), _m.group(1) + _h.hexdigest()[:12] + _m.group(3), 1), encoding='utf-8')
        print('sw VERSION', _m.group(2), '->', _h.hexdigest()[:12])

