"""Generate static GitHub Pages files: full name pages (tabs for the six groups), feeling pages (/feel/), print pages, sitemap, robots.
usage: python3 gen_static.py <data.js> <outdir>
يقرأ من <outdir>: prod.js (المنتجات) وindex.html (VIDEOS وDAYS) وimages/ وvideos/. المتغير TAJ_BASE اختياري لتغيير عنوان الموقع.
أسماء صفحات المشاعر (topic) في source/data/feelings.json."""
import json,sys,html,pathlib,datetime
import os,re,ast,hashlib,shutil
BASE=os.environ.get('TAJ_BASE','https://tajalliyat.com/')
SITE='تجليات الأسماء'
src=pathlib.Path(sys.argv[1]).read_text(encoding='utf-8');OUT=pathlib.Path(sys.argv[2])
i=src.index('window.ASMA=')+12
A,_=json.JSONDecoder().raw_decode(src[i:])
F,_=json.JSONDecoder().raw_decode(src[src.index('window.FEEL=')+12:])
PROD={}
_pp=OUT/'prod.js'
if _pp.exists():
    _ps=_pp.read_text(encoding='utf-8');PROD,_=json.JSONDecoder().raw_decode(_ps[_ps.index('window.PROD=')+12:])
VIDEOS={};DAYS=[]
_ix=OUT/'index.html'
if _ix.exists():
    _t=_ix.read_text(encoding='utf-8')
    _m=re.search(r"const VIDEOS=\{(.*?)\};",_t,re.S)
    if _m:VIDEOS=dict(re.findall(r"(\w+):'([^']*)'",_m.group(1)))
    _m=re.search(r"const DAYS=\[(.*?)\];",_t,re.S)
    if _m:
        try:DAYS=ast.literal_eval('['+_m.group(1)+']')
        except Exception as ex:print('تحذير: تعذّر قراءة DAYS',ex)
GL={'boy':'طفل','girl':'طفلة','youngman':'شاب','youngwoman':'شابة','father':'أب','mother':'أم'}
KL=[('tajriba','تجربة'),('taammul','تأمل'),('fahm','فهم'),('tatbiq','تطبيق')]
e=html.escape
def cut(s,n):
    s=' '.join(s.split())
    return s if len(s)<=n else s[:n].rsplit(' ',1)[0]+'…'
def ftitle(topic):
    t=f"{topic} وأسماء الله الحسنى: آية ودعاء وخطوات | {SITE}"
    return t if len(t)<=62 else f"{topic} وأسماء الله الحسنى: آية ودعاء | {SITE}"
DM='@@DM@@'  # يُستبدل بتاريخ آخر تعديل حقيقي بعد البناء (انظر قسم الخريطة)
AUTHOR='إدارة التحرير'
def pub():
    o={'@type':'Organization','name':SITE,'url':BASE}
    if (OUT/'icon-512.png').exists():o['logo']={'@type':'ImageObject','url':BASE+'icon-512.png'}
    return o
def author():
    return {'@type':'Organization','name':AUTHOR,'url':BASE+('about/' if TRUST_OK.get('about') else '')}
FONTS='''@font-face{font-family:Kufi;src:url(%(r)sassets/fonts/reem-kufi-arabic-700-normal.woff2);font-weight:700}
@font-face{font-family:Kufi;src:url(%(r)sassets/fonts/reem-kufi-arabic-500-normal.woff2);font-weight:500}
@font-face{font-family:Naskh;src:url(%(r)sassets/fonts/noto-naskh-arabic-arabic-400-normal.woff2);font-weight:400}
@font-face{font-family:Naskh;src:url(%(r)sassets/fonts/noto-naskh-arabic-arabic-600-normal.woff2);font-weight:600}
@font-face{font-family:Naskh;src:url(%(r)sassets/fonts/noto-naskh-arabic-arabic-700-normal.woff2);font-weight:700}
@font-face{font-family:Plex;src:url(%(r)sassets/fonts/ibm-plex-sans-arabic-arabic-400-normal.woff2);font-weight:400}
@font-face{font-family:Plex;src:url(%(r)sassets/fonts/ibm-plex-sans-arabic-arabic-500-normal.woff2);font-weight:500}
@font-face{font-family:Plex;src:url(%(r)sassets/fonts/ibm-plex-sans-arabic-arabic-600-normal.woff2);font-weight:600}
@font-face{font-family:Quran;src:url(%(r)sassets/fonts/amiri-quran-arabic-400-normal.woff2)}'''
STAR='<svg class="star" viewBox="0 0 64 64" aria-hidden="true"><g fill="none" stroke="currentColor" stroke-width="2.2"><rect x="14" y="14" width="36" height="36"/><rect x="14" y="14" width="36" height="36" transform="rotate(45 32 32)"/></g></svg>'

