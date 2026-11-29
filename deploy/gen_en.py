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

# ───── الأرقام: تُحسب من بيانات الموقع نفسها، فلا تُكتب يدوياً في أي نص ─────
WORDS = ['zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten', 'eleven', 'twelve', 'thirteen',
         'fourteen', 'fifteen', 'sixteen', 'seventeen', 'eighteen', 'nineteen', 'twenty']


def facts():
    raw = (OUT / 'data.js').read_text(encoding='utf-8')
    dec = json.JSONDecoder()
    grab = lambda v: dec.raw_decode(raw[raw.index('window.' + v + '=') + len(v) + 8:])[0]
    asma, feel = grab('ASMA'), grab('FEEL')

    def uniform(vals, what):
        if len(set(vals)) != 1:
            die(f'numbers differ between Names/groups for «{what}»: {sorted(set(vals))}')
        return vals[0]
    gs = [g for n in asma for g in n['groups'].values()]
    f = {'names': len(asma),
         # القرار 11: ولد وبنت بطاقة إنجليزية واحدة «child»، فتُحسب فئة واحدة
         'groups': len({'child' if k in ('boy', 'girl') else k for k in asma[0]['groups']}),
         'questions': uniform([len(g['questions']) for g in gs], 'questions'),
         'manifestations': uniform([len(g['tajalliyat']) for g in gs], 'manifestations'),
         'tasks': uniform([sum(len(v) for v in g['tasks'].values()) for g in gs], 'tasks'),
         'steps': uniform([len(x['now']) for x in feel], 'steps'),
         'books': len([p for p in (OUT / 'books').iterdir() if p.is_dir() and (p / 'index.html').exists()])}
    out = {}
    for k, v in f.items():
        w = WORDS[v] if k != 'names' and v < len(WORDS) else str(v)
        out[k] = w
        out[k.capitalize()] = w.capitalize()
    return out


FACTS = facts()


def fill(t):
    return re.sub(r'\{(\w+)\}', lambda m: FACTS[m.group(1)] if m.group(1) in FACTS else die('unknown placeholder ' + m.group(0)), t)


for u in U.values():
    u['en'] = fill(u['en'])

# ───── ترجمة قديمة؟ نتأكد أن العربي المحفوظ في كل وحدة ما زال موجوداً في الصفحة العربية ─────
idx = OUT / 'index.html'
ar_text = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', re.sub(r'<(script|style).*?</\1>', ' ', idx.read_text(encoding='utf-8'), flags=re.S)))
ar_text = re.sub(r'\s+([:،.؟])', r'\1', ar_text)
stale = [k for k, u in U.items() if u['ar'] and re.sub(r'\s+', ' ', u['ar']) not in ar_text]
if stale:
    die('الترجمة قديمة: العربي تغيّر في الوحدات ' + ', '.join(stale))

BAR = ('bar_text', 'bar_button')
drafts = sorted(k for k, u in U.items() if u['status'] != 'approved' and k not in BAR) + ([] if about_ok else ['about_tajalliyat'])
if drafts and not PREVIEW:
    print(f'gen_en: الصفحة الإنجليزية غير منشورة: {len(drafts)} وحدة لم تُعتمد بعد ({", ".join(drafts[:4])}…)')
    sys.exit(0)

# ───── الصفحة ─────
import shutil
e = lambda k: esc(U[k]['en'])
URL = BASE + '/en/'
title = U['meta_title']['en']
alt = 'Tajalliyat: reflecting on Allah’s Beautiful Names'
IMG = BASE + '/og/default.jpg'
ICONS = ['<path d="M12 3l2.6 5.6 6 .7-4.4 4.1 1.2 6L12 16.5 6.6 19.4l1.2-6L3.4 9.3l6-.7z"/>',
         '<circle cx="9" cy="8" r="3"/><circle cx="17" cy="9" r="2.4"/><path d="M3 20c0-3.5 2.7-6 6-6s6 2.5 6 6M15 14.5c3 0 6 1.8 6 5.5"/>',
         '<path d="M12 20s-7-4.4-7-10a4 4 0 017-2.6A4 4 0 0119 10c0 5.6-7 10-7 10z"/>',
         '<circle cx="12" cy="12" r="9"/><path d="M8 12.5l2.7 2.7L16 9.5"/>',
         '<path d="M4 20c3-1 4-5 8-5s5-5 8-8M4 20l-.5-3M4 20l3 .5"/>',
         '<path d="M5 4h11l3 3v13H5z"/><path d="M8 11h8M8 15h6"/>',
         '<path d="M4 5.5C7 4 10 4.5 12 6c2-1.5 5-2 8-.5V19c-3-1.5-6-1-8 .5-2-1.5-5-2-8-.5z"/><path d="M12 6v13.5"/>',
         '<rect x="3" y="5" width="18" height="14" rx="2.5"/><path d="M10 9.5v5l4.5-2.5z"/>']
