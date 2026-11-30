#!/usr/bin/env python3
"""يطبّق تعديلات Hostinger على index.html المبني (main لا يُلمس).
كل استبدال يتحقق أنه وجد النص بالضبط ويفشل البناء إن لم يجده."""
import sys, re, pathlib

out = pathlib.Path(sys.argv[1]); snippet = pathlib.Path(sys.argv[2]).read_text(encoding='utf-8')
p = out / 'index.html'; s = p.read_text(encoding='utf-8')

def sub(old, new):
    global s
    if s.count(old) != 1:
        sys.exit(f'patch_index: expected exactly 1 match, got {s.count(old)} for: {old[:70]!r}')
    s = s.replace(old, new)

# 1) زر مشاركة واحد بقائمة صغيرة: نعيد استعمال shareRow نفسه (نسخ/واتساب/بطاقة) دون تغيير منطقها
OLD_SHARE_ITEM = "function shareItem(t,n,kind){return h('div',{class:'shi'},h('span',{},t),shareRow(t+(kind==='q'?'':'.'),'',kind,nmeta(n,kind==='q'?'سؤال للتأمل':'تجلٍّ للتأمل'),true));}"
NEW_SHARE_ITEM = r"""const SHICON='<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="18" cy="5" r="3"/><circle cx="6" cy="12" r="3"/><circle cx="18" cy="19" r="3"/><path d="M8.6 10.5l6.8-4M8.6 13.5l6.8 4"/></svg>';
let openShare=null;
function closeShare(){if(openShare){openShare.wrap.classList.remove('open');openShare.btn.setAttribute('aria-expanded','false');openShare.menu.style.transform='';openShare.menu.classList.remove('up');openShare=null;}}
document.addEventListener('click',e=>{if(openShare&&!openShare.wrap.contains(e.target))closeShare();});
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&openShare){const b=openShare.btn;closeShare();b.focus();}});
function fitMenu(m,btn){
  m.style.transform='';m.classList.remove('up');
  const hd=document.querySelector('.top'),nav=document.querySelector('nav');
  const topLim=(hd?hd.getBoundingClientRect().bottom:0)+6;
  const botLim=Math.min(innerHeight,nav&&getComputedStyle(nav).position==='fixed'?nav.getBoundingClientRect().top:innerHeight)-6;
  let r=m.getBoundingClientRect();
  if(r.bottom>botLim){                                              /* لا مكان تحت الزر */
    window.scrollBy({top:btn.getBoundingClientRect().top-(topLim+8),behavior:'instant'});   /* نرفع الزر تحت الشريط العلوي مباشرة لتتّسع القائمة */
    r=m.getBoundingClientRect();
    if(r.bottom>botLim){m.classList.add('up');r=m.getBoundingClientRect();if(r.top<topLim){m.classList.remove('up');r=m.getBoundingClientRect();}}   /* لا يمكن التمرير أكثر: نفتح لفوق */
  }
  let dx=0;if(r.left<8)dx=8-r.left;else if(r.right>innerWidth-8)dx=innerWidth-8-r.right;
  if(dx)m.style.transform='translateX('+dx+'px)';}
/* كل صفوف المشاركة صارت زراً واحداً بقائمة (نسخ / واتساب / بطاقة) بنفس الوظائف الأصلية (shareRowFull) */
function shareRow(text,ref,kind,meta,mini){
  const menu=shareRowFull(text,ref,kind,meta,true);
  menu.classList.add('shmenu');menu.setAttribute('aria-label','خيارات المشاركة');
  const btn=h('button',{type:'button',class:'shbtn','aria-label':'مشاركة','aria-haspopup':'true','aria-expanded':'false'});btn.innerHTML=SHICON;
  const wrap=h('div',{class:'shwrap'},btn,menu);
  btn.addEventListener('click',e=>{e.stopPropagation();const was=openShare&&openShare.wrap===wrap;closeShare();if(!was){wrap.classList.add('open');btn.setAttribute('aria-expanded','true');openShare={wrap,btn,menu};fitMenu(menu,btn);}});
  menu.addEventListener('click',e=>{if(e.target.closest('button,a'))setTimeout(closeShare,e.target.closest('a')?0:900);});
  return wrap;}
function shareItem(t,n,kind){return h('div',{class:'shi'},h('span',{},t),shareRow(t+(kind==='q'?'':'.'),'',kind,nmeta(n,kind==='q'?'سؤال للتأمل':'تجلٍّ للتأمل'),true));}"""
sub("function shareRow(text,ref,kind,meta,mini){", "function shareRowFull(text,ref,kind,meta,mini){")
# قائمة المشاركة: أيقونة بجانب كل خيار (نسخ / واتساب / بطاقة) من أيقونات الهوية، والنص يبقى كما هو
_m = re.search(r"function shareRowFull\(text,ref,kind,meta,mini\)\{.*?'بطاقة للمشاركة'\)\);\}", s, re.S)
if not _m:
    sys.exit('patch_index: shareRowFull body not found')