PAGE_CSS='''<style>%(fonts)s
:root{--bg:#F1F2F5;--ink:#1B2338;--gold:#A8761E;--gt:#8F600F;--on:#fff;--card:#fff;--line:#d9dce4}
@media(prefers-color-scheme:dark){:root{--bg:#0E1324;--ink:#E9E6DD;--gold:#E3B45C;--gt:#E3B45C;--on:#0E1324;--card:#161d33;--line:#2a3350}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:400 18px/1.95 Plex,Naskh,serif}
main{max-width:760px;margin:0 auto;padding:28px 18px 60px}
.hero{text-align:center;padding:30px 0 10px;color:var(--gt)}.hero h1{color:var(--gold)}.star{width:44px;height:44px}
.kick{font:500 14px Plex;letter-spacing:.04em;color:var(--ink);opacity:.75;margin-top:6px}
h1{font:700 clamp(54px,14vw,96px)/1.2 Kufi;margin:6px 0 0;color:var(--gold)}
.tag{font:600 21px/1.7 Plex;margin:6px 0 0}
h2{font:600 22px/1.5 Plex;color:var(--gt);margin:30px 0 8px}
h3{font:600 19px/1.6 Plex;color:var(--gt);margin:22px 0 6px}
.box{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:16px 18px}
.ay{font:400 28px/2.1 Quran;text-align:center}.ay small{display:block;font:500 14px Plex;opacity:.75}.ay.sm{font-size:24px}.stack{display:grid;gap:10px}.had{margin:0 0 14px;border-inline-start:3px solid var(--gold);padding-inline-start:14px}.had small{display:block;font:400 14px Plex;opacity:.75}
ul{padding:0 20px;margin:0}li{margin:8px 0}li small{display:block;font:400 14px Plex;opacity:.75}.q{font-family:Quran;font-size:22px}
.cta{display:flex;gap:10px;flex-wrap:wrap;margin:22px 0 0;justify-content:center}
.btn{background:var(--gt);color:var(--on);text-decoration:none;padding:11px 20px;min-height:44px;display:inline-flex;align-items:center;border-radius:999px;font:600 16px Plex}
.btn.g{background:none;color:var(--gt);border:1.5px solid var(--gt)}
.row{display:flex;gap:8px;flex-wrap:wrap}.row a{border:1px solid var(--line);color:var(--ink);text-decoration:none;padding:4px 14px;min-height:44px;min-width:44px;justify-content:center;display:inline-flex;align-items:center;border-radius:999px;font:500 15px Plex;background:var(--card)}
.row a[aria-current]{background:var(--gt);color:var(--on);border-color:var(--gt)}a:focus-visible,button:focus-visible{outline:2px solid var(--gt);outline-offset:3px;border-radius:6px}
footer{text-align:center;font:400 14px Plex;opacity:.75;margin-top:34px}
h1.sm{font-size:clamp(30px,8vw,54px);line-height:1.5}ol.st{padding:0 22px}ol.st li{margin:10px 0}.care{font:400 15px/1.9 Plex;opacity:.8;margin-top:26px}
.cards{display:grid;gap:10px}.cards a.box{display:block;text-decoration:none;color:inherit}.cards a.box b{color:var(--gt);font:600 20px Plex}
.bc{font:400 14px Plex;opacity:.85}.bc a{color:var(--gt)}
.tabs{display:none;gap:8px;overflow-x:auto;padding:4px 0 8px;margin:0}.js .tabs{display:flex}
.tabs button{flex:none;border:1px solid var(--line);background:var(--card);color:var(--ink);padding:4px 18px;min-height:44px;min-width:44px;border-radius:999px;font:500 16px Plex;cursor:pointer}
.tabs button[aria-selected=true]{background:var(--gt);color:var(--on);border-color:var(--gt)}
.js .gh{display:none}.hint{font:400 15px/1.8 Plex;opacity:.8;margin:0 0 6px}
ol.l{padding:0 24px}ol.l li{margin:9px 0}.kolb{display:grid;gap:12px}.kolb h4{font:600 17px Plex;margin:0 0 4px;color:var(--gt)}
.note{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:12px 16px;margin:14px 0}.note p{margin:4px 0 0}
.imgs{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:8px}.imgs img{width:100%%;height:auto;border-radius:10px;display:block}
video{width:100%%;border-radius:12px;background:#000}ol.days{padding:0 22px}ol.days li{margin:8px 0}
.draft{background:#8F600F;color:#fff;text-align:center;font:600 15px/1.6 Plex;padding:8px 12px;margin:-28px -18px 18px}.help{border:1.5px solid var(--gt)}.help h2{margin-top:0}details.fq{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:4px 16px;margin:8px 0}details.fq summary{cursor:pointer;font:600 17px Plex;min-height:44px;display:flex;align-items:center}details.fq p{margin:0 0 10px}
#bkc{display:flex;gap:8px;flex-wrap:wrap}#bkc button{border:1px solid var(--line);background:var(--card);color:var(--ink);padding:4px 18px;min-height:44px;border-radius:999px;font:500 16px Plex;cursor:pointer}#bkc button[aria-pressed=true]{background:var(--gt);color:var(--on);border-color:var(--gt)}.nojs{display:block}.js .nojs{display:none}.bchap{display:grid;gap:8px;margin-top:10px}.bname{border-top:1px solid var(--line);padding-top:8px}.bname summary{cursor:pointer;display:flex;gap:10px;align-items:center;flex-wrap:wrap;min-height:44px}.bname .tg{font:500 14px Plex;border:1px solid var(--line);border-radius:999px;padding:2px 10px;background:var(--card)}.bname ul{padding-inline-start:20px;margin:8px 0}.bname .here{opacity:.8}.bq{font-weight:600}.fimgfig{margin:0 0 6px}.fimgfig img{display:block;width:100%%;height:auto;aspect-ratio:4/3;max-height:360px;object-fit:cover;border-radius:16px}
body.tj .hero{background:radial-gradient(120%% 100%% at 50%% 0%%,#26346A 0%%,#0E1324 66%%);color:#F8F4EA;border-radius:22px;padding:34px 18px 30px;margin-bottom:14px}body.tj .hero h1{color:#E3B45C}body.tj .hero .kick{color:#F1D79B;opacity:1}body.tj .hero .star{color:#E3B45C}
body.tj .box{border-radius:22px;border-color:#E4DCC8;box-shadow:0 18px 40px -22px rgba(14,19,36,.45)}body.tj h2{font-size:26px;margin-top:38px}body.tj .had{border-inline-start-color:#E3B45C}body.tj .fimgfig img{border-radius:22px}
@media(prefers-color-scheme:dark){body.tj .box{border-color:#2A3452}}
.sit a{color:var(--gt);text-decoration:underline;text-underline-offset:3px}
.shwrap{position:relative;flex:none}.shbtn{display:inline-flex;align-items:center;justify-content:center;min-width:44px;min-height:44px;padding:0;border:1px solid var(--line);background:var(--card);color:var(--ink);opacity:.8;border-radius:999px;cursor:pointer}.shbtn:hover,.shbtn[aria-expanded=true]{border-color:var(--gold);opacity:1}
.shmenu{display:none;position:absolute;inset-inline-end:0;top:calc(100%% + 4px);z-index:4;flex-direction:column;gap:2px;padding:6px;min-width:178px;background:var(--card);border:1px solid var(--line);border-radius:12px;box-shadow:0 6px 20px rgba(0,0,0,.18)}.shwrap.open .shmenu{display:flex}.shmenu.up{top:auto;bottom:calc(100%% + 4px)}
.shmenu button,.shmenu a{display:flex;align-items:center;gap:10px;width:100%%;min-height:44px;padding:6px 12px;border:0;background:none;color:var(--ink);font:500 16px Plex;text-align:start;text-decoration:none;border-radius:8px;cursor:pointer}.shmenu button:hover,.shmenu a:hover{background:var(--bg)}.shmenu svg{flex:none;color:var(--gt)}
li.rs{position:relative;padding-inline-end:52px}li.rs .shwrap{position:absolute;inset-inline-end:0;top:-6px}.ay .shwrap{display:block;margin:8px auto 0;width:max-content}.ay .shmenu{inset-inline:auto;left:50%%;margin-left:-89px}
.modal{position:fixed;inset:0;z-index:50;background:rgba(5,8,18,.82);display:grid;place-items:center;padding:16px;overflow-y:auto;overscroll-behavior:contain}.mbox{background:var(--card);border-radius:18px;padding:14px;max-width:420px;width:100%%;display:grid;gap:12px;max-height:94vh;overflow:auto}.mbox img{width:100%%;height:auto;border-radius:12px;display:block}.mbox .hint{margin:0}
.sh{position:sticky;top:0;z-index:20;background:var(--bg);border-bottom:1px solid var(--line)}
.sh-in{max-width:860px;margin:0 auto;padding:6px 16px;display:flex;align-items:center;gap:10px;direction:rtl}
.sh-brand{display:flex;align-items:center;gap:8px;text-decoration:none;color:var(--ink);font:700 22px/1.2 Kufi,serif;flex:1;min-width:0;min-height:44px}
.sh-brand svg{width:26px;height:26px;flex:none;color:var(--gold)}.sh-brand span{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.sh-nav{display:flex;gap:2px}.sh-nav a{padding:0 12px;border-radius:10px;text-decoration:none;color:var(--ink);font:500 15px Plex,sans-serif;min-height:44px;display:inline-flex;align-items:center;white-space:nowrap}
.sh-nav a:hover{background:rgba(127,127,127,.12)}.sh-nav a[aria-current="page"]{background:rgba(45,74,138,.14);font-weight:600}
.sh-pill,.sh-theme{min-height:44px;padding:0 14px;border:1px solid var(--line);border-radius:999px;background:var(--card);color:var(--ink);font:500 15px Plex,sans-serif;text-decoration:none;display:inline-flex;align-items:center;cursor:pointer;white-space:nowrap}
.sh a:focus-visible,.sh button:focus-visible{outline:3px solid var(--gold);outline-offset:2px}
@media(max-width:640px){.sh-nav{position:fixed;inset:auto 0 0 0;z-index:21;display:grid;grid-template-columns:repeat(5,1fr);gap:0;background:var(--bg);border-top:1px solid var(--line);padding:4px 6px calc(4px + env(safe-area-inset-bottom,0px))}.sh-nav a{justify-content:center;padding:0 2px;font-size:13px;min-height:48px;text-align:center}body{padding-bottom:calc(66px + env(safe-area-inset-bottom,0px))}}
@media(max-width:320px){.sh-brand{font-size:18px}.sh-pill,.sh-theme{padding:0 9px;font-size:13px}.sh-in{gap:6px;padding:6px 10px}}
:root[data-theme="light"]{--bg:#F1F2F5;--ink:#1B2338;--gold:#A8761E;--gt:#8F600F;--on:#fff;--card:#fff;--line:#d9dce4}
:root[data-theme="dark"]{--bg:#0E1324;--ink:#E9E6DD;--gold:#E3B45C;--gt:#E3B45C;--on:#0E1324;--card:#161d33;--line:#2a3350}
:root[data-theme="dark"] body.tj .box{border-color:#2A3452}
footer.sf{opacity:1;margin-top:40px;padding-top:18px;border-top:1px solid var(--line)}.sf p{margin:0 0 6px;opacity:.8}.sf .sn{font-size:13px;opacity:.75}
.fl{margin:30px 0 0;padding-top:14px;border-top:1px solid var(--line)}.fl summary{cursor:pointer;font:500 16px Plex,sans-serif;min-height:44px;display:flex;align-items:center}.fl p{font:400 15px/1.8 Plex,sans-serif;opacity:.8;margin:4px 0 10px}
.sf nav{display:flex;flex-wrap:wrap;gap:0 16px;justify-content:center;margin-top:8px}.sf nav a{color:var(--gt);text-decoration:none;min-height:44px;display:inline-flex;align-items:center;padding:0 4px;font:500 15px Plex}.sf nav a:hover{text-decoration:underline}
</style>'''
JS_HEAD="<script>document.documentElement.className+=' js'</script>"

# ترويسة الموقع (شعار + أقسام + English + وضع ليلي مشترك مع التطبيق) وتذييل موحّد لكل الصفحات الثابتة
SH_MARK='<svg viewBox="0 0 64 64" fill="none" stroke="currentColor" stroke-width="2.6" aria-hidden="true"><rect x="14" y="14" width="36" height="36"/><rect x="14" y="14" width="36" height="36" transform="rotate(45 32 32)"/><circle cx="32" cy="32" r="5.2" fill="currentColor" stroke="none"/></svg>'
SH_EARLY='<script>try{var t=JSON.parse(localStorage.getItem("theme"));if(t==="dark"||t==="light")document.documentElement.dataset.theme=t}catch(e){}</script>'
SH_JS=('<script>(function(){var r=document.documentElement,b=document.getElementById("sh-theme");if(!b)return;'
 'function cur(){return r.dataset.theme||(matchMedia("(prefers-color-scheme: dark)").matches?"dark":"light")}'
 'function lab(){b.textContent=cur()==="dark"?"\u2600 \u0646\u0647\u0627\u0631\u064a":"\u263e \u0644\u064a\u0644\u064a"}'
 'b.onclick=function(){var t=cur()==="dark"?"light":"dark";r.dataset.theme=t;try{localStorage.setItem("theme",JSON.stringify(t))}catch(e){}lab()};lab()})();</script>')