cards = ''.join(
    f'<article class="card"><div class="ico"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICONS[i-1]}</svg></div>'
    f'<h3>{e(f"here_{i}_title")}</h3><p>{e(f"here_{i}_text")}</p></article>' for i in range(1, 9))
steps = ''.join(f'<li><b>{e(f"coming_{i}_title")}</b><span>{e(f"coming_{i}_text")}</span></li>' for i in range(1, 6))
banner = ('<div class="draft" role="note"><b>DRAFT FOR REVIEW — NOT PUBLISHED.</b> Every English line on this page is a draft until it is approved '
          f'({len(drafts)} units pending). Not indexed by search engines.</div>') if PREVIEW else ''
robots = '<meta name="robots" content="noindex,nofollow">' if PREVIEW else ''
ld = json.dumps({'@context': 'https://schema.org', '@graph': [
    {'@type': 'WebPage', 'name': title, 'description': ABOUT_EN, 'url': URL, 'inLanguage': 'en', 'image': IMG,
     'isPartOf': {'@type': 'WebSite', 'name': 'Tajalliyat', 'alternateName': 'تجليات الأسماء', 'url': BASE + '/'},
     'translationOfWork': BASE + '/'}]}, ensure_ascii=False).replace('</', '<\\/')
form_texts = json.dumps({k: U['form_' + k]['en'] for k in ('invalid', 'sending', 'ok', 'limit', 'error')}, ensure_ascii=False).replace('</', '<\\/')
repl = {'TITLE': esc(title), 'DESCRIPTION': esc(ABOUT_EN), 'ROBOTS': robots, 'URL': URL, 'BASE': BASE, 'IMG': IMG, 'ALT': esc(alt),
        'FONTS': '/assets/fonts/', 'KUFI': '/assets/fonts/reem-kufi-arabic-700-normal.woff2', 'LD': ld, 'BANNER': banner,
        'HERO_TAGLINE': e('hero_tagline'), 'CTA_NOTIFY': e('cta_notify'), 'CTA_ARABIC': e('cta_arabic'),
        'MEANING_TITLE': e('meaning_title'), 'ABOUT': esc(ABOUT_EN), 'INTRO': e('intro'),
        'HERE_TITLE': e('here_title'), 'HERE_LEAD': e('here_lead'), 'HERE_CARDS': cards,
        'COMING_TITLE': e('coming_title'), 'COMING_LEAD': e('coming_lead'), 'COMING_STEPS': steps,
        'NOTIFY_TITLE': e('notify_title'), 'NOTIFY_TEXT': e('notify_text'), 'FORM_LABEL': e('form_label'), 'FORM_BUTTON': e('form_button'),
        'PRIVACY': e('privacy'), 'FREE_NOTE': e('free_note'), 'DISCLAIMER': e('disclaimer'), 'FORM_TEXTS': form_texts}
page = (HERE / 'en' / 'landing.html').read_text(encoding='utf-8')
page = re.sub(r'\{\{([A-Z_]+)\}\}', lambda m: repl[m.group(1)], page)
left = re.findall(r'\{\{[A-Z_]+\}\}', page)
if left: die('unfilled placeholders ' + ','.join(left))
(OUT / 'en').mkdir(exist_ok=True)
(OUT / 'en' / 'index.html').write_text(page, encoding='utf-8')
(OUT / 'assets' / 'fonts').mkdir(parents=True, exist_ok=True)
for f in (HERE / 'fonts' / 'en').iterdir():
    shutil.copy(f, OUT / 'assets' / 'fonts' / f.name)