SHARE_FULL = r"""const ICO=p=>'<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'+p+'</svg>';
const ICO_COPY=ICO('<rect x="8.5" y="8.5" width="12" height="12" rx="2.5"/><path d="M15.5 8.5V6A2.5 2.5 0 0013 3.5H6A2.5 2.5 0 003.5 6v7A2.5 2.5 0 006 15.5h2.5"/>');
const ICO_WA=ICO('<path d="M3.5 20.5l1.4-4.6A8.6 8.6 0 1112 20.6a8.5 8.5 0 01-4-.99z"/><path d="M9.2 8.6c-.2 1.6 1 3.6 2.6 4.8s3 1.5 4 .9l.5-1.2-1.8-.9-.8.7a3.6 3.6 0 01-1.9-1.8l.6-.8-.8-1.7z"/>');
const ICO_CARD=ICO('<rect x="3.5" y="4.5" width="17" height="15" rx="2.5"/><circle cx="9" cy="10" r="1.6"/><path d="M4 17l5-4.5 3.5 3 3-2.5L20 16"/>');
function shareRowFull(text,ref,kind,meta,mini){
  const cp=h('button',{type:'button',onclick:async()=>{const ok=await copyText(fullText(text,ref,meta));const l=cp.querySelector('.lbl');l.textContent=ok?'تم النسخ ✓':'تعذّر النسخ';setTimeout(()=>l.textContent='نسخ',1800);}});
  cp.innerHTML=ICO_COPY+'<span class="lbl">نسخ</span>';
  const wa=h('a',{href:'https://wa.me/?text='+encodeURIComponent(fullText(text,ref,meta)),target:'_blank',rel:'noopener'});wa.innerHTML=ICO_WA+'<span class="lbl">واتساب</span>';
  const cd=h('button',{type:'button',onclick:()=>shareCard(text,ref,kind,meta)});cd.innerHTML=ICO_CARD+'<span class="lbl">بطاقة للمشاركة</span>';
  return h('div',{class:'share'+(mini?' mini':'')},cp,wa,cd);}"""
