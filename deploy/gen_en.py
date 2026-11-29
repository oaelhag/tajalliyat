#!/usr/bin/env python3
"""الصفحة الإنجليزية الأولى (/en/) من وحدات الترجمة في translation/en/site/home.json.

قاعدة النشر: لا تُنشر الصفحة إلا إذا كانت كل وحداتها status = approved (والتعريف المعتمد لـ Tajalliyat معتمد).
  - بناء عادي: إن وُجدت مسودات لا يُولَّد شيء ولا يتغيّر الموقع العربي.
  - --preview : يولّد الصفحة مع كل المسودات + شريط «مسودة» + noindex (للمراجعة فقط، لا للنشر).
عند التوليد يضيف للصفحة العربية الرئيسية رابط hreflang ورابط «English» في التذييل.

الاستعمال: gen_en.py <مجلد-الإخراج> [--preview]
"""
import sys, json, re, html, pathlib

HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
import texts

OUT = pathlib.Path(sys.argv[1])
PREVIEW = '--preview' in sys.argv[2:]
BASE = 'https://tajalliyat.com'
esc = lambda s: html.escape(s, quote=True)


def die(m):
    sys.exit('gen_en: ' + m)


home = json.loads((HERE.parent / 'translation' / 'en' / 'site' / 'home.json').read_text(encoding='utf-8'))
U = home['units']
st = texts._load('site_texts.json')['about_tajalliyat']
ABOUT_EN = st['en']
about_ok = st.get('status') == 'approved'
texts.lint_en(ABOUT_EN, 'about_tajalliyat.en')
for k, u in U.items():
    texts.lint_en(u['en'], 'home.' + k)

# ───── ترجمة قديمة؟ نتأكد أن العربي المحفوظ في كل وحدة ما زال موجوداً في الصفحة العربية ─────
idx = OUT / 'index.html'
ar_text = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', re.sub(r'<(script|style).*?</\1>', ' ', idx.read_text(encoding='utf-8'), flags=re.S)))
ar_text = re.sub(r'\s+([:،.؟])', r'\1', ar_text)
stale = [k for k, u in U.items() if u['ar'] and re.sub(r'\s+', ' ', u['ar']) not in ar_text]
if stale:
    die('الترجمة قديمة: العربي تغيّر في الوحدات ' + ', '.join(stale))

drafts = sorted(k for k, u in U.items() if u['status'] != 'approved') + ([] if about_ok else ['about_tajalliyat'])
if drafts and not PREVIEW:
    print(f'gen_en: الصفحة الإنجليزية غير منشورة: {len(drafts)} وحدة لم تُعتمد بعد ({", ".join(drafts[:4])}…)')
    sys.exit(0)

# ───── الصفحة ─────
e = lambda k: esc(U[k]['en'])
URL = BASE + '/en/'
title = U['meta_title']['en']
alt = 'Tajalliyat: reflecting on Allah’s Beautiful Names'
IMG = BASE + '/og/default.jpg'
finds = ''.join(f'<li>{e("finds_" + str(i))}</li>' for i in range(1, 8))
banner = ('<div class="draft" role="note"><b>DRAFT FOR REVIEW — NOT PUBLISHED.</b> Every English line on this page is a draft until it is approved '
          f'({len(drafts)} units pending). Not indexed by search engines.</div>') if PREVIEW else ''
robots = '<meta name="robots" content="noindex,nofollow">' if PREVIEW else ''
ld = json.dumps({'@context': 'https://schema.org', '@graph': [
    {'@type': 'WebPage', 'name': title, 'description': ABOUT_EN, 'url': URL, 'inLanguage': 'en', 'image': IMG,
     'isPartOf': {'@type': 'WebSite', 'name': 'Tajalliyat', 'alternateName': 'تجليات الأسماء', 'url': BASE + '/'},
     'translationOfWork': BASE + '/'}]}, ensure_ascii=False)