def sitehead(r,active):
    def a(href,label,key):
        return f'<a href="{r}{href}"'+(' aria-current="page"' if key==active else '')+f'>{label}</a>'
    return ('<header class="sh" id="sitehead"><div class="sh-in">'
        f'<a class="sh-brand" href="{r}">{SH_MARK}<span>{SITE}</span></a>'
        '<nav class="sh-nav" aria-label="الأقسام">'+a('','اليوم','today')+a('#names','الأسماء','names')+a('feel/','قلبي الآن','feel')+a('#journey','رحلتي','journey')+a('#videos','فيديوهات','videos')+'</nav>'
        f'<a class="sh-pill" href="{r}en/" hreflang="en" lang="en" dir="ltr">English</a>'
        '<button class="sh-theme" id="sh-theme" type="button" aria-label="تبديل الوضع الليلي والنهاري"></button></div></header>'+SH_JS)
_ST=json.loads((pathlib.Path(__file__).parent.parent/'pages'/'site_texts.json').read_text(encoding='utf-8'))
NOTICE=_ST['analytics_notice']['text']
def feelist(r,cur):
    """قائمة «بماذا تشعر الآن؟» مطويّة في صفحات المشاعر فقط (13 رابطاً لصفحات المشاعر؛ الحالي معلَّم)."""
    links=''.join(f"<a href='{r}feel/{g['id']}/'"+(' aria-current=page' if g['id']==cur else '')+f">{e(g['label'])}</a>" for g in F)
    return (f'<details class="fl"><summary>بماذا تشعر الآن؟ ({arn(len(F))})</summary>'
            '<p>صفحة لكل شعور: كلمة وآية ودعاء وخطوات صغيرة والأسماء التي ترافقك.</p>'
            f'<div class="row">{links}</div></details>')
def _trust_links(r):
    ok=globals().get('TRUST_OK',{})
    x=''.join(f'<a href="{r}{k}/">{e(TRUST[k]["label"])}</a>' for k in ('about','method','privacy') if ok.get(k))
    return x+(f'<a href="{r}contact/">تواصل معنا</a>' if ok.get('contact') else f'<a href="{r}#contact">تواصل معنا</a>')
def foot(r):
    return (f'<footer class="sf"><p>مادة تربوية للتأمل، وهي قيد المراجعة الشرعية الدائمة. {SITE}</p><p class="sn">{e(NOTICE)}</p>'
        f'<nav aria-label="روابط الموقع"><a href="{r}">الرئيسية</a><a href="{r}feel/">قلبي الآن</a><a href="{r}books/">الكتب المجانية</a><a href="{r}en/" hreflang="en" lang="en">English</a>{_trust_links(r)}</nav></footer>\n</main>')
TAB_JS='''<script>(function(){var tabs=[].slice.call(document.querySelectorAll('.tabs [role=tab]')),ps=[].slice.call(document.querySelectorAll('.gp'));if(!tabs.length)return;
function show(k,save){tabs.forEach(function(t){var on=t.getAttribute('data-g')===k;t.setAttribute('aria-selected',String(on));t.tabIndex=on?0:-1});ps.forEach(function(p){p.hidden=p.getAttribute('data-g')!==k});if(save){try{localStorage.setItem('aud',JSON.stringify(k))}catch(e){}}}
var k='youngman';try{var s=JSON.parse(localStorage.getItem('aud'));if(s)k=s}catch(e){}
var m=location.hash.match(/^#g-([a-z]+)/);if(m)k=m[1];
if(!ps.some(function(p){return p.getAttribute('data-g')===k}))k='youngman';
show(k,false);
tabs.forEach(function(t,i){t.addEventListener('click',function(){show(t.getAttribute('data-g'),true);try{history.replaceState(null,'','#g-'+t.getAttribute('data-g'))}catch(e){}});
t.addEventListener('keydown',function(ev){var j=ev.key==='ArrowLeft'?i+1:ev.key==='ArrowRight'?i-1:-1;if(j<0||j>=tabs.length)return;ev.preventDefault();tabs[j].focus();tabs[j].click()})})})()</script>'''

SHARE_JS='''<script>(function(){
var h=document.getElementById('nm')||document.getElementById('fl');if(!h)return;
var isN=h.id==='nm',id=h.dataset.id,plain=h.dataset.plain,name=h.dataset.name,base=new URL(h.dataset.r||'../../',location.href).href,url=base+(isN?'n/':'feel/')+id+'/';
function full(t,ref){return t+(ref?'\\n'+ref:'')+(isN?'\\n«من تدبّر اسم الله: '+plain+'»':'')+'\\n\\nتجليات الأسماء\\n'+url}
function el(t,a,k){var e=document.createElement(t);for(var x in a||{})e.setAttribute(x,a[x]);(k||[]).forEach(function(c){e.append(c)});return e}
function copy(t){try{return navigator.clipboard.writeText(t).then(function(){return true},function(){return false})}catch(e){return Promise.resolve(false)}}
function wrap(c,text,mw){var out=[];text.split('\\n').forEach(function(p){var line='';p.split(' ').forEach(function(w){var t=line?line+' '+w:w;if(c.measureText(t).width>mw&&line){out.push(line);line=w}else line=t});out.push(line)});return out}
function card(text,label,ref,ay){
 var ld=function(f){return document.fonts?document.fonts.load(f).catch(function(){}):Promise.resolve()};
 return Promise.all([ld('700 80px Kufi'),ld('400 48px Quran'),ld('600 40px Naskh'),ld('500 30px Plex')]).then(function(){
  var W=1080,H=1350,cv=document.createElement('canvas');cv.width=W;cv.height=H;var c=cv.getContext('2d');c.direction='rtl';c.textAlign='center';c.textBaseline='middle';
  var g=c.createLinearGradient(0,0,0,H);g.addColorStop(0,'#0E1324');g.addColorStop(1,'#1F2A4F');c.fillStyle=g;c.fillRect(0,0,W,H);
  var rg=c.createRadialGradient(W/2,H*.42,0,W/2,H*.42,720);rg.addColorStop(0,'rgba(227,180,92,.22)');rg.addColorStop(1,'rgba(227,180,92,0)');c.fillStyle=rg;c.fillRect(0,0,W,H);
  c.strokeStyle='rgba(227,180,92,.55)';c.lineWidth=3;c.strokeRect(48,48,W-96,H-96);c.strokeStyle='rgba(227,180,92,.25)';c.lineWidth=1.5;c.strokeRect(66,66,W-132,H-132);
  c.fillStyle='#E3B45C';c.font='500 40px Plex,system-ui,sans-serif';c.fillText('تجليات الأسماء',W/2,132);
  var fam=ay?'Quran,serif':'Naskh,serif',wt=ay?400:600,body=ay?'﴿ '+text+' ﴾':text,size=ay?88:68,lines,lim=isN?H-760:H-520;
  for(;size>34;size-=2){c.font=wt+' '+size+'px '+fam;lines=wrap(c,body,W-240);if(lines.length*size*1.9<lim)break}
  var lh=size*1.9,y0=(isN?H/2-70:H/2)-(lines.length-1)*lh/2-20;
  if(label){c.fillStyle='#A9B3D0';c.font='500 34px Plex,system-ui,sans-serif';c.fillText(label,W/2,222)}
  c.fillStyle='#F4EFE2';c.shadowColor='rgba(227,180,92,.35)';c.shadowBlur=18;c.font=wt+' '+size+'px '+fam;lines.forEach(function(l,i){c.fillText(l,W/2,y0+i*lh)});c.shadowBlur=0;
  if(ref){c.fillStyle='#A9B3D0';c.font='500 30px Plex,system-ui,sans-serif';c.fillText(ref,W/2,isN?H-390:H-190)}
  if(isN){c.fillStyle='rgba(227,180,92,.4)';c.fillRect(W/2-60,H-345,120,3);c.fillStyle='#A9B3D0';c.font='500 30px Plex,system-ui,sans-serif';c.fillText('من تدبّر اسم الله',W/2,H-295);
   c.fillStyle='#E3B45C';c.font='700 96px Kufi,Naskh,serif';c.fillText(name,W/2,H-215)}
  c.fillStyle='rgba(227,180,92,.8)';c.font='500 26px Plex,system-ui,sans-serif';c.fillText('✦  اقرأ · تأمّل · جرّب  ✦',W/2,H-120);c.fillStyle='rgba(244,239,226,.55)';c.font='500 24px Plex,system-ui,sans-serif';c.fillText(new URL(base).host,W/2,H-78);
  return new Promise(function(r){cv.toBlob(function(b){r({blob:b,url:cv.toDataURL('image/png')})},'image/png')})})}
function modal(u){
 var opener=document.activeElement,po=document.body.style.overflow,m;
 function close(){document.removeEventListener('keydown',key,true);document.body.style.overflow=po;m.remove();if(opener&&opener.focus)opener.focus({preventScroll:true})}
 function key(e){if(e.key==='Escape'){e.preventDefault();close();return}if(e.key!=='Tab')return;var f=[].slice.call(m.querySelectorAll('a[href],button'));if(!f.length)return;var a=f[0],z=f[f.length-1];if(e.shiftKey&&document.activeElement===a){e.preventDefault();z.focus()}else if(!e.shiftKey&&document.activeElement===z){e.preventDefault();a.focus()}}
 var cl=el('button',{type:'button','class':'btn g'},['إغلاق']);cl.onclick=close;
 m=el('div',{'class':'modal',role:'dialog','aria-modal':'true','aria-label':'بطاقة للمشاركة'},[el('div',{'class':'mbox'},[el('img',{src:u,alt:'بطاقة'}),el('p',{'class':'hint'},['اضغط مطولاً على الصورة لحفظها أو مشاركتها، أو استعمل زر التنزيل.']),el('div',{'class':'row'},[el('a',{'class':'btn',href:u,download:'tajalliyat.png'},['تنزيل الصورة']),cl])])]);
 m.onclick=function(e){if(e.target===m)close()};document.body.style.overflow='hidden';document.addEventListener('keydown',key,true);document.body.append(m);m.querySelector('.btn').focus()}
function shareCard(text,label,ref,ay){return card(text,label,ref,ay).then(function(r){var f=new File([r.blob],'tajalliyat.png',{type:'image/png'});
 if(navigator.canShare&&navigator.canShare({files:[f]}))return navigator.share({files:[f],text:full(text,ref)}).catch(function(e){if(!e||e.name!=='AbortError')modal(r.url)});modal(r.url)})}
var I={share:'<circle cx="6" cy="12" r="2.4"/><circle cx="17.5" cy="6" r="2.4"/><circle cx="17.5" cy="18" r="2.4"/><path d="M8.2 10.8l7.1-3.6M8.2 13.2l7.1 3.6"/>',copy:'<rect x="8.5" y="8.5" width="12" height="12" rx="2.5"/><path d="M15.5 8.5V6A2.5 2.5 0 0013 3.5H6A2.5 2.5 0 003.5 6v7A2.5 2.5 0 006 15.5h2.5"/>',wa:'<path d="M3.5 20.5l1.4-4.6A8.6 8.6 0 1112 20.6a8.5 8.5 0 01-4-.99z"/><path d="M9.2 8.6c-.2 1.6 1 3.6 2.6 4.8s3 1.5 4 .9l.5-1.2-1.8-.9-.8.7a3.6 3.6 0 01-1.9-1.8l.6-.8-.8-1.7z"/>',card:'<rect x="3.5" y="4.5" width="17" height="15" rx="2.5"/><circle cx="9" cy="10" r="1.6"/><path d="M4 17l5-4.5 3.5 3 3-2.5L20 16"/>'};
function ico(p){return '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'+p+'</svg>'}
var op=null;
function closeM(){if(op){op.w.classList.remove('open');op.b.setAttribute('aria-expanded','false');op.m.style.transform='';op.m.classList.remove('up');op=null}}
document.addEventListener('click',function(e){if(op&&!op.w.contains(e.target))closeM()});
document.addEventListener('keydown',function(e){if(e.key==='Escape'&&op){var b=op.b;closeM();b.focus()}});
function fit(m){m.style.transform='';m.classList.remove('up');var r=m.getBoundingClientRect();if(r.bottom>innerHeight-6){m.classList.add('up');r=m.getBoundingClientRect();if(r.top<6){m.classList.remove('up');r=m.getBoundingClientRect()}}var dx=0;if(r.left<8)dx=8-r.left;else if(r.right>innerWidth-8)dx=innerWidth-8-r.right;if(dx)m.style.transform='translateX('+dx+'px)'}
function row(text,label,ref,ay){
 var cp=el('button',{type:'button'}),wa=el('a',{href:'https://wa.me/?text='+encodeURIComponent(full(text,ref)),target:'_blank',rel:'noopener'}),bc=el('button',{type:'button'});
 cp.innerHTML=ico(I.copy)+'<span class="lbl">نسخ</span>';wa.innerHTML=ico(I.wa)+'<span class="lbl">واتساب</span>';bc.innerHTML=ico(I.card)+'<span class="lbl">بطاقة للمشاركة</span>';
 cp.onclick=function(){var l=cp.querySelector('.lbl');copy(full(text,ref)).then(function(ok){l.textContent=ok?'تم النسخ ✓':'تعذّر النسخ';setTimeout(function(){l.textContent='نسخ'},1800)})};
 bc.onclick=function(){shareCard(text,label,ref,ay)};
 var menu=el('div',{'class':'shmenu','aria-label':'خيارات المشاركة'},[cp,wa,bc]),btn=el('button',{type:'button','class':'shbtn','aria-label':'مشاركة','aria-haspopup':'true','aria-expanded':'false'});btn.innerHTML=ico(I.share);
 var w=el('div',{'class':'shwrap'},[btn,menu]);
 btn.onclick=function(e){e.stopPropagation();var was=op&&op.w===w;closeM();if(!was){w.classList.add('open');btn.setAttribute('aria-expanded','true');op={w:w,b:btn,m:menu};fit(menu)}};
 menu.onclick=function(e){var t=e.target.closest('button,a');if(t)setTimeout(closeM,t.tagName==='A'?0:900)};
 return w}
if(isN){[].slice.call(document.querySelectorAll('.gp')).forEach(function(p){var ols=p.querySelectorAll('ol.l');
 [['تجلٍّ للتأمل','.'],['سؤال للتأمل','']].forEach(function(k,i){if(!ols[i])return;[].slice.call(ols[i].children).forEach(function(li){var t=li.textContent.trim();li.className='rs';li.append(row(t+k[1],k[0]))})})})}
else{var a=document.getElementById('ay');if(a)a.append(row(a.dataset.t,'',a.dataset.ref,true))}
})()</script>'''