s = s[:_m.start()] + SHARE_FULL + s[_m.end():]
sub(OLD_SHARE_ITEM, NEW_SHARE_ITEM)
# مشاركة الفيديوهات القصيرة: نسخ الرابط / واتساب / تنزيل الفيديو (الرابط لصفحة الاسم ليظهر لها معاينة مناسبة)
VIDEO_SHARE = r"""const ICO_DL=ICO('<path d="M12 3.5v11m0 0l-4-4m4 4l4-4"/><path d="M5 19.5h14"/>');
function videoShare(id,t){
  const n=byId[id],text='فيديو قصير: '+t+(n?' — من تدبّر اسم الله '+n.plain:'')+'\n\nتجليات الأسماء\n'+SITE_URL+'n/'+id+'/';
  const cp=h('button',{type:'button',onclick:async()=>{const ok=await copyText(text);const l=cp.querySelector('.lbl');l.textContent=ok?'تم النسخ ✓':'تعذّر النسخ';setTimeout(()=>l.textContent='نسخ الرابط',1800);}});
  cp.innerHTML=ICO_COPY+'<span class="lbl">نسخ الرابط</span>';
  const wa=h('a',{href:'https://wa.me/?text='+encodeURIComponent(text),target:'_blank',rel:'noopener'});wa.innerHTML=ICO_WA+'<span class="lbl">واتساب</span>';
  const dl=h('a',{href:'videos/'+id+'.mp4',download:'tajalliyat-'+id+'.mp4'});dl.innerHTML=ICO_DL+'<span class="lbl">تنزيل الفيديو</span>';
  const menu=h('div',{class:'share mini shmenu','aria-label':'خيارات مشاركة الفيديو'},cp,wa,dl);
  const btn=h('button',{type:'button',class:'shbtn','aria-label':'مشاركة الفيديو','aria-haspopup':'true','aria-expanded':'false'});btn.innerHTML=SHICON;
  const wrap=h('div',{class:'shwrap vshare'},btn,menu);
  btn.addEventListener('click',e=>{e.stopPropagation();const was=openShare&&openShare.wrap===wrap;closeShare();if(!was){wrap.classList.add('open');btn.setAttribute('aria-expanded','true');openShare={wrap,btn,menu};fitMenu(menu,btn);}});
  menu.addEventListener('click',e=>{if(e.target.closest('button,a'))setTimeout(closeShare,e.target.closest('a')?0:900);});
  return wrap;}
function shareItem(t,n,kind){"""
sub("function shareItem(t,n,kind){", VIDEO_SHARE)
sub("h('p',{class:'muted'},'شاهد المقطع، ثم شاركه مع من تحب.'))):null,", "h('p',{class:'muted'},'شاهد المقطع، ثم شاركه مع من تحب.'),videoShare(id,VIDEOS[id]))):null,")
sub("h('figcaption',{},h('b',{},byId[id].plain),' · ',t)", "h('figcaption',{},h('b',{},byId[id].plain),' · ',t,videoShare(id,t))")
# بطاقة المشاركة المرسومة: رابط الموقع تحت الشعار
sub("c.fillText('✦  اقرأ · تأمّل · جرّب  ✦',W/2,H-120);", "c.fillText('✦  اقرأ · تأمّل · جرّب  ✦',W/2,H-120);c.fillStyle='rgba(244,239,226,.55)';c.font='500 24px \"IBM Plex Sans Arabic\",system-ui,sans-serif';c.fillText('tajalliyat.com',W/2,H-78);")
sub("h('p',{class:'tajalli'},taj+'.'),shareRow(taj+'.','','taj',nmeta(n,'تجلّي اليوم')),",
    "h('div',{class:'rowshare'},h('p',{class:'tajalli'},taj+'.'),shareRow(taj+'.','','taj',nmeta(n,'تجلّي اليوم'))),")
sub("h('p',{},q),shareRow(q,'','q',nmeta(n,'سؤال اليوم'),true)",
    "h('div',{class:'rowshare'},h('p',{},q),shareRow(q,'','q',nmeta(n,'سؤال اليوم'),true))")
# 3) نموذج جوجل القديم (iframe + رابط) يُحذف: لدينا نموذج «تواصل معنا» الخاص بالموقع
m = re.search(r"const FORM_URL='[^']*';\s*function contactBlock\(\)\{.*?\}\s*(?=function reminderBlock\(\))", s, re.S)
if not m or s.count('docs.google.com/forms') != 1:
    sys.exit('patch_index: old Google Form contact block not found exactly once')
s = s[:m.start()] + 'function contactBlock(){return null;} ' + s[m.end():]

