#!/usr/bin/env python3
"""معاينة: رأس مميز للصفحة الأولى العربية (نفس أسلوب الصفحة الإنجليزية) + بطاقة تجلّي اليوم بإطار ذهبي.
علم HERO (افتراضي 1). الاستعمال: hero.py <مجلد-الإخراج>"""
import sys, pathlib

OUT = pathlib.Path(sys.argv[1])
p = OUT / 'index.html'
s = p.read_text(encoding='utf-8')

CSS = '''<style id="hero2-css">
.hero2{position:relative;isolation:isolate;overflow:hidden;margin:14px 0 22px;padding:clamp(28px,6vw,52px) 20px clamp(26px,5vw,44px);border-radius:26px;text-align:center;color:#F8F4EA;background:radial-gradient(120% 100% at 50% 0%,#233062 0%,#0E1324 65%);box-shadow:0 22px 44px -26px rgba(14,19,36,.7)}
.hero2::before{content:"";position:absolute;inset:0;z-index:-1;opacity:.55;background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='96' height='96' viewBox='0 0 96 96'%3E%3Cg fill='none' stroke='%23E3B45C' stroke-opacity='.18'%3E%3Crect x='28' y='28' width='40' height='40'/%3E%3Crect x='28' y='28' width='40' height='40' transform='rotate(45 48 48)'/%3E%3C/g%3E%3C/svg%3E");-webkit-mask-image:radial-gradient(70% 90% at 50% 40%,#000 25%,transparent 100%);mask-image:radial-gradient(70% 90% at 50% 40%,#000 25%,transparent 100%)}
.hero2-ar{margin:0;font-family:var(--f-display);font-weight:700;font-size:clamp(32px,12vw,92px);line-height:1.3;color:#E3B45C;text-shadow:0 6px 36px rgba(227,180,92,.28)}
.hero2-tag{margin:10px auto 0;max-width:28em;font-family:var(--f-ui);font-size:clamp(17px,3.6vw,22px);line-height:1.8;color:#F1D79B}
.hero2-cta{display:flex;flex-wrap:wrap;gap:10px;justify-content:center;margin-top:24px}
.hero2-cta a{min-height:48px;display:inline-flex;align-items:center;padding:0 26px;border-radius:999px;text-decoration:none;font-family:var(--f-ui);font-weight:600;font-size:17px;border:1.5px solid rgba(248,244,234,.45);color:#F8F4EA;transition:transform .15s,background .2s}
.hero2-cta a:first-child{background:#E3B45C;border-color:#E3B45C;color:#0E1324}
.hero2-cta a:hover{transform:translateY(-2px)}
.hero2-cta a:focus-visible{outline:3px solid #E3B45C;outline-offset:3px}
.today{background:var(--leaf);border:1px solid var(--rule);border-radius:22px;padding:clamp(18px,4vw,30px);box-shadow:inset 0 0 0 7px var(--leaf),inset 0 0 0 8px rgba(168,118,30,.28),0 18px 40px -28px rgba(14,19,36,.45)}
.today{grid-template-columns:minmax(0,1fr)}
.today .name{color:var(--gold-text)}
.today .eyebrow{letter-spacing:.06em}
#v-today{grid-template-columns:minmax(0,1fr)}.trio{grid-template-columns:repeat(auto-fit,minmax(min(220px,100%),1fr))}.trio > div{border-radius:16px}
.hero2{padding-inline:14px}.hero2-cta a{padding:0 20px}
@media(max-width:360px){.trio{grid-template-columns:minmax(0,1fr)}}
@media(prefers-reduced-motion:no-preference){.hero2>*{animation:h2rise .8s cubic-bezier(.2,.7,.2,1) both}.hero2>*:nth-child(2){animation-delay:.08s}.hero2>*:nth-child(3){animation-delay:.16s}@keyframes h2rise{from{opacity:0;transform:translateY(12px)}}}
</style>
'''
HERO_FN = '''function heroBlock(){return h('header',{class:'hero2'},h('p',{class:'hero2-ar'},'تجليات الأسماء'),h('p',{class:'hero2-tag'},'نلاحظ آثار أسماء الله الحسنى في تفاصيل أيامنا، ونعيشها.'),h('div',{class:'hero2-cta'},h('a',{href:'#names'},'تصفّح الأسماء'),h('a',{href:'#feel'},'قلبي الآن')));}
function today(){'''
OLD_FILL = "const v=$('#v-today');fill(v,\n    h('div',{class:'today'},"
NEW_FILL = "const v=$('#v-today');fill(v,heroBlock(),\n    h('div',{class:'today'},"
if s.count('function today(){') != 1 or s.count(OLD_FILL) != 1 or s.count('<style>') < 1:
    sys.exit('hero: anchors not found')
s = s.replace('function today(){', HERO_FN, 1).replace(OLD_FILL, NEW_FILL, 1)
# يوضع بعد آخر وسم style ليغلب قواعد الموقع المتساوية في الخصوصية
i = s.rfind('</style>') + len('</style>')
s = s[:i] + '\n' + CSS + s[i:]
p.write_text(s, encoding='utf-8')
print('hero: preview hero + framed day card added')