BOOK_JS='''<script>(function(){
var s=document.getElementById('bk');if(!s)return;
var NM=JSON.parse(s.dataset.names),FN=JSON.parse(s.dataset.fnames),fid=s.dataset.f,R=s.dataset.r||'../../';
var BO=[['youth','كتاب الشاب'],['father','كتاب الأب'],['mother','كتاب الأم']],AM={youngman:'youth',father:'father',mother:'mother'};
var cur=null;try{cur=AM[JSON.parse(localStorage.getItem('aud'))]||null}catch(e){}
var chips=document.getElementById('bkc'),out=document.getElementById('bkb'),loading=null;
function el(t,a,k){var e=document.createElement(t);for(var x in a||{})e.setAttribute(x,a[x]);(k||[]).forEach(function(c){e.append(c)});return e}
function load(){if(window.BOOKX)return Promise.resolve();if(loading)return loading;loading=new Promise(function(ok,no){var sc=document.createElement('script');sc.src=R+'bookx.js';sc.onload=ok;sc.onerror=no;document.head.append(sc)});return loading}
function render(){
 [].slice.call(chips.children).forEach(function(b){b.setAttribute('aria-pressed',String(b.dataset.b===cur))});
 out.replaceChildren();if(!cur){out.append(el('p',{'class':'hint'},['اختر كتاباً لترى مواقف من الحياة تشبه حالك.']));return}
 out.append(el('p',{'class':'hint'},['جارٍ التحميل…']));
 load().then(function(){var X=window.BOOKX,chs=((X.map[fid]||{})[cur])||[];out.replaceChildren();
  if(!chs.length){out.append(el('p',{'class':'hint'},['لا مواقف مرتبطة بهذا الشعور في هذا الكتاب.']));return}
  var ids=[];chs.forEach(function(c){Object.keys(X.n[cur]).filter(function(i){return X.n[cur][i].c===c&&ids.indexOf(i)<0}).forEach(function(i){ids.push(i)})});
  ids.sort(function(a,b){return (FN.indexOf(b)>=0?1:0)-(FN.indexOf(a)>=0?1:0)});
  var box=el('div',{'class':'bchap'});
  ids.forEach(function(i){var r=X.n[cur][i];if(!NM[i])return;
   var sm=el('summary',{},[el('b',{},[NM[i]])]);if(FN.indexOf(i)>=0)sm.append(el('span',{'class':'tg'},['يرافق شعورك']));
   var ul=el('ul',{},r.s.map(function(x){return el('li',{},[el('b',{},[x[0]+': ']),x[1],el('span',{'class':'here'},[' استشعر الاسم: '+x[2]])])}));
   box.append(el('details',{'class':'bname'},[sm,el('p',{},[r.m]),ul,el('p',{'class':'bq'},[r.q]),el('p',{},[el('a',{href:R+'n/'+i+'/'},['صفحة الاسم'])])]))});
  out.append(box)}).catch(function(){out.replaceChildren(el('p',{'class':'hint'},['تعذّر تحميل الكتب الآن. جرّب لاحقاً.']))})}
BO.forEach(function(b){var x=el('button',{type:'button','data-b':b[0],'aria-pressed':'false'},[b[1]]);x.onclick=function(){cur=b[0];render()};chips.append(x)});
render()})()</script>'''

def arn(x):return str(x).translate(str.maketrans('0123456789','٠١٢٣٤٥٦٧٨٩'))
def head(title,desc,url,img,imgalt,ld,r,typ):
    t=e(title);d=e(desc)
    return f'''<!doctype html>
<html lang="ar" dir="rtl"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{t}</title>
<meta name="description" content="{d}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="{typ}"><meta property="og:locale" content="ar_AR"><meta property="og:site_name" content="{SITE}">
<meta property="og:title" content="{t}">
<meta property="og:description" content="{d}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{img}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="{e(imgalt)}">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{t}"><meta name="twitter:description" content="{d}"><meta name="twitter:image" content="{img}"><meta name="twitter:image:alt" content="{e(imgalt)}">
<meta name="theme-color" content="#0E1324">
<script type="application/ld+json">{json.dumps(ld,ensure_ascii=False)}</script>
{JS_HEAD}{SH_EARLY}
{PAGE_CSS % {'fonts':FONTS % {'r':r}}}</head><body>{sitehead(r,'names' if '/n/' in url else ('feel' if '/feel/' in url else None))}<main>
'''