CSS = """
/* ── Hostinger: زر مشاركة واحد + قائمة، ومساحة للشريط السفلي ── */
.shi{display:flex;align-items:flex-start;gap:8px}
.shi>span{flex:1;min-width:0}
.shwrap{position:relative;flex:none}
.shbtn{display:inline-flex;align-items:center;justify-content:center;min-width:40px;min-height:40px;padding:0;border:1px solid var(--rule);background:var(--leaf);color:var(--ink-soft);border-radius:999px;cursor:pointer;box-sizing:border-box}
.shbtn:hover,.shbtn[aria-expanded="true"]{border-color:var(--gold);color:var(--ink)}
.shwrap .shmenu{display:none;position:absolute;inset-inline-end:0;top:calc(100% + 4px);z-index:4;flex-direction:column;flex-wrap:nowrap;gap:2px;margin:0;padding:6px;min-width:150px;background:var(--paper);border:1px solid var(--rule);border-radius:12px;box-shadow:0 6px 20px rgba(0,0,0,.18)}
.shwrap.open .shmenu{display:flex}
.shwrap .shmenu button,.shwrap .shmenu a{width:100%;justify-content:flex-start;border:0;background:none;border-radius:8px;min-height:40px;padding:6px 12px;font-size:var(--fs-ui);text-align:start;box-sizing:border-box}
.shwrap .shmenu button:hover,.shwrap .shmenu a:hover{background:var(--lapis-soft);transform:none}
.shwrap .shmenu button,.shwrap .shmenu a{display:flex;align-items:center;gap:10px}
.shwrap .shmenu svg{flex:none;width:20px;height:20px;color:var(--gold-text)}
.shwrap .shmenu{min-width:178px}
.vids figcaption{display:flex;flex-wrap:wrap;align-items:center;gap:4px 8px}.vids figcaption .shwrap{margin-inline-start:auto}.split .vshare{margin-top:6px}
.rowshare{display:flex;align-items:flex-start;gap:8px}
.rowshare>p{flex:1;min-width:0}
.rowshare>.shwrap{margin-top:4px}
.shwrap .shmenu.up{top:auto;bottom:calc(100% + 4px)}
.ayah .shwrap{display:block;margin:8px auto 0;width:max-content}
.ayah .shmenu{inset-inline:auto;left:50%;margin-left:-75px}
@media (max-width:640px){body{padding-bottom:calc(var(--navh,64px) + 24px + env(safe-area-inset-bottom,0px))}}
"""
sub("</style>\n\n<div class=\"wrap top\">", CSS + "</style>\n\n<div class=\"wrap top\">")

# 2) ارتفاع الشريط السفلي الفعلي → padding سفلي بقدره
NAVJS = """<script>(function(){function f(){var n=document.querySelector('nav');if(n&&getComputedStyle(n).position==='fixed')document.documentElement.style.setProperty('--navh',n.offsetHeight+'px');}f();addEventListener('resize',f);addEventListener('load',f);})();</script>
"""

# 3) قسم «تواصل معنا» قبل التذييل
# honeypot: left:-9999px يمدّ الصفحة أفقياً في الاتجاه RTL، فنخفيه بالقص بدل الإزاحة (الوظيفة نفسها)
HP_OLD = 'style="position:absolute;left:-9999px"'
HP_NEW = 'style="position:absolute;width:1px;height:1px;margin:-1px;overflow:hidden;clip:rect(0,0,0,0);white-space:nowrap"'
if snippet.count(HP_OLD) != 1: sys.exit('patch_index: honeypot style not found in snippet')
snippet = snippet.replace(HP_OLD, HP_NEW)
CONTACT = '<section id="contact" aria-labelledby="contactTitle">\n' + snippet.replace('<h3>تواصل معنا</h3>', '<h2 id="contactTitle" style="font-size:var(--fs-h3,1.25rem)">تواصل معنا</h2>') + '\n</section>\n\n  '
sub("<footer>محتوى تربوي", CONTACT + "<footer>محتوى تربوي")
sub("</script>\n\n</html>", "</script>\n" + NAVJS + "\n</html>")
p.write_text(s, encoding='utf-8')
print('patch_index: ok')
