#!/usr/bin/env python3
"""يضيف إعلان الانتقال إلى tajalliyat.com في أعلى كل صفحات الموقع القديم (GitHub Pages، فرع main).
الاستعمال من جذر المستودع:  python3 source/tools/add_move_notice.py
آمن للتكرار: يستبدل الكتلة القديمة (بين علامتي MOVE-NOTICE). لا يمسّ print/ ولا source/ ولا 404.html ولا ما فيه تحويل أصلاً.
AUTO_REDIRECT_SECONDS=0 يلغي التحويل التلقائي ويُبقي الإعلان فقط.
بعد إعادة توليد الصفحات (gen_static.py وgen_books.py) شغّل هذا السكربت من جديد."""
import pathlib, re, subprocess
ROOT = pathlib.Path(__file__).resolve().parents[2]
NEW = 'https://tajalliyat.com/'
AUTO_REDIRECT_SECONDS = 8
A, B = '<!--MOVE-NOTICE-->', '<!--/MOVE-NOTICE-->'
BLOCK = A + '''
<style>
#movebar{position:sticky;top:0;z-index:2147483000;background:#0E1324;color:#F8F4EA;border-bottom:4px solid #E3B45C;padding:18px 16px;text-align:center;font:600 18px/1.9 "IBM Plex Sans Arabic",system-ui,sans-serif;direction:rtl;box-shadow:0 6px 22px rgba(0,0,0,.35)}
#movebar b{display:block;font-size:clamp(20px,5vw,28px);color:#E3B45C;margin-bottom:4px}
#movebar p{margin:0 auto;max-width:36em;font-weight:400}
#movebar .mv{display:flex;flex-wrap:wrap;gap:10px;justify-content:center;margin-top:12px}
#movebar a,#movebar button{min-height:46px;padding:0 24px;border-radius:999px;font:600 17px/1 inherit;font-family:inherit;cursor:pointer;text-decoration:none;display:inline-flex;align-items:center;border:1.5px solid #E3B45C}
#movebar a{background:#E3B45C;color:#0E1324}
#movebar button{background:transparent;color:#F8F4EA}
#movebar small{display:block;margin-top:8px;font-weight:400;color:#C9CCD8;font-size:14px}
@media print{#movebar{display:none}}
</style>
<div id="movebar" role="region" aria-label="انتقال الموقع"><b>انتقل الموقع إلى عنوانه الجديد: tajalliyat.com</b><p>هذا الموقع القديم لم يعد يُحدَّث. تجد الصفحة نفسها، وكل جديد، في الموقع الجديد.</p><div class="mv"><a id="movego" href="''' + NEW + '''">اذهب إلى الموقع الجديد</a><button type="button" id="movestay" hidden>ابقَ هنا</button></div><small id="movetxt"></small></div>
<script>(function(){
var NEW="''' + NEW + '''",SEC=''' + str(AUTO_REDIRECT_SECONDS) + ''',p=location.pathname.replace(/^\\/tajalliyat\\//,'').replace(/^\\//,'');
if(/(^|\\/)index\\.html$/.test(p))p=p.replace(/index\\.html$/,'');
var to=NEW+p+location.search+location.hash,a=document.getElementById('movego');a.href=to;
if(!SEC)return;
var stay=false;try{stay=sessionStorage.getItem('moveStay')==='1'}catch(e){}
if(stay)return;
var t=document.getElementById('movetxt'),b=document.getElementById('movestay'),n=SEC,h;
b.hidden=false;
function show(){t.textContent='سننقلك تلقائيًا بعد '+n+' ثوانٍ. إن كان لك تقدّم محفوظ هنا (رحلتي أو الكتب) فلن ينتقل معك.'}
show();
h=setInterval(function(){n--;if(n<=0){clearInterval(h);location.replace(to)}else show()},1000);
b.onclick=function(){clearInterval(h);b.hidden=true;t.textContent='';try{sessionStorage.setItem('moveStay','1')}catch(e){}};
})();</script>
''' + B
pat = re.compile(re.escape(A) + r'.*?' + re.escape(B), re.S)
files = subprocess.check_output(['git', 'ls-files', '*.html'], cwd=ROOT, text=True).split()
done = skipped = 0
for f in files:
    if f.startswith(('print/', 'source/')) or f == '404.html': continue
    p = ROOT / f; s = p.read_text(encoding='utf-8')
    if 'http-equiv="refresh"' in s.lower() or "http-equiv=refresh" in s.lower(): skipped += 1; continue
    if A in s: s = pat.sub(lambda m: BLOCK, s)
    else:
        m = re.search(r'<body[^>]*>', s, re.I)
        if m: s = s[:m.end()] + '\n' + BLOCK + s[m.end():]
        elif '<div class="wrap top">' in s: s = s.replace('<div class="wrap top">', BLOCK + '\n<div class="wrap top">', 1)
        else: print('لا موضع:', f); skipped += 1; continue
    p.write_text(s, encoding='utf-8'); done += 1
print('أُضيف/حُدّث:', done, '| تُجوهل:', skipped)
