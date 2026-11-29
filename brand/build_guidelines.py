import base64, pathlib, re, html as H
R = pathlib.Path(__file__).parent
b64 = lambda p: base64.b64encode(p.read_bytes()).decode()
FA, FE = R.parent / 'assets/fonts', R.parent / 'deploy/fonts/en'
faces = [('Reem Kufi', FA / 'reem-kufi-arabic-700-normal.woff2', 700, 'normal'), ('IBM Plex Sans Arabic', FA / 'ibm-plex-sans-arabic-arabic-400-normal.woff2', 400, 'normal'),
         ('IBM Plex Sans Arabic', FA / 'ibm-plex-sans-arabic-arabic-600-normal.woff2', 600, 'normal'), ('Amiri Quran', FA / 'amiri-quran-arabic-400-normal.woff2', 400, 'normal'),
         ('Cormorant Garamond', FE / 'cormorant-garamond-latin-600-normal.woff2', 600, 'normal'), ('Cormorant Garamond', FE / 'cormorant-garamond-latin-700-normal.woff2', 700, 'normal'),
         ('Cormorant Garamond', FE / 'cormorant-garamond-latin-500-italic.woff2', 500, 'italic'), ('Inter', FE / 'inter-latin-400-normal.woff2', 400, 'normal'), ('Inter', FE / 'inter-latin-600-normal.woff2', 600, 'normal')]
fontcss = ''.join(f'@font-face{{font-family:"{n}";src:url(data:font/woff2;base64,{b64(p)}) format("woff2");font-weight:{w};font-style:{s};font-display:swap}}' for n, p, w, s in faces)
img = lambda f: 'data:image/svg+xml;base64,' + b64(R / f)
tokens = (R / 'tokens.css').read_text()

