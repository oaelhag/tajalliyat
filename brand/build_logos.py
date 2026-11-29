import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from shape import shape

ROOT = pathlib.Path(__file__).parent
AR = pathlib.Path('/home/user/tajalliyat/assets/fonts/reem-kufi-arabic-700-normal.woff2')
EN = pathlib.Path('/home/user/tajalliyat/deploy/fonts/en/cormorant-garamond-latin-700-normal.woff2')
C = dict(navy='#0E1324', gold='#E3B45C', goldink='#8F600F', ivory='#F8F4EA', white='#FFFFFF', black='#000000', ink='#1B2338')
OUT = ROOT / 'logo'; OUT.mkdir(exist_ok=True)

# الرمز: نجمة ثمانية (مربعان متداخلان) ونقطة نور في المركز = «ما يظهر بعد خفاء»
def mark_g(x, y, s, stroke, dot, sw=2.6):
    k = s / 64
    return (f'<g transform="translate({x:.2f} {y:.2f}) scale({k:.4f})"><g fill="none" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="miter">'
            f'<rect x="14" y="14" width="36" height="36"/><rect x="14" y="14" width="36" height="36" transform="rotate(45 32 32)"/></g>'
            f'<circle cx="32" cy="32" r="5.2" fill="{dot}"/></g>')


def svg(w, h, body, title, bg=None):
    r = f'<rect width="{w:.1f}" height="{h:.1f}" fill="{bg}"/>' if bg else ''
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.1f} {h:.1f}" role="img" aria-label="{title}">'
            f'<title>{title}</title>{r}{body}</svg>\n')

VAR = {  # اسم: (لون الرمز، لون النقطة، لون النص، خلفية معاينة)
    'on-dark':  (C['gold'], C['gold'], C['ivory'], C['navy']),
    'on-light': (C['goldink'], C['goldink'], C['navy'], C['ivory']),
    'mono-white': (C['white'], C['white'], C['white'], C['navy']),
    'mono-black': (C['black'], C['black'], C['black'], C['ivory']),
}


def lockup_en(v):
    m, dot, tx, _ = VAR[v]; size = 64; pad = 8
    d, w = shape('Tajalliyat', EN, size, tracking=10)
    mk = 72; gap = 22; base = mk / 2 + size * 0.26
    W = pad * 2 + mk + gap + w; H = mk + pad * 2
    body = mark_g(pad, pad, mk, m, dot) + f'<path transform="translate({pad+mk+gap:.2f} {pad+base:.2f})" d="{d}" fill="{tx}"/>'
    return svg(W, H, body, 'Tajalliyat')


def lockup_ar(v):
    m, dot, tx, _ = VAR[v]; size = 62; pad = 8
    d, w = shape('تجليات الأسماء', AR, size, rtl=True)
    mk = 72; gap = 22; base = mk / 2 + size * 0.30
    W = pad * 2 + mk + gap + w; H = mk + pad * 2
    # RTL: النص يمين والرمز يسار؟ نضع الرمز على اليمين كما تُقرأ العربية
    body = f'<path transform="translate({pad:.2f} {pad+base:.2f})" d="{d}" fill="{tx}"/>' + mark_g(pad + w + gap, pad, mk, m, dot)
    return svg(W, H, body, 'تجليات الأسماء')


def stacked(v):
    m, dot, tx, _ = VAR[v]
    da, wa = shape('تجليات الأسماء', AR, 110, rtl=True)
    de, we = shape('TAJALLIYAT', EN, 34, tracking=230)
    we -= 0  # التتبّع يضيف مسافة بعد آخر حرف؛ نطرحه لضبط التوسيط
    we -= 34 * 0.23
    W = max(wa, we) + 120; mk = 108
    cx = W / 2; y = 30
    body = mark_g(cx - mk / 2, y, mk, m, dot)
    y += mk + 34 + 110 * 0.62
    body += f'<path transform="translate({cx - wa/2:.2f} {y:.2f})" d="{da}" fill="{tx}"/>'
    y += 66
    body += f'<path transform="translate({cx - we/2:.2f} {y:.2f})" d="{de}" fill="{m if v!="on-light" else C["goldink"]}"/>'
    return svg(W, y + 34, body, 'تجليات الأسماء — Tajalliyat')


def mark_only(v):
    m, dot, _, _ = VAR[v]
    return svg(64, 64, mark_g(0, 0, 64, m, dot), 'Tajalliyat mark')


def app_icon(maskable=False):
    # الأيقونة: خلفية كحلية + الرمز؛ النسخة القابلة للقناع تترك هامشاً آمناً أكبر
    s = 30 if maskable else 40
    r = 0 if maskable else 14
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="{r}" fill="{C["navy"]}"/>'
            + mark_g(32 - s / 2, 32 - s / 2, s, C['gold'], C['gold'], sw=2.8) + '</svg>\n')


files = {}
for v in VAR:
    files[f'tajalliyat-mark-{v}.svg'] = mark_only(v)
    files[f'tajalliyat-en-{v}.svg'] = lockup_en(v)
    files[f'tajalliyat-ar-{v}.svg'] = lockup_ar(v)
    files[f'tajalliyat-stacked-{v}.svg'] = stacked(v)
files['app-icon.svg'] = app_icon(); files['app-icon-maskable.svg'] = app_icon(True)
for n, t in files.items(): (OUT / n).write_text(t, encoding='utf-8')
print(len(files), 'logo files')