ENBAR = '''<style>.enbar{display:flex;flex-wrap:wrap;align-items:center;justify-content:center;gap:6px 14px;padding:8px 14px;background:#F5EAD3;color:#3b2a06;border-bottom:1px solid #E3B45C;font:500 15px/1.5 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;text-align:center}.enbar a{min-height:44px;display:inline-flex;align-items:center;padding:0 16px;border-radius:999px;background:#0E1324;color:#F8F4EA;text-decoration:none;font-weight:600}.enbar button{min-height:44px;min-width:44px;border:0;background:transparent;color:inherit;font-size:22px;cursor:pointer;border-radius:999px}@media(prefers-color-scheme:dark){.enbar{background:#2C2616;color:#F1D79B;border-color:#7a5c1e}.enbar a{background:#E3B45C;color:#0E1324}}</style>
<script>(function(){var T=__TEXTS__;try{var l=(navigator.languages&&navigator.languages[0])||navigator.language||"";if(!/^en/i.test(l)||(location.pathname!=="/"&&location.pathname!=="/index.html"))return;if(localStorage.getItem("enbar"))return}catch(e){return}
var d=document.createElement("div");d.className="enbar";d.lang="en";d.dir="ltr";d.setAttribute("role","note");var s=document.createElement("span");s.textContent=T.t;var a=document.createElement("a");a.href="/en/";a.hreflang="en";a.textContent=T.b;var x=document.createElement("button");x.type="button";x.setAttribute("aria-label","Close");x.textContent="\u00d7";x.onclick=function(){try{localStorage.setItem("enbar","1")}catch(e){}d.remove()};a.onclick=function(){try{localStorage.setItem("enbar","1")}catch(e){}};d.append(s,a,x);document.body.insertBefore(d,document.body.firstChild)})();</script>'''

# ───── الصفحة العربية الرئيسية: hreflang + رابط «English» ─────
s = idx.read_text(encoding='utf-8')
if 'hreflang="en"' not in s:
    if s.count('<style>') < 1 or s.count('</footer>') != 1:
        die('index.html anchors not found')
    alt_tags = (f'<link rel="alternate" hreflang="ar" href="{BASE}/"><link rel="alternate" hreflang="en" href="{URL}">'
                f'<link rel="alternate" hreflang="x-default" href="{BASE}/">\n')
    s = s.replace('<style>', alt_tags + '<style>', 1)
    s = s.replace('</footer>', '<br><a href="/en/" hreflang="en" lang="en" class="lang-switch">English</a></footer>', 1)
    # شريط لطيف لمن لغة متصفحه إنجليزية (مرة واحدة، يُغلق): يظهر إن اعتُمد نصه أو في المعاينة فقط
    if PREVIEW or all(U[k]['status'] == 'approved' for k in BAR):
        bar = json.dumps({'t': U['bar_text']['en'], 'b': U['bar_button']['en']}, ensure_ascii=False).replace('</', '<\\/')
        s = s.replace('</footer>', '</footer>' + ENBAR.replace('__TEXTS__', bar), 1)
    # رابط ظاهر في الشريط العلوي (يأخذ شكل زر الوضع الليلي)
    if s.count('<button class="theme" id="themeBtn"') != 1:
        die('themeBtn anchor not found')
    s = s.replace('<button class="theme" id="themeBtn"', '<a class="theme lang-top" href="/en/" hreflang="en" lang="en" dir="ltr">English</a><button class="theme" id="themeBtn"', 1)
    s = s.replace('<style>', '<style>.lang-top{text-decoration:none;display:inline-flex;align-items:center;justify-content:center;min-height:44px;min-width:44px;box-sizing:border-box;flex:none}</style>\n<style>', 1)
    idx.write_text(s, encoding='utf-8')

# ───── sitemap (النشر الفعلي فقط) ─────
if not PREVIEW and (OUT / 'sitemap.xml').exists():
    sm = (OUT / 'sitemap.xml').read_text(encoding='utf-8')
    if f'<loc>{URL}</loc>' not in sm:
        sm = sm.replace('</urlset>', f'<url><loc>{URL}</loc></url>\n</urlset>')
        (OUT / 'sitemap.xml').write_text(sm, encoding='utf-8')
print(f'gen_en: /en/ generated ({"PREVIEW, noindex, " + str(len(drafts)) + " draft units" if PREVIEW else "published, all units approved"})')