CARE='إن كان الحزن أو القلق ثقيلاً ويطول أسابيع، أو راودتك أفكار بإيذاء نفسك، فالحديث مع طبيب أو مختص نفسي أو شخص تثق به جزء من الأخذ بالأسباب، ولا يتعارض مع التوكل على الله.'
HINT_TAJ='أين ترى هذا الاسم في يومك؟ اقرأها ببطء، ثم ابحث عن واحد منها اليوم.'
HINT_Q='لا تجب عنها كلها. اختر سؤالاً واحداً واجلس معه دقيقتين.'
IMG_FILES=[f'slide-{i}.jpg' for i in range(1,6)]+['wallpaper.jpg']

def crumbs(r,items):
    """items: [(label,href or None)]"""
    parts=[f"<a href='{h}'>{e(l)}</a>" if h else e(l) for l,h in items]
    return '<nav class="bc" aria-label="مسار التنقل">'+' › '.join(parts)+'</nav>'
def crumb_ld(items):
    return {'@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':i+1,'name':l,'item':u} for i,(l,u) in enumerate(items)]}

def related_names(pid,k=4):
    c={}
    for f in F:
        if pid in f['names']:
            for x in f['names']:
                if x!=pid:c[x]=c.get(x,0)+1
    order={n['id']:i for i,n in enumerate(A)}
    return sorted(c,key=lambda x:(-c[x],order[x]))[:k]

def group_panel(n,g):
    G=n['groups'][g];lab=GL[g];pid=n['id']
    tj=''.join(f'<li>{e(t)}</li>' for t in G['tajalliyat'])
    qs=''.join(f'<li>{e(t)}</li>' for t in G['questions'])
    tk=''.join(f"<div><h4>{lbl} <small>({len(G['tasks'][k])})</small></h4><ul>"+''.join(f'<li>{e(t)}</li>' for t in G['tasks'][k])+'</ul></div>' for k,lbl in KL)
    note=f"<div class='note'><b>ملاحظة للمربي</b><p>{e(G['note'])}</p></div>" if G.get('note') else ''
    return f'''<div class="gp" id="g-{g}" data-g="{g}" role="tabpanel" aria-labelledby="t-{g}">
<h3 class="gh">لـ{lab}</h3>
<p>{e(G['simple'])}</p><p style="opacity:.8">{e(G['deep'])}</p>
<h3>التجليات</h3><p class="hint">{HINT_TAJ}</p><ol class="l">{tj}</ol>
<h3>أسئلة التأمل</h3><p class="hint">{HINT_Q}</p><ol class="l">{qs}</ol>
<h3>المهام العملية</h3><div class="kolb">{tk}</div>
{note}<div class="note"><b>الخلاصة</b><p>{e(G['lesson'])}</p></div>
<p><a class="btn g" href="../../print/{pid}-{g}.html">اطبع الاسم لـ{lab} (PDF)</a></p>
</div>'''

def name_page(n,idx):
    pid=n['id'];url=f'{BASE}n/{pid}/'
    title=f"{n['plain']} — معناه وتجلياته وأسئلة التأمل | {SITE}"
    if len(title)>62:print('تحذير: عنوان طويل',pid,len(title))
    desc=cut(f"{n['tagline']}. {n['simple']}",155)
    ay=n['ayah'];q=PROD.get(pid)
    others=''.join(f"<div class='box ay sm'>{e(x['text'])}<small>﴿{e(x['surah'])}: {e(x['num'])}﴾</small></div>" for x in n['ayat'] if x['ref']!=ay['ref'])
    had=''.join(f"<blockquote class='had'>{e(h['text'])}<small>{e(h['src'])}</small></blockquote>" for h in n['hadith'])
    prints=''.join(f"<a href='../../print/{pid}-{k}.html'>{v}</a>" for k,v in GL.items())
    bc=[('الرئيسية',BASE),('الأسماء',BASE+'#names'),(n['plain'],url)]
    ld={'@context':'https://schema.org','@graph':[{'@type':'Article','headline':title,'description':desc,'inLanguage':'ar','url':url,'mainEntityOfPage':url,'image':f'{BASE}og/{pid}.jpg','author':author(),'dateModified':DM,'publisher':pub()},crumb_ld(bc)]}
    h=head(title,desc,url,f'{BASE}og/{pid}.jpg',f"{n['plain']} — {n['tagline']}",ld,'../../','article')
    tabs=''.join(f'<button type="button" role="tab" id="t-{g}" data-g="{g}" aria-controls="g-{g}" aria-selected="false">{lab}</button>' for g,lab in GL.items())
    panels=''.join(group_panel(n,g) for g in GL)
    body=f'''{crumbs('../../',[('الرئيسية','../../'),('الأسماء','../../#names'),(n['plain'],None)])}
<header class="hero" id="nm" data-id="{pid}" data-plain="{e(n['plain'])}" data-name="{e(n['name'])}">{STAR}<div class="kick">{SITE} · اسم من أسماء الله الحسنى</div><h1>{e(n['name'])}</h1><p class="tag">{e(n['tagline'])}</p></header>
<section><h2>المعنى</h2><div class="box"><p style="margin:0">{e(n['simple'])}</p></div></section>
<section><h2>آية الاسم</h2><div class="box ay">{e(ay['text'])}<small>﴿{e(ay['surah'])}: {e(ay['num'])}﴾</small></div></section>
<section><h2>المعنى العميق</h2><p>{e(n['deep'])}</p></section>
<section id="groups"><h2>لمن تقرأ؟</h2><div class="tabs" role="tablist" aria-label="لمن تقرأ؟">{tabs}</div>{panels}</section>
'''
    if q:
        art=q['article'];m=q['message']
        body+=f'''<section><h2>مقال التأمل</h2><h3>{e(art['title'])}</h3>{''.join(f'<p>{e(t)}</p>' for t in art['paras'])}</section>
<section><div class="note"><b>رسالة الأسبوع: {e(m['title'])}</b><p>{e(m['open'])}</p><p>{e(m['tajalli'])}</p><p><b>سؤال: </b>{e(m['question'])}</p><p><b>مهمة: </b>{e(m['task'])}</p></div></section>
'''
    if pid in VIDEOS and (OUT/'videos'/f'{pid}.mp4').exists():
        body+=f'''<section><h2>فيديو قصير · أقل من دقيقة</h2><h3>{e(VIDEOS[pid])}</h3><video controls preload="none" playsinline poster="../../videos/{pid}.jpg" src="../../videos/{pid}.mp4"></video></section>
'''
    if q and (OUT/'images'/pid).exists():
        ims=''.join(f"<a href='../../images/{pid}/{f}'><img loading='lazy' width='1080' height='{1920 if f.startswith('wall') else 1350}' src='../../images/{pid}/{f}' alt='{e(q['cover'])} — {i+1}'></a>" for i,f in enumerate(IMG_FILES) if (OUT/'images'/pid/f).exists())
        if ims:body+=f'<section><h2>صور للمشاركة</h2><p class="hint">خمس صور وخلفية للجوال. اضغط على الصورة لفتحها وحفظها.</p><div class="imgs">{ims}</div></section>\n'
    if others:body+=f'<section><h2>آيات أخرى</h2><div class="stack">{others}</div></section>\n'
    if had:body+=f'<section><h2>من السنة</h2>{had}</section>\n'
    fe=[f for f in F if pid in f['names'] and f.get('how',{}).get(pid)]
    rel=related_names(pid)
    by={m['id']:m for m in A}
    relhtml=('<p class="hint">وتجتمع معه في «قلبي الآن» أسماء:</p><div class="row">'+''.join(f"<a href='../{x}/'>{e(by[x]['plain'])}</a>" for x in rel)+'</div>') if rel else ''
    if fe or rel:   # قسم واحد: المشاعر التي يرافقها الاسم + الأسماء التي تجتمع معه
        body+='<section><h2>يرافقك في هذه المشاعر</h2>'+(('<div class="cards">'+''.join(f"<a class='box' href='../../feel/{f['id']}/'><b>{e(f['label'])}</b><p style='margin:6px 0 0'>{e(f['how'][pid])}</p></a>" for f in fe)+'</div>') if fe else '')+relhtml+'</section>\n'
    if DAYS:
        body+='<section><h2>رحلة الأسبوع مع هذا الاسم</h2><ol class="days">'+''.join(f'<li><b>{e(d[0])}</b>: {e(d[1])}</li>' for d in DAYS)+'</ol></section>\n'
    body+=f'''<div class="cta"><a class="btn" href="../../#journey">ابدأ رحلة الأسبوع</a><a class="btn g" href="../../#names">كل الأسماء</a><a class="btn g" href="../../feel/">قلبي الآن</a></div>
<section><h2>اطبع الاسم بمعناه وأسئلته وتجلياته (PDF)</h2><div class="row">{prints}</div></section>
'''
    return h+body+foot('../../')+TAB_JS+SHARE_JS+'</body></html>'

