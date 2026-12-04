#!/usr/bin/env python3
"""ترويسة الموقع (الشعار + الأقسام + English + الوضع الليلي) لصفحات n/ وfeel/ الثابتة التي ليس فيها غير فتات الخبز.
على الجوال تصير الأقسام شريطاً سفلياً مثل التطبيق. يشترك الوضع الليلي مع التطبيق عبر localStorage('theme').
الاستعمال: sitehead.py <مجلد الإخراج>   (يُشغَّل بعد بناء الصفحات وبعد cream.py)"""
import sys, re, pathlib

OUT = pathlib.Path(sys.argv[1])

MARK = ('<svg viewBox="0 0 64 64" fill="none" stroke="currentColor" stroke-width="2.6" aria-hidden="true"><rect x="14" y="14" width="36" height="36"/>'
        '<rect x="14" y="14" width="36" height="36" transform="rotate(45 32 32)"/><circle cx="32" cy="32" r="5.2" fill="currentColor" stroke="none"/></svg>')
CSS = ('.sh{position:sticky;top:0;z-index:20;background:var(--bg);border-bottom:1px solid var(--line)}'
       '.sh-in{max-width:860px;margin:0 auto;padding:6px 16px;display:flex;align-items:center;gap:10px;direction:rtl}'
       '.sh-brand{display:flex;align-items:center;gap:8px;text-decoration:none;color:var(--ink);font:700 22px/1.2 Kufi,serif;flex:1;min-width:0;min-height:44px}'
       '.sh-brand svg{width:26px;height:26px;flex:none;color:var(--gold)}.sh-brand span{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}'
       '.sh-nav{display:flex;gap:2px}.sh-nav a{padding:0 12px;border-radius:10px;text-decoration:none;color:var(--ink);font:500 15px Plex,sans-serif;min-height:44px;display:inline-flex;align-items:center;white-space:nowrap}'
       '.sh-nav a:hover{background:rgba(127,127,127,.12)}.sh-nav a[aria-current="page"]{background:rgba(45,74,138,.14);font-weight:600}'
       '.sh-pill,.sh-theme{min-height:44px;padding:0 14px;border:1px solid var(--line);border-radius:999px;background:var(--card);color:var(--ink);font:500 15px Plex,sans-serif;text-decoration:none;display:inline-flex;align-items:center;cursor:pointer;white-space:nowrap}'
       '.sh a:focus-visible,.sh button:focus-visible{outline:3px solid var(--gold);outline-offset:2px}'
       '@media(max-width:640px){.sh-nav{position:fixed;inset:auto 0 0 0;z-index:21;display:grid;grid-template-columns:repeat(5,1fr);gap:0;background:var(--bg);border-top:1px solid var(--line);padding:4px 6px calc(4px + env(safe-area-inset-bottom,0px))}'
       '.sh-nav a{justify-content:center;padding:0 2px;font-size:13px;min-height:48px;text-align:center}body{padding-bottom:calc(66px + env(safe-area-inset-bottom,0px))}}'
       '@media(max-width:320px){.sh-brand{font-size:18px}.sh-pill,.sh-theme{padding:0 9px;font-size:13px}.sh-in{gap:6px;padding:6px 10px}}')
EARLY = '<script>try{var t=JSON.parse(localStorage.getItem("theme"));if(t==="dark"||t==="light")document.documentElement.dataset.theme=t}catch(e){}</script>'
JS = ('<script>(function(){var r=document.documentElement,b=document.getElementById("sh-theme");if(!b)return;'
      'function cur(){return r.dataset.theme||(matchMedia("(prefers-color-scheme: dark)").matches?"dark":"light")}'
      'function lab(){b.textContent=cur()==="dark"?"\\u2600 \\u0646\\u0647\\u0627\\u0631\\u064a":"\\u263e \\u0644\\u064a\\u0644\\u064a"}'
      'b.onclick=function(){var t=cur()==="dark"?"light":"dark";r.dataset.theme=t;try{localStorage.setItem("theme",JSON.stringify(t))}catch(e){}lab()};lab()})();</script>')


def header(root, active):
    def a(href, label, key):
        cur = ' aria-current="page"' if key == active else ''
        return f'<a href="{root}{href}"{cur}>{label}</a>'
    return ('<header class="sh" id="sitehead"><div class="sh-in">'
            f'<a class="sh-brand" href="{root}">{MARK}<span>تجليات الأسماء</span></a>'
            '<nav class="sh-nav" aria-label="الأقسام">'
            + a('', 'اليوم', 'today') + a('#names', 'الأسماء', 'names') + a('feel/', 'قلبي الآن', 'feel') + a('#journey', 'رحلتي', 'journey') + a('#videos', 'فيديوهات', 'videos')
            + '</nav>'
            f'<a class="sh-pill" href="{root}en/" hreflang="en" lang="en" dir="ltr">English</a>'
            '<button class="sh-theme" id="sh-theme" type="button" aria-label="تبديل الوضع الليلي والنهاري"></button>'
            '</div></header>' + JS)


pages = [(p, 'names') for p in sorted((OUT / 'n').glob('*/index.html'))] + \
        [(p, 'feel') for p in sorted((OUT / 'feel').rglob('index.html'))]
n = 0
for p, active in pages:
    s = p.read_text(encoding='utf-8')
    if 'id="sitehead"' in s:
        continue
    depth = len(p.relative_to(OUT).parts) - 1            # n/x/index.html → 2
    root = '../' * depth
    m = re.search(r'<body[^>]*>', s)
    st = re.search(r'<style>(.*?)</style>', s, re.S)
    if not m or not st or s.count('</style>') != 1:
        sys.exit('sitehead: anchors not found in ' + str(p))
    # متغيرات الألوان من الصفحة نفسها ← تحكّم يدوي بالنهاري/الليلي يغلب تفضيل النظام
    css = st.group(1)
    light = re.search(r':root\{(--bg[^}]*)\}', css).group(1)
    dark = re.search(r'@media\(prefers-color-scheme:dark\)\{:root\{(--bg[^}]*)\}\}', css).group(1)
    boxd = re.search(r'@media\(prefers-color-scheme:dark\)\{body\.tj \.box\{([^}]*)\}\}', css)
    extra = (f':root[data-theme="light"]{{{light}}}:root[data-theme="dark"]{{{dark}}}'
             + (f':root[data-theme="dark"] body.tj .box{{{boxd.group(1)}}}' if boxd else '') + CSS)
    s = s.replace('</style>', extra + '</style>', 1)
    cs = re.search(r'<meta charset="[^"]*">', s)
    if not cs:
        sys.exit('sitehead: charset meta not found in ' + str(p))
    s = s[:cs.end()] + EARLY + s[cs.end():]
    m = re.search(r'<body[^>]*>', s)
    s = s[:m.end()] + header(root, active) + s[m.end():]
    p.write_text(s, encoding='utf-8'); n += 1
print(f'sitehead: header added to {n} pages (n/ + feel/)')