page = f'''<!doctype html>
<html lang="en" dir="ltr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{esc(title)}</title>
<meta name="description" content="{esc(ABOUT_EN)}">
{robots}
<link rel="canonical" href="{URL}">
<link rel="alternate" hreflang="en" href="{URL}"><link rel="alternate" hreflang="ar" href="{BASE}/"><link rel="alternate" hreflang="x-default" href="{BASE}/">
<meta property="og:type" content="website"><meta property="og:locale" content="en_US"><meta property="og:site_name" content="Tajalliyat">
<meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(ABOUT_EN)}"><meta property="og:url" content="{URL}">
<meta property="og:image" content="{IMG}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="{esc(alt)}">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{esc(title)}"><meta name="twitter:description" content="{esc(ABOUT_EN)}"><meta name="twitter:image" content="{IMG}"><meta name="twitter:image:alt" content="{esc(alt)}">
<meta name="theme-color" content="#0E1324">
<link rel="icon" href="/icon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="/apple-touch-icon.png">
<script type="application/ld+json">{ld}</script>
<style>
:root{{--bg:#F1F2F5;--ink:#1B2338;--soft:#4a526b;--gold:#8F600F;--card:#fff;--line:#d9dce4}}
@media(prefers-color-scheme:dark){{:root{{--bg:#0E1324;--ink:#E9E6DD;--soft:#A3A9BE;--gold:#E3B45C;--card:#161d33;--line:#2a3350}}}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--ink);font:400 18px/1.75 "IBM Plex Sans",system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}}
.draft{{background:#fff3cd;color:#5c4400;border-bottom:2px solid #e0b400;padding:8px 16px;font:600 14px/1.5 system-ui,sans-serif;text-align:center}}
@media(prefers-color-scheme:dark){{.draft{{background:#3b3000;color:#ffe9a3;border-color:#a88100}}}}
header.bar{{display:flex;align-items:center;justify-content:space-between;gap:12px;max-width:760px;margin:0 auto;padding:14px 18px}}
.brand{{display:flex;align-items:center;gap:10px;color:var(--gold);text-decoration:none;font:700 20px/1.2 Georgia,"Times New Roman",serif}}
.brand svg{{width:30px;height:30px}}
.lang{{min-height:44px;min-width:44px;display:inline-flex;align-items:center;justify-content:center;padding:0 16px;border:1.5px solid var(--gold);border-radius:999px;color:var(--gold);text-decoration:none;font:600 16px/1 system-ui,sans-serif}}
main{{max-width:760px;margin:0 auto;padding:6px 18px 48px}}
.hero{{text-align:center;padding:22px 0 8px}}
.hero .ar{{font:700 clamp(40px,11vw,68px)/1.4 "Reem Kufi","Noto Naskh Arabic",serif;color:var(--gold);margin:0;direction:rtl}}
h1{{font:700 clamp(30px,8vw,44px)/1.25 Georgia,"Times New Roman",serif;margin:2px 0 0}}
h2{{font:600 22px/1.4 Georgia,serif;color:var(--gold);margin:30px 0 8px}}
.card{{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:16px 18px;margin:18px 0}}
.card h2{{margin-top:0}} .card p{{margin:0}}
p{{margin:12px 0}}
ul{{padding-inline-start:22px;margin:8px 0}} li{{margin:8px 0}}
.cta{{display:flex;flex-wrap:wrap;gap:10px;margin:26px 0 8px}}
.btn{{min-height:44px;display:inline-flex;align-items:center;padding:0 22px;border-radius:999px;background:var(--gold);color:var(--bg);text-decoration:none;font:600 17px/1 system-ui,sans-serif}}
.note{{color:var(--soft);font-size:16px}}
footer{{max-width:760px;margin:0 auto;padding:0 18px 40px;color:var(--soft);font-size:15px;border-top:1px solid var(--line);padding-top:18px}}
a:focus-visible{{outline:2px solid var(--gold);outline-offset:3px;border-radius:6px}}
</style></head><body>
{banner}
<header class="bar"><a class="brand" href="/en/" aria-label="Tajalliyat"><svg viewBox="0 0 64 64" aria-hidden="true"><g fill="none" stroke="currentColor" stroke-width="2.4"><rect x="14" y="14" width="36" height="36"/><rect x="14" y="14" width="36" height="36" transform="rotate(45 32 32)"/></g></svg>Tajalliyat</a>
<a class="lang" href="/" hreflang="ar" lang="ar">العربية</a></header>
<main>
<section class="hero"><p class="ar" lang="ar" dir="rtl">تجليات الأسماء</p><h1>Tajalliyat</h1></section>
<section class="card" aria-labelledby="mean"><h2 id="mean">{e("meaning_title")}</h2><p>{esc(ABOUT_EN)}</p></section>
<p>{e("intro")}</p>
<h2>{e("finds_title")}</h2>
<ul>{finds}</ul>
<div class="cta"><a class="btn" href="/" hreflang="ar">{e("cta_arabic")}</a></div>
<p class="note">{e("soon")}</p>
</main>
<footer>{e("disclaimer")}</footer>
</body></html>
'''
(OUT / 'en').mkdir(exist_ok=True)
(OUT / 'en' / 'index.html').write_text(page, encoding='utf-8')

# ───── الصفحة العربية الرئيسية: hreflang + رابط «English» ─────
s = idx.read_text(encoding='utf-8')
if 'hreflang="en"' not in s:
    if s.count('<style>') < 1 or s.count('</footer>') != 1:
        die('index.html anchors not found')
    alt_tags = (f'<link rel="alternate" hreflang="ar" href="{BASE}/"><link rel="alternate" hreflang="en" href="{URL}">'
                f'<link rel="alternate" hreflang="x-default" href="{BASE}/">\n')
    s = s.replace('<style>', alt_tags + '<style>', 1)
    s = s.replace('</footer>', '<br><a href="/en/" hreflang="en" lang="en" class="lang-switch">English</a></footer>', 1)
    idx.write_text(s, encoding='utf-8')

# ───── sitemap (النشر الفعلي فقط) ─────
if not PREVIEW and (OUT / 'sitemap.xml').exists():
    sm = (OUT / 'sitemap.xml').read_text(encoding='utf-8')
    if f'<loc>{URL}</loc>' not in sm:
        sm = sm.replace('</urlset>', f'<url><loc>{URL}</loc></url>\n</urlset>')
        (OUT / 'sitemap.xml').write_text(sm, encoding='utf-8')
print(f'gen_en: /en/ generated ({"PREVIEW, noindex, " + str(len(drafts)) + " draft units" if PREVIEW else "published, all units approved"})')