def feel_page(f):
    fid=f['id'];url=f'{BASE}feel/{fid}/';by={m['id']:m for m in A}
    title=ftitle(f['topic'])
    nm=[by[x]['plain'] for x in f['names'][:3]]
    desc=cut(f"{f['open']} آية ودعاء وثلاث خطوات صغيرة مع أسماء الله: {nm[0]} "+' '.join('و'+x for x in nm[1:])+'.',160)
    ay=f['ayah'];dua=f['dua']
    bc=[('الرئيسية',BASE),('قلبي الآن',BASE+'feel/'),(f['label'],url)]
    ld={'@context':'https://schema.org','@graph':[{'@type':'WebPage','name':title,'description':desc,'url':url,'inLanguage':'ar','image':f'{BASE}og/feel-{fid}.jpg','isPartOf':{'@type':'WebSite','name':SITE,'url':BASE},'author':author(),'dateModified':DM,'publisher':pub(),'about':[{'@type':'Thing','name':by[x]['plain'],'url':f'{BASE}n/{x}/'} for x in f['names']]},crumb_ld(bc)]}
    h=head(title,desc,url,f'{BASE}og/feel-{fid}.jpg',f"بطاقة: أسماء الله الحسنى عند {f['topic']}",ld,'../../','article')
    cards=''.join(f"<a class=\"box\" href=\"../../n/{x}/\"><b>{e(by[x]['plain'])}</b> — {e(by[x]['tagline'])}<p style=\"margin:6px 0 0\">{e(f['how'][x])}</p></a>" for x in f['names'])
    now=''.join(f'<li>{e(t)}</li>' for t in f['now'])
    chips=''.join(f"<a href='../{g['id']}/'{' aria-current=page' if g['id']==fid else ''}>{e(g['label'])}</a>" for g in F)
    body=f'''{crumbs('../../',[('الرئيسية','../../'),('قلبي الآن','../'),(f['label'],None)])}
<header class="hero" id="fl" data-id="{fid}">{STAR}<div class="kick">{SITE} · قلبي الآن</div><h1 class="sm">أسماء الله الحسنى عند {e(f['topic'])}</h1><p class="tag">{e(f['open'])}</p></header>
{fimg(fid,'../../')}
<section><h2>كلمة للقلب</h2><div class="box"><p style="margin:0">{e(f['message'])}</p></div></section>
<section><h2>آية</h2><div class="box ay" id="ay" data-t="{e(ay['text'])}" data-ref="[ {e(ay['surah'])}: {arn(ay['num'])} ]">﴿{e(ay['text'])}﴾<small>سورة {e(ay['surah'])}، الآية {e(ay['num'])}</small></div></section>
<section><h2>أسماء ترافقك في هذا الشعور</h2><div class="cards">{cards}</div></section>
<section><h2>الآن، في دقائق</h2><ol class="st">{now}</ol></section>
<section><h2>دعاء</h2><div class="had">{e(dua['text'])}<small>{e(dua['src'])}</small></div></section>
<section id="bk" data-f="{fid}" data-names="{e(json.dumps({m['id']:m['name'] for m in A},ensure_ascii=False))}" data-fnames="{e(json.dumps(f['names']))}"><h2>مواقف تشبه حالك</h2><p class="hint">من الكتب المجانية: مواقف من الحياة وأين يظهر الاسم فيها.</p><div id="bkc"></div><div id="bkb"></div><p class="nojs"><a href="../../books/">اقرأ الكتب المجانية: دليل الشاب والأب والأم</a></p></section>
<div class="cta"><a class="btn" href="../../#journey">رحلة الأسبوع</a><a class="btn g" href="../">كل المشاعر</a></div>
{feelist('../../',fid)}
<p class="care">{CARE}</p>
'''
    return h+body+foot('../../')+SHARE_JS+BOOK_JS+'</body></html>'

FIMG={'angry':'غيوم عاصفة تنفرج عن أفق ذهبي هادئ','anxious':'دوائر ذهبية تهدأ على سطح ماء داكن','guilty':'باب خشبي مفتوح يتسلّل منه ضوء دافئ','lonely':'فانوس ذهبي وحيد على كثبان في ليل مليء بالنجوم','rizq':'نهر من ضوء ذهبي يجري في وادٍ مظلم','sad':'نافذة مضاءة بنور دافئ في مساء ماطر','tired':'طريق حجري يتعرّج في الضباب نحو شروق ذهبي','weak':'غصن صغير ينمو من شق في صخرة نحو شعاع نور','wronged':'ميزان من نور فوق ماء ساكن','worried':'خيوط من نور ذهبي متشابكة تنفرج إلى خطوط مستقيمة هادئة','grateful':'حقل من أضواء ذهبية صغيرة تتفتح وتصعد في العتمة','confused':'ضباب ينقشع عن تلال زرقاء مع وهج ذهبي عند الأفق','afraid':'نجمة صغيرة ثابتة يحيط بها نور هادئ في سماء واسعة'}
def fimg(fid,r):
    return f'<figure class="fimgfig"><img src="{r}images/feel/{fid}.webp" alt="{e(FIMG[fid])}" width="1200" height="900" loading="lazy" decoding="async"></figure>' if fid in FIMG else ''
PAGES_DIR=pathlib.Path(__file__).resolve().parents[1]/'pages'
def load_pages():
    d=PAGES_DIR/'feel';out={}
    if d.exists():
        for f in sorted(d.glob('*.json')):
            p=json.loads(f.read_text(encoding='utf-8'));out[p['id']]=p
    return out
SITE_TEXTS=json.loads((PAGES_DIR/'site_texts.json').read_text(encoding='utf-8')) if (PAGES_DIR/'site_texts.json').exists() else {}
TRUST=json.loads((PAGES_DIR/'trust.json').read_text(encoding='utf-8')) if (PAGES_DIR/'trust.json').exists() else {}
TRUST_OK={k:True for k,v in TRUST.items() if v.get('status')=='approved'}
def trust_page(k,t,draft):
    url=(BASE+f'draft/site/{k}/') if draft else f'{BASE}{k}/'
    final=f'{BASE}{k}/';r='../../../' if draft else '../'
    desc=cut(t['desc'],160);title=f"{t['title']} | {SITE}"
    bc=[('الرئيسية',BASE),(t['label'],final)]
    ld={'@context':'https://schema.org','@graph':[{'@type':'AboutPage' if k=='about' else ('ContactPage' if k=='contact' else 'WebPage'),'name':title,'description':desc,'url':final,'inLanguage':'ar','isPartOf':{'@type':'WebSite','name':SITE,'url':BASE},'dateModified':DM,'publisher':pub()},crumb_ld(bc)]}
    h=head(title,desc,url,f'{BASE}og/default.jpg',SITE,ld,r,'website')
    if draft:h=h.replace('<meta charset="utf-8">','<meta charset="utf-8"><meta name="robots" content="noindex,nofollow">',1)
    ban='<div class="draft">مسودة قيد المراجعة، غير منشورة</div>' if draft else ''
    secs=''
    for sc in t['sections']:
        secs+=f"<section class='box'><h2 style='margin-top:0'>{e(sc['h'])}</h2>"+''.join(f'<p>{e(x)}</p>' for x in sc.get('p',[]))
        if sc.get('ul'):secs+='<ul>'+''.join(f'<li>{e(x)}</li>' for x in sc['ul'])+'</ul>'
        secs+='</section>'
    body=f'''{ban}{crumbs(r,[('الرئيسية',r),(t['label'],None)])}
<header class="hero">{STAR}<div class="kick">{SITE}</div><h1 class="sm">{e(t['h1'])}</h1><p class="tag">{e(t['lead'])}</p></header>{secs}'''
    return h+body+foot(r)+'</body></html>'

def ay_html(a,cls='box ay sm'):
    pre='من ' if a.get('partial') else ''
    return f"<div class='{cls}'>﴿{e(a['text'])}﴾<small>{pre}سورة {e(a['surah'])}، الآية {e(a['num'])}</small></div>"