def lum(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    c = [x / 12.92 if x <= .03928 else ((x + .055) / 1.055) ** 2.4 for x in c]
    return .2126 * c[0] + .7152 * c[1] + .0722 * c[2]
def cr(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True); return (la + .05) / (lb + .05)
def grade(r): return 'AAA' if r >= 7 else 'AA' if r >= 4.5 else 'AA كبير' if r >= 3 else 'غير كافٍ'

COLORS = [('Navy', 'كحلي الليل', '#0E1324', 'الخلفية الأساسية للرأس والمحتوى الداكن'), ('Gold', 'ذهبي', '#E3B45C', 'الشعار والأزرار والتمييز على الداكن'),
          ('Gold Ink', 'ذهبي الحبر', '#8F600F', 'نص وروابط ذهبية على الفاتح'), ('Gold Soft', 'ذهبي ناعم', '#F1D79B', 'جمل تعريفية على الداكن'),
          ('Ivory', 'عاجي', '#F8F4EA', 'نص على الداكن، وخلفية الصفحات الإنجليزية'), ('Paper', 'ورقي', '#F1F2F5', 'خلفية التطبيق العربي الفاتح'),
          ('Ink', 'حبر', '#1B2338', 'النص الأساسي على الفاتح'), ('Muted', 'رمادي هادئ', '#566079', 'نص ثانوي'),
          ('Lapis', 'لازورد', '#2D4A8A', 'روابط وعناصر تفاعلية ثانوية'), ('Sage', 'مريمية', '#2F7A55', 'نجاح / تم'), ('Rose', 'وردي ترابي', '#9A3B33', 'خطأ / تنبيه')]
sw = ''
for en, ar, hx, use in COLORS:
    on = '#0E1324' if cr(hx, '#0E1324') > cr(hx, '#FFFFFF') else '#FFFFFF'
    sw += (f'<div class="sw"><div class="chip" style="background:{hx};color:{on}"><b>{en}</b><span>{hx}</span></div><div class="swi"><b>{ar}</b><p>{use}</p>'
           f'<small>على الكحلي {cr(hx, "#0E1324"):.1f}:1 ({grade(cr(hx, "#0E1324"))}) · على الأبيض {cr(hx, "#FFFFFF"):.1f}:1 ({grade(cr(hx, "#FFFFFF"))})</small></div></div>')

def srcdoc(lang):
    t = (R / f'email/template-{lang}.html').read_text(encoding='utf-8')
    t = t.replace(f'https://tajalliyat.com/brand/email/header-{lang}.png', 'data:image/png;base64,' + b64(R / f'email/header-{lang}.png'))
    t = t.replace('{{preheader}}', '').replace('{{title}}', 'Title' if lang == 'en' else 'عنوان الرسالة').replace('{{body}}', 'Message text.' if lang == 'en' else 'نص الرسالة.').replace('{{button}}', 'Open the link' if lang == 'en' else 'افتح الرابط').replace('{{link}}', '#').replace('{{unsubscribe}}', '#')
    return H.escape(t, quote=True)

icons = re.findall(r'<symbol id="i-([\w-]+)"[^>]*>(.*?)</symbol>', (R / 'icons/sprite.svg').read_text(), re.S)
ig = ''.join(f'<figure><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">{b}</svg><figcaption>{n}</figcaption></figure>' for n, b in icons)

html = f'''<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>دليل الهوية البصرية — تجليات</title>
<style>{fontcss}{tokens}
*{{box-sizing:border-box}}body{{margin:0;background:var(--tj-paper);color:var(--tj-ink);font:400 18px/1.9 var(--tj-font-ar-body);-webkit-font-smoothing:antialiased}}
.wrap{{max-width:1040px;margin:0 auto;padding:0 20px}}h1,h2,h3{{font-family:var(--tj-font-ar-body);font-weight:600;line-height:1.3;margin:0}}
header.cover{{background:radial-gradient(120% 100% at 50% 0%,#26346A 0%,#0E1324 66%);color:var(--tj-ivory);text-align:center;padding:64px 0 72px}}
header.cover img{{width:min(480px,86%)}}header.cover p{{font-family:var(--tj-font-en-display);font-style:italic;font-size:26px;color:var(--tj-gold-soft);margin:18px 0 0}}
section{{padding:56px 0;border-bottom:1px solid var(--tj-line)}}section h2{{font-size:34px;margin-bottom:6px}}.num{{font:600 14px Inter;letter-spacing:.2em;color:var(--tj-gold-ink)}}
.lead{{color:var(--tj-muted);max-width:44em}}.grid{{display:grid;gap:16px;grid-template-columns:repeat(auto-fit,minmax(min(100%,280px),1fr));margin-top:24px}}
.card{{background:var(--tj-white);border:1px solid var(--tj-line);border-radius:var(--tj-r-lg);padding:22px;box-shadow:var(--tj-shadow)}}.card h3{{font-size:21px;margin-bottom:6px}}.card p{{margin:6px 0;color:var(--tj-muted);font-size:16px;line-height:1.8}}
.dark{{background:var(--tj-navy);color:var(--tj-ivory);border-radius:var(--tj-r-lg);padding:28px;display:grid;place-items:center}}.light{{background:#F8F4EA;border-radius:var(--tj-r-lg);padding:28px;display:grid;place-items:center;border:1px solid var(--tj-line)}}
.dark img,.light img{{max-width:100%}}
.sw{{background:var(--tj-white);border:1px solid var(--tj-line);border-radius:var(--tj-r-md);overflow:hidden}}.chip{{height:88px;padding:12px 16px;display:flex;justify-content:space-between;align-items:flex-end;font:600 15px Inter}}.chip span{{font-weight:400;direction:ltr}}
.swi{{padding:12px 16px}}.swi p{{margin:0;font-size:15px;color:var(--tj-muted);line-height:1.7}}.swi small{{display:block;margin-top:6px;font:400 12px/1.5 Inter;color:var(--tj-muted);direction:rtl;text-align:right}}
.ratio{{display:flex;height:34px;border-radius:999px;overflow:hidden;margin-top:18px;font:600 13px Inter;color:#fff}}.ratio div{{display:grid;place-items:center}}
.icons{{display:grid;grid-template-columns:repeat(auto-fill,minmax(110px,1fr));gap:12px;margin-top:24px}}.icons figure{{margin:0;background:var(--tj-white);border:1px solid var(--tj-line);border-radius:var(--tj-r-md);padding:16px 8px 10px;text-align:center;color:var(--tj-gold-ink)}}.icons svg{{width:36px;height:36px}}.icons figcaption{{font:400 12px Inter;color:var(--tj-muted);margin-top:8px;direction:ltr}}
.pat{{height:190px;border-radius:var(--tj-r-lg);border:1px solid var(--tj-line)}}.spec-en{{font-family:var(--tj-font-en-display);font-weight:700;font-size:56px;line-height:1.1;direction:ltr;text-align:left}}.spec-ar{{font-family:var(--tj-font-ar-display);font-weight:700;font-size:58px;line-height:1.4}}
.btn{{min-height:48px;display:inline-flex;align-items:center;padding:0 28px;border-radius:999px;font:600 17px var(--tj-font-ar-body);text-decoration:none;border:1.5px solid transparent;margin:4px}}.b1{{background:var(--tj-gold);color:var(--tj-navy);box-shadow:var(--tj-shadow-gold)}}.b2{{border-color:var(--tj-navy);color:var(--tj-navy)}}.b3{{background:var(--tj-navy);color:var(--tj-ivory)}}
ul.rules{{padding-inline-start:22px}}ul.rules li{{margin:8px 0}}.dont{{color:var(--tj-rose)}}.do{{color:var(--tj-sage)}}
.clear{{position:relative;display:inline-block;max-width:100%;padding:clamp(14px,4vw,36px);border:1.5px dashed var(--tj-gold);border-radius:12px}}.clear img{{display:block;width:min(260px,100%)}}
code{{font:13px/1.6 ui-monospace,Menlo,monospace;background:var(--tj-gold-wash);color:#3b2a06;padding:2px 6px;border-radius:6px;direction:ltr;unicode-bidi:embed}}
</style></head><body>
<header class="cover"><div class="wrap"><img src="{img('logo/tajalliyat-stacked-on-dark.svg')}" alt="تجليات الأسماء — Tajalliyat"><p>Brand Guidelines · دليل الهوية البصرية — الإصدار 1.0</p></div></header>
<div class="wrap">

<section><span class="num">01 — الفكرة</span><h2>من نحن بصرياً</h2>
<p class="lead">«تجليات» هي ما يظهر بعد خفاء: آثار أسماء الله الحسنى التي نلاحظها في تفاصيل أيامنا. لذلك هويتنا <b>هادئة لا صاخبة</b>، <b>دافئة لا مزخرفة</b>، <b>موثوقة لا متكلّفة</b>. نُظهر ولا نزعم، ونقترح ولا نفتي.</p>
<div class="grid"><div class="card"><h3>الرمز</h3><p>نجمة ثمانية من مربعين متداخلين، وفي قلبها نقطة نور: المعنى الذي يظهر في المركز. هي الزخرفة الهندسية التقليدية نفسها، مبسّطة لتُرى بوضوح بحجم 16 بكسل.</p></div>
<div class="card"><h3>الشخصية</h3><p>معلّم هادئ لا واعظ؛ صديق يلفت انتباهك إلى لحظة في يومك. جمل قصيرة، وأفعال بسيطة، ومساحات بيضاء.</p></div>
<div class="card"><h3>المبدأ</h3><p>كل شيء يتحمّل التصغير على جوال صغير، ويعمل بالعربية والإنجليزية بالجودة نفسها، وبالوضعين الفاتح والداكن.</p></div></div></section>

<section><span class="num">02 — الشعار</span><h2>الشعار ونسخه</h2>
<p class="lead">أربع تركيبات لكل حاجة، وأربعة ألوان. الحروف في ملفات SVG محوّلة إلى مسارات، فلا يتغيّر شكلها على أي جهاز.</p>
<div class="grid"><div class="dark"><img src="{img('logo/tajalliyat-stacked-on-dark.svg')}" alt=""></div><div class="light"><img src="{img('logo/tajalliyat-stacked-on-light.svg')}" alt=""></div>
<div class="dark"><img src="{img('logo/tajalliyat-ar-on-dark.svg')}" alt="" width="360"></div><div class="light"><img src="{img('logo/tajalliyat-ar-on-light.svg')}" alt="" width="360"></div>
<div class="dark"><img src="{img('logo/tajalliyat-en-on-dark.svg')}" alt="" width="360"></div><div class="light"><img src="{img('logo/tajalliyat-en-on-light.svg')}" alt="" width="360"></div></div>
<div class="grid"><div class="card"><h3>متى أستعمل أي نسخة</h3><ul class="rules"><li><b>المتراصّة</b> (stacked): الغلاف، صور المشاركة، الصفحات الأولى.</li><li><b>الأفقية</b> العربية أو الإنجليزية: رأس الموقع والبريد حسب لغة الصفحة.</li><li><b>الرمز وحده</b>: الأيقونات الصغيرة، صورة الحساب، المفضّلة.</li><li><b>أحادية اللون</b>: الطباعة، الختم، الخلفيات المصوّرة.</li></ul></div>
<div class="card"><h3>المساحة الآمنة والحجم</h3><div class="clear"><img src="{img('logo/tajalliyat-en-on-light.svg')}" alt=""></div><p>اترك حول الشعار مساحة لا تقل عن ارتفاع <b>النقطة المركزية ×4</b> (تقريباً نصف ارتفاع الرمز). أصغر عرض: الأفقي 120px، الرمز وحده 16px، المتراصّ 160px.</p></div>
<div class="card"><h3>ممنوعات</h3><ul class="rules dont"><li>لا تمدّ الشعار ولا تدوّره ولا تضف ظلاً.</li><li>لا ألوان غير المعتمدة، ولا ذهبي على أبيض (استعمل «ذهبي الحبر»).</li><li>لا تترجم الشعار: العربي للعربي، واللاتيني للإنجليزي، والمتراصّ ثنائي اللغة.</li><li>لا شعار فوق صورة مزدحمة؛ استعمل خلفية كحلية أو طبقة تعتيم.</li></ul></div></div></section>

<section><span class="num">03 — الألوان</span><h2>اللوحة اللونية</h2>
<p class="lead">كحلي وذهبي وعاجي: ليل وضوء وورق. نسب الاستعمال: ٦٠٪ كحلي/عاجي (مساحات)، ٣٠٪ حبر/رمادي (نص)، ١٠٪ ذهبي (تمييز فقط). القيم محسوبة آلياً مع نسب التباين (WCAG).</p>
<div class="ratio"><div style="flex:60;background:#0E1324">٦٠٪ مساحات</div><div style="flex:30;background:#566079">٣٠٪ نص</div><div style="flex:10;background:#E3B45C;color:#0E1324">١٠٪</div></div>
<div class="grid">{sw}</div></section>

<section><span class="num">04 — الخطوط</span><h2>الخطوط</h2>
<p class="lead">أربعة خطوط بترخيص مفتوح (OFL) وكلها مستضافة محلياً. عنوان بخط عرض، ونص بخط مقروء، والآيات بخط المصحف.</p>
<div class="grid"><div class="card"><h3>الإنجليزية — العناوين: Cormorant Garamond</h3><div class="spec-en">Tajalliyat</div><p>أوزان 500/600/700 + مائل 500 للجمل التعريفية. عناوين كبيرة فقط (≥ 24px).</p></div>
<div class="card"><h3>الإنجليزية — النص: Inter</h3><p style="font:400 20px/1.7 Inter;direction:ltr;text-align:left;color:var(--tj-ink)">A quiet website for getting to know Allah’s Beautiful Names.</p><p>أوزان 400/500/600، حجم النص 16–18px، ارتفاع السطر 1.7.</p></div>
<div class="card"><h3>العربية — العناوين: Reem Kufi</h3><div class="spec-ar">تجليات الأسماء</div><p>للاسم والعناوين الكبيرة وجمل الشعار فقط. لا تُستعمل لفقرات.</p></div>
<div class="card"><h3>العربية — النص: IBM Plex Sans Arabic</h3><p style="font:400 20px/1.9 var(--tj-font-ar-body)">موقع هادئ للتعرّف على أسماء الله الحسنى ومعانيها.</p><p>400 و600، النص 18px، ارتفاع السطر 1.9.</p></div>
<div class="card"><h3>الآيات: Amiri Quran</h3><p style="font:400 28px/2.2 var(--tj-font-quran)">وَلِلَّهِ ٱلْأَسْمَآءُ ٱلْحُسْنَىٰ فَٱدْعُوهُ بِهَا</p><p>تُنقل الآيات حرفياً من المصحف، بلا تعديل في الشكل أو الترتيب.</p></div>
<div class="card"><h3>قواعد</h3><ul class="rules"><li>عنوانان في الصفحة كحدّ أقصى بحجم العرض.</li><li>لا نص أقل من 15px، ولا نص ملون بذهبي على أبيض.</li><li>الأرقام: هندية (٠١٢) في العربية وغربية (0 1 2) في الإنجليزية.</li></ul></div></div></section>

<section><span class="num">05 — الأيقونات</span><h2>الأيقونات</h2>
<p class="lead">{len(icons)} أيقونة خطّية بشبكة 24×24 وسُمك 1.6 وأطراف مستديرة، تأخذ لون النص (<code>currentColor</code>). تُستعمل من <code>brand/icons/sprite.svg</code> أو كملفات منفصلة. لا تضف أيقونات خارجية بأسلوب مختلف.</p>
<div class="icons">{ig}</div></section>

<section><span class="num">06 — الأنماط والخلفيات</span><h2>الأنماط والخلفيات</h2>
<p class="lead">النمط الأساسي بلاطة «النجمة الثمانية» التي تتكرر فتتصل خطوطها. تُستعمل بشفافية منخفضة وتُخفى أطرافها بقناع دائري كي لا تنافس النص.</p>
<div class="grid"><div class="pat" style="background:#0E1324 url({img('patterns/khatam-tile-gold-on-dark.svg')})"></div><div class="pat" style="background:#F8F4EA url({img('patterns/khatam-tile-gold-on-light.svg')})"></div><div class="pat" style="background:url({img('patterns/radiance-bg.svg')}) center/cover"></div></div>
<p style="text-align:center;margin-top:24px"><img src="{img('patterns/divider-ornament.svg')}" width="320" alt=""></p></section>

<section><span class="num">07 — المكوّنات</span><h2>الأزرار والبطاقات</h2>
<div class="card" style="margin-top:20px"><a class="btn b1" href="#">زر رئيسي</a><a class="btn b2" href="#">زر ثانوي</a><a class="btn b3" href="#">زر على فاتح</a>
<p>ارتفاع الزر 48px (حدّ أدنى 44px للمس). زر رئيسي واحد في كل شاشة. زوايا البطاقات 22px، وللأزرار والشرائح حدّ كامل.</p></div></section>

<section><span class="num">08 — ثنائية اللغة</span><h2>العربية والإنجليزية معاً</h2>
<ul class="rules"><li><b>الاتجاه:</b> العربية RTL والإنجليزية LTR، والواجهة كلها تنعكس (لا نعكس الصور ولا الشعار).</li><li><b>الاسم:</b> لا يترجم «تجليات الأسماء» ولا يُوصف؛ يكتب <b>Tajalliyat</b> دائماً بالإنجليزية.</li><li><b>أسماء الله:</b> بالعربية أولاً ثم النقل الحرفي (Ar-Raḥmān) ثم المعنى؛ النص الإنجليزي لا يسبق العربي في البطاقات.</li><li><b>روابط التبديل:</b> زر «English» / «العربية» في أعلى كل صفحة، وعلامات hreflang.</li><li><b>مبدأ المصدر الواحد:</b> الأرقام والتعريفات تُكتب في ملف واحد وتُحسب آلياً (انظر <code>deploy/gen_en.py</code>).</li></ul></section>

<section><span class="num">09 — الصوت واللغة</span><h2>الصوت والنبرة</h2>
<div class="grid"><div class="card"><h3 class="do">نقول</h3><ul class="rules"><li>«نلاحظ آثار أسماء الله الحسنى في أيامنا».</li><li>Manifestations <i>of the Names</i>.</li><li>جمل قصيرة، فعل واحد في كل جملة.</li></ul></div>
<div class="card"><h3 class="dont">لا نقول</h3><ul class="rules"><li>«تجلّي الله» أو «تجلّي الذات» (ممنوعتان آلياً).</li><li>Manifestation of Allah / God.</li><li>وعوداً أو فتاوى أو لغة تخويف.</li></ul></div>
<div class="card"><h3>إخلاء المسؤولية</h3><p>«المحتوى تعليمي للتأمل والتعلّم وليس مرجعاً دينياً.» يظهر في تذييل الصفحات والبريد المهم.</p></div></div></section>

<section><span class="num">10 — البريد</span><h2>رسائل البريد</h2>
<p class="lead">قالبان جاهزان (<code>brand/email/template-ar.html</code> و<code>template-en.html</code>): رأس كحلي بالشعار، بطاقة بيضاء، زر ذهبي واحد، تذييل مع «إلغاء الاشتراك». مبنيان بجداول وأنماط مضمّنة ليعملا في Gmail وOutlook وApple Mail، ويدعمان الوضع الداكن. الخطوط تسقط تلقائياً إلى Georgia/Tahoma حيث لا تُحمَّل.</p>
<div class="grid"><div class="card"><iframe title="email-en" srcdoc="{srcdoc('en')}" style="width:100%;height:520px;border:0;border-radius:12px;background:#F1F2F5"></iframe></div><div class="card"><iframe title="email-ar" srcdoc="{srcdoc('ar')}" style="width:100%;height:520px;border:0;border-radius:12px;background:#F1F2F5"></iframe></div></div></section>

<section><span class="num">11 — الصور</span><h2>اتجاه الصور والخلفيات</h2>
<ul class="rules"><li><b>نقترح:</b> هندسة إسلامية، ضوء ناعم، نسيج حجر وورق وخشب، سماء الفجر والغروب، مياه وأفق. لا وجوه ولا أشخاص ولا ذوات أرواح (احتراماً لجمهور واسع، ويمكن مراجعته).</li><li><b>اللوحة:</b> كحلي عميق مع لمسة ذهبية دافئة؛ لا ألوان نيون ولا تدرجات صاخبة.</li><li><b>نص على صورة:</b> دائماً فوق طبقة كحلية بشفافية ٥٥٪ على الأقل.</li><li>التوليد بالذكاء الاصطناعي: استعمل البرومبتات الجاهزة في <code>brand/PROMPTS.md</code>.</li></ul></section>

<section style="border:0"><span class="num">12 — الملفات</span><h2>ما في المجلد <code>brand/</code></h2>
<ul class="rules"><li><code>tokens.css</code> و<code>tokens.json</code>: الألوان والخطوط والمسافات (المصدر الوحيد).</li><li><code>logo/</code>: 18 ملف SVG + أيقونة التطبيق + PNG. <code>icons/</code>: {len(icons)} أيقونة + sprite. <code>patterns/</code>: أنماط وخلفية وفاصل.</li><li><code>social/</code>: صورة مشاركة عربي/إنجليزي، صورة حساب، غلاف 1500×500. <code>email/</code>: قالبان + رأسان.</li><li>إعادة التوليد: <code>python3 build_logos.py && python3 build_icons.py && python3 build_patterns.py && python3 build_email.py && node render.js</code></li></ul></section>
</div></body></html>'''
(R / 'GUIDELINES.html').write_text(html, encoding='utf-8')
print(len(html) // 1024, 'KB')