def feel_page_new(p,r,draft):
    fid=p['id'];by={m['id']:m for m in A};final=f'{BASE}feel/{fid}/';url=(BASE+f'draft/feel/{fid}/') if draft else final
    title=ftitle(p['topic'])
    nm=[by[x]['plain'] for x in p['names'][:3]]
    desc=cut(f"{p['open']} آية ودعاء وخطوات صغيرة مع أسماء الله: {nm[0]} "+' '.join('و'+x for x in nm[1:])+'.',160)
    refs=p['ayah']
    bc=[('الرئيسية',BASE),('قلبي الآن',BASE+'feel/'),(p['label'],final)]
    ld={'@context':'https://schema.org','@graph':[{'@type':'WebPage','name':title,'description':desc,'url':final,'inLanguage':'ar','image':f'{BASE}og/feel-{fid}.jpg','isPartOf':{'@type':'WebSite','name':SITE,'url':BASE},'author':author(),'dateModified':DM,'publisher':pub()},crumb_ld(bc)]}
    h=head(title,desc,url,f'{BASE}og/feel-{fid}.jpg',f"بطاقة: أسماء الله الحسنى عند {p['topic']}",ld,r,'article')
    h=h.replace('<body><main>','<body class="tj"><main>',1)
    if draft:h=h.replace('<meta charset="utf-8">','<meta charset="utf-8"><meta name="robots" content="noindex,nofollow">',1)
    st=''
    for s_ in p['stories']:
        st+=f"<h3>{e(s_['title'])}</h3><p>{e(s_['text'])}</p>"+''.join(ay_html(a) for a in s_['ayat'])
        for hd in s_['hadith']:st+=f"<blockquote class='had'>{e(hd['text'])}<small>{e(hd['src'])}</small></blockquote>"
    steps=''.join(f'<li>{e(t)}</li>' for t in p['steps'])
    cards=''.join(f"<a class=\"box\" href=\"{r}n/{x}/\"><b>{e(by[x]['plain'])}</b> — {e(by[x]['tagline'])}<p style=\"margin:6px 0 0\">{e(p['how'][x])}</p>"+(ay_html(p['name_ayat'][x],'ay sm') if x in p.get('name_ayat',{}) else '')+"</a>" for x in p['names'])
    duas=''.join(f"<div class=\"had\">{e(d['text'])}<small>{e(d['src'])}</small></div>" for d in p['dua'])
    comp=''.join(f'<li>{e(t)}</li>' for t in p['companion'])
    faq=''.join(f"<details class='fq'><summary>{e(q['q'])}</summary><p>{e(q['a'])}</p></details>" for q in p['faq'])
    hp=SITE_TEXTS.get('help',{})
    chips=''.join(f"<a href='{r}feel/{g['id']}/'{' aria-current=page' if g['id']==fid else ''}>{e(g['label'])}</a>" for g in F)
    banner='<div class="draft">مسودة قيد المراجعة الشرعية، غير منشورة</div>' if draft else ''
    sit=''
    if p.get('situations'):
        sit='<section><h2>مواقف تشبه حالك</h2><p class="hint">مواقف من الحياة، وأين يظهر الاسم فيها.</p>'+''.join(f"<div class='box sit'><h3>{e(x['title'])}</h3><p>{e(x['scene'])}</p><p><b>استشعر الاسم: <a href='{r}n/{x['name']}/'>{e(by[x['name']]['plain'])}</a>.</b> {e(x['here'])}</p><p class='hint' style='margin:0'>خطوة صغيرة: {e(x['act'])}</p></div>" for x in p['situations'])+'</section>'
    body=f'''{banner}{crumbs(r,[('الرئيسية',r),('قلبي الآن',r+'feel/'),(p['label'],None)])}
<header class="hero" id="fl" data-id="{fid}" data-r="{r}">{STAR}<div class="kick">{SITE} · قلبي الآن</div><h1 class="sm">أسماء الله الحسنى عند {e(p['topic'])}</h1><p class="tag">{e(p['open'])}</p></header>
{fimg(fid,r)}
<section><h2>ما يحدث في القلب</h2><div class="box"><p style="margin:0">{e(p['inside'])}</p></div></section>
<section><h2>آية</h2><div class="box ay" id="ay" data-t="{e(refs['text'])}" data-ref="[ {e(refs['surah'])}: {arn(refs['num'])} ]">﴿{e(refs['text'])}﴾<small>سورة {e(refs['surah'])}، الآية {e(refs['num'])}</small></div></section>
<section><h2>حزن الأنبياء وكلامهم مع الله</h2>{st}</section>
<section><h2>كلمة للقلب</h2><div class="box"><p style="margin:0">{e(p['comfort'])}</p></div>{ay_html(p['comfort_ayah'])}</section>
<section><h2>الآن، في دقائق</h2><ol class="st">{steps}</ol></section>
<section><h2>أسماء ترافقك في هذا الشعور</h2><div class="cards">{cards}</div></section>
<section><h2>دعاء</h2>{duas}</section>
{('<section><h2>'+e(p.get('companion_title','إن كان من تحب حزيناً'))+'</h2><ul>'+comp+'</ul></section>') if comp else ''}
<section><h2>{e(p.get('faq_title','أسئلة يسألها الحزين'))}</h2>{faq}</section>
{('<section class="box help"><h2>'+e(hp.get('title',''))+'</h2><p style="margin:0">'+e(hp.get('text',''))+'</p></section>') if p.get('help',True) else ''}
{sit}<p class="hint">لمن أراد التوسع: <a href="{r}books/">الكتب المجانية للشاب والأب والأم</a>.</p>
<div class="cta"><a class="btn" href="{r}#journey">رحلة الأسبوع</a><a class="btn g" href="{r}feel/">كل المشاعر</a></div>
{feelist(r,fid)}
'''
    return h+body+foot(r)+SHARE_JS+'</body></html>'


def feel_hub():
    url=f'{BASE}feel/';title=f'قلبي الآن: بماذا تشعر؟ أسماء الله الحسنى لكل حال | {SITE}'
    desc='اختر ما تشعر به: حزن، قلق، وحدة، ذنب، غضب، ظلم، تعب، حيرة، خوف أو ضعف. ستجد كلمة تطمئنك وآية ودعاءً وخطوات صغيرة والأسماء التي ترافقك.'
    bc=[('الرئيسية',BASE),('قلبي الآن',url)]
    ld={'@context':'https://schema.org','@graph':[{'@type':'CollectionPage','name':title,'description':desc,'url':url,'inLanguage':'ar','image':f'{BASE}og/feel.jpg','isPartOf':{'@type':'WebSite','name':SITE,'url':BASE},'dateModified':DM,'publisher':pub(),'hasPart':[{'@type':'WebPage','name':f['label'],'url':f"{BASE}feel/{f['id']}/"} for f in F]},crumb_ld(bc)]}
    h=head(title,desc,url,f'{BASE}og/feel.jpg','بطاقة: قلبي الآن — بماذا تشعر؟',ld,'../','website')
    cards=''.join(f"<a class=\"box\" href=\"{f['id']}/\"><b>{e(f['label'])}</b> — عند {e(f['topic'])}<p style=\"margin:6px 0 0\">{e(f['open'])}</p></a>" for f in F)
    body=f'''{crumbs('../',[('الرئيسية','../'),('قلبي الآن',None)])}
<header class="hero">{STAR}<div class="kick">{SITE}</div><h1 class="sm">قلبي الآن: بماذا تشعر؟</h1><p class="tag">اختر ما تشعر به، وانظر أي اسم من أسماء الله الحسنى يرافقك فيه.</p></header><section><div class="cards">{cards}</div></section><p class="care">{CARE}</p>'''
    return h+body+foot('../')+'</body></html>'


def lines(n):return ''.join('<i></i>' for _ in range(n))
def print_page(n,g):
    G=n['groups'][g];ay=n['ayah'];lab=GL[g]
    qs=''.join(f"<li><span>{e(q)}</span><b>{lines(2)}</b></li>" for q in G['questions'])
    tj=''.join(f"<li><em></em>{e(t)}</li>" for t in G['tajalliyat'])
    tk=''.join(f"<div class='tk'><h4>{lbl}</h4><ul>"+''.join(f"<li>{e(t)}</li>" for t in G['tasks'][k])+"</ul></div>" for k,lbl in KL)
    had=n['hadith'][0] if n['hadith'] else None
    note=G.get('note','')
    notelbl='للمربّي' if g in('boy','girl') else 'ملاحظة'
    foot=f"<div class='pf'>{SITE} · {e(n['plain'])} · {lab} <span>{BASE.replace('https://','')}</span></div>"
    return f'''<!doctype html>
<html lang="ar" dir="rtl"><head><meta charset="utf-8"><title>{e(n['plain'])} — {lab} — {SITE} (للطباعة)</title>
<meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex">
<style>{FONTS % {'r':'../'}}
@page{{size:A4;margin:12mm}}
*{{box-sizing:border-box}}html{{-webkit-print-color-adjust:exact;print-color-adjust:exact}}
body{{margin:0;background:#ddd;color:#1B2338;font:400 12.5pt/1.85 Naskh,serif}}
.bar{{position:sticky;top:0;background:#1B2338;color:#fff;text-align:center;padding:10px;font:500 14px Plex}}
.bar button{{font:600 14px Naskh;background:#E3B45C;border:0;border-radius:999px;padding:6px 18px;margin:0 8px;cursor:pointer}}
.pg{{width:210mm;min-height:297mm;margin:12px auto;background:#fff;padding:12mm;position:relative;display:flex;flex-direction:column;break-after:page;overflow:hidden}}
.pg:last-child{{break-after:auto}}
.frame{{position:absolute;inset:6mm;border:1.2pt solid #A8761E;border-radius:3mm;opacity:.45;pointer-events:none}}
.frame:after{{content:"";position:absolute;inset:1.6mm;border:.5pt solid #A8761E;border-radius:2mm}}
.in{{position:relative;flex:1;padding:6mm 5mm 0;display:flex;flex-direction:column}}
.hd{{text-align:center;color:#A8761E}}.star{{width:12mm;height:12mm}}
.kick{{font:500 9pt Plex;color:#1B2338;opacity:.7;letter-spacing:.04em}}
h1{{font:700 66pt/1.15 Kufi;margin:2mm 0 0}}.tag{{font:600 14pt/1.6 Naskh;color:#1B2338;margin:0}}
.chip{{display:inline-block;border:1pt solid #A8761E;border-radius:99px;padding:0 4mm;font:500 10pt Plex;margin-top:3mm;color:#A8761E}}
h2{{font:700 14pt Kufi;color:#A8761E;margin:6mm 0 1.5mm;display:flex;align-items:center;gap:3mm}}
h2:after{{content:"";flex:1;height:.6pt;background:#A8761E;opacity:.4}}
.ayb{{border:.8pt solid #d8c9a6;background:#fbf7ec;border-radius:3mm;text-align:center;padding:3mm 5mm;font:400 21pt/2.1 Quran}}
.ayb small{{display:block;font:500 9pt Plex;opacity:.7}}
p{{margin:0}}.had{{font-size:10.5pt;border-right:2pt solid #A8761E;padding-right:3mm;margin-top:2mm}}.had small{{display:block;font:400 8.5pt Plex;opacity:.7}}
ol{{margin:0;padding:0;list-style:none;counter-reset:q}}
ol li{{counter-increment:q;margin:0 0 2.4mm;position:relative;padding-right:9mm;break-inside:avoid}}
ol li:before{{content:counter(q);position:absolute;right:0;top:0;width:6.5mm;height:6.5mm;border-radius:50%;border:.8pt solid #A8761E;color:#A8761E;font:700 9pt/6.2mm Kufi;text-align:center}}
ol li span{{font-weight:600}}ol li b{{display:block}}ol li b i{{display:block;height:5.6mm;border-bottom:.5pt dotted #8a8f9e}}
.cols{{columns:2;column-gap:8mm}}.cols ul{{list-style:none;margin:0;padding:0}}
.cols li{{display:flex;gap:2.6mm;margin:0 0 2.6mm;break-inside:avoid;font-size:11.5pt;line-height:1.65}}
.cols li em{{flex:none;width:4.2mm;height:4.2mm;border:.9pt solid #A8761E;border-radius:50%;margin-top:1.6mm}}
.sub{{font:400 10pt Plex;opacity:.7;margin:-1mm 0 3mm}}
.tkg{{display:grid;grid-template-columns:1fr 1fr;gap:3mm}}
.tk{{border:.8pt solid #d8c9a6;border-radius:3mm;padding:2.5mm 4mm;break-inside:avoid}}.tk h4{{font:700 11pt Kufi;color:#A8761E;margin:0 0 1mm}}
.tk ul{{margin:0;padding:0 4mm;font-size:10.5pt;line-height:1.6}}.tk li{{margin:0 0 1mm}}
.les{{margin-top:5mm;text-align:center;font:700 14pt/1.8 Naskh;color:#A8761E;border-top:.6pt solid #d8c9a6;border-bottom:.6pt solid #d8c9a6;padding:3mm}}
.nt{{margin-top:4mm;font-size:10.5pt;background:#f3f4f8;border-radius:3mm;padding:3mm 4mm}}.nt b{{font-family:Kufi;color:#A8761E}}
.pf{{margin-top:auto;padding-top:3mm;border-top:.5pt solid #d8c9a6;display:flex;justify-content:space-between;font:400 8pt Plex;opacity:.7}}
@media print{{body{{background:#fff}}.bar{{display:none}}.pg{{margin:0;box-shadow:none;width:auto;height:271mm;min-height:0;padding:0}}}}
</style></head><body>
<div class="bar">للطباعة أو الحفظ PDF <button onclick="print()">اطبع / احفظ PDF</button> <a style="color:#E3B45C" href="../pdf/{n['id']}-{g}.pdf">تحميل PDF جاهز</a></div>
<section class="pg"><div class="frame"></div><div class="in">
<div class="hd">{STAR}<div class="kick">{SITE}</div><h1>{e(n['name'])}</h1><p class="tag">{e(n['tagline'])}</p><span class="chip">لـ{lab}</span></div>
<h2>معنى الاسم</h2><p>{e(G['simple'])}</p>
<h2>آية الاسم</h2><div class="ayb">{e(ay['text'])}<small>﴿{e(ay['surah'])}: {e(ay['num'])}﴾</small></div>
<h2>المعنى الأعمق</h2><p>{e(G['deep'])}</p>
{('<div class="had">'+e(had['text'])+'<small>'+e(had['src'])+'</small></div>') if had else ''}
{foot}</div></section>
<section class="pg"><div class="frame"></div><div class="in"><h2 style="margin-top:2mm">أسئلة للتأمل والكتابة</h2><div class="sub">اقرأ السؤال، واكتب أول ما يخطر في قلبك.</div><ol>{qs}</ol>{foot}</div></section>
<section class="pg"><div class="frame"></div><div class="in"><h2 style="margin-top:2mm">تجليات الاسم في حياتي</h2><div class="sub">ضع علامة على ما لاحظتَه في أيامك هذا الأسبوع. التجليات علامات للتأمل لا وعد بحدوثها.</div><div class="cols"><ul>{tj}</ul></div>{foot}</div></section>
<section class="pg"><div class="frame"></div><div class="in"><h2 style="margin-top:2mm">مهام عملية</h2><div class="tkg">{tk}</div>
<div class="les">{e(G['lesson'])}</div>{('<div class="nt"><b>'+notelbl+':</b> '+e(note)+'</div>') if note else ''}{foot}</div></section>
</body></html>'''

(OUT/'n').mkdir(parents=True,exist_ok=True);(OUT/'print').mkdir(exist_ok=True)
for n in A:
    d=OUT/'n'/n['id'];d.mkdir(parents=True,exist_ok=True)
    (d/'index.html').write_text(name_page(n,0),encoding='utf-8')
    for g in GL:(OUT/'print'/f"{n['id']}-{g}.html").write_text(print_page(n,g),encoding='utf-8')
today=datetime.date.today().isoformat()
(OUT/'feel').mkdir(exist_ok=True)
(OUT/'feel'/'index.html').write_text(feel_hub(),encoding='utf-8')
PG=load_pages()
for f in F:
    pg=PG.get(f['id'])
    if pg and pg.get('status')=='approved':
        import shutil;shutil.rmtree(OUT/'draft'/'feel'/f['id'],ignore_errors=True)
    if pg and pg.get('status')!='approved':
        d=OUT/'draft'/'feel'/f['id'];d.mkdir(parents=True,exist_ok=True)
        (d/'index.html').write_text(feel_page_new(pg,'../../../',True),encoding='utf-8')
        pg=None
    d=OUT/'feel'/f['id'];d.mkdir(parents=True,exist_ok=True)
    (d/'index.html').write_text(feel_page_new(pg,'../../',False) if pg else feel_page(f),encoding='utf-8')
for k,t in TRUST.items():
    if t.get('status')=='approved':
        shutil.rmtree(OUT/'draft'/'site'/k,ignore_errors=True)
        d=OUT/k;d.mkdir(parents=True,exist_ok=True);(d/'index.html').write_text(trust_page(k,t,False),encoding='utf-8')
    else:
        d=OUT/'draft'/'site'/k;d.mkdir(parents=True,exist_ok=True);(d/'index.html').write_text(trust_page(k,t,True),encoding='utf-8')
urls=[BASE,BASE+'athar.html']+[BASE+x for x in ('books/','books/youth/','books/father/','books/mother/') if (OUT/x/'index.html').exists()]
urls+=[BASE+'feel/']+[f"{BASE}feel/{f['id']}/" for f in F]+[f"{BASE}n/{n['id']}/" for n in A]
urls+=[f'{BASE}{k}/' for k in TRUST_OK]
# lastmod: يتغيّر التاريخ فقط حين يتغيّر محتوى الصفحة المرئي (بصمة بلا JSON-LD). مخزن: source/lastmod.json
LMF=pathlib.Path(__file__).resolve().parents[1]/'lastmod.json'
LMS=json.loads(LMF.read_text(encoding='utf-8')) if LMF.exists() else {}
def lmhash(t):return hashlib.sha1(re.sub(r'<script type="application/ld\+json">.*?</script>','',t,flags=re.S).encode()).hexdigest()[:12]
def url_file(u):
    q=u[len(BASE):];return OUT/('index.html' if q=='' else (q+'index.html' if q.endswith('/') else q))
NLM={}
for u in urls:
    f=url_file(u)
    if not f.exists():continue
    t=f.read_text(encoding='utf-8');hh=lmhash(t);o=LMS.get(u)
    dd=o['d'] if o and o['h']==hh else today
    NLM[u]={'h':hh,'d':dd}
    if DM in t:f.write_text(t.replace(DM,dd),encoding='utf-8')
LMF.write_text(json.dumps(NLM,ensure_ascii=False,indent=0,sort_keys=True)+'\n',encoding='utf-8')
for _f in (OUT/'draft').rglob('index.html'):
    _t=_f.read_text(encoding='utf-8')
    if DM in _t:_f.write_text(_t.replace(DM,today),encoding='utf-8')
(OUT/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'<url><loc>{u}</loc><lastmod>{NLM[u]["d"]}</lastmod></url>\n' for u in urls if u in NLM)+'</urlset>\n')
(OUT/'robots.txt').write_text(f'User-agent: *\nAllow: /\nDisallow: /print/\nDisallow: /draft/\nSitemap: {BASE}sitemap.xml\n')
(OUT/'404.html').write_text(f'<!doctype html><meta charset=utf-8><meta http-equiv=refresh content="0;url={BASE}"><title>{SITE}</title><a href="{BASE}">{SITE}</a>')
json.dump([{'id':n['id'],'name':n['name'],'plain':n['plain'],'tagline':n['tagline']} for n in A],open(OUT/'og_list.json','w'),ensure_ascii=False)
print('pages',len(A),'print',len(A)*6)
