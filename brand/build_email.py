import pathlib
OUT = pathlib.Path(__file__).parent / 'email'
BASE = 'https://tajalliyat.com/brand'
def tpl(lang):
    ar = lang == 'ar'
    d = 'rtl' if ar else 'ltr'; al = 'right' if ar else 'left'
    ff = "Tahoma,'Segoe UI',Arial,sans-serif" if ar else "Inter,'Segoe UI',Helvetica,Arial,sans-serif"
    hf = "'Reem Kufi',Tahoma,serif" if ar else "'Cormorant Garamond',Georgia,'Times New Roman',serif"
    T = {'title': ('عنوان الرسالة' if ar else 'Message title'), 'body': ('نص الرسالة هنا. جمل قصيرة وهادئة.' if ar else 'Message text goes here. Short, calm sentences.'),
         'btn': ('افتح الرابط' if ar else 'Open the link'), 'ign': ('إن لم تطلب هذه الرسالة فتجاهلها ولن يحدث شيء.' if ar else 'If you did not ask for this message, simply ignore it and nothing will happen.'),
         'foot': ('تجليات الأسماء — مشروع مجاني غير تجاري' if ar else 'Tajalliyat — a free, non-commercial project'), 'unsub': ('إلغاء الاشتراك' if ar else 'Unsubscribe'),
         'greet': ('السلام عليكم،' if ar else 'Peace be upon you,'), 'alt': ('تجليات الأسماء' if ar else 'Tajalliyat')}
    return f'''<!doctype html>
<html lang="{lang}" dir="{d}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="color-scheme" content="light dark"><meta name="supported-color-schemes" content="light dark">
<title>{T['alt']}</title>
<style>@media(prefers-color-scheme:dark){{.bg{{background:#0E1324!important}}.card{{background:#161D33!important}}.tx{{color:#EDE8DC!important}}.mu{{color:#AEB4C8!important}}}}@media(max-width:620px){{.wrap{{width:100%!important}}.pad{{padding:24px 20px!important}}}}</style></head>
<body class="bg" style="margin:0;padding:0;background:#F1F2F5">
<!-- نص المعاينة المخفي في صندوق الوارد -->
<div style="display:none;max-height:0;overflow:hidden;opacity:0">{{{{preheader}}}}</div>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#F1F2F5" class="bg"><tr><td align="center" style="padding:24px 12px">
<table role="presentation" class="wrap" width="600" cellpadding="0" cellspacing="0" style="width:600px;max-width:100%;border-radius:20px;overflow:hidden">
<tr><td style="background:#0E1324"><img src="{BASE}/email/header-{lang}.png" width="600" alt="{T['alt']}" style="display:block;width:100%;max-width:600px;height:auto;border:0"></td></tr>
<tr><td class="card pad" style="background:#FFFFFF;padding:36px 40px;direction:{d};text-align:{al};font-family:{ff};font-size:17px;line-height:1.8;color:#1B2338">
<p class="tx" style="margin:0 0 6px;color:#8F600F;font-size:14px;letter-spacing:.04em">{T['greet']}</p>
<h1 class="tx" style="margin:0 0 14px;font-family:{hf};font-size:30px;line-height:1.25;font-weight:700;color:#1B2338">{{{{title}}}}</h1>
<p class="tx" style="margin:0 0 22px;color:#1B2338">{{{{body}}}}</p>
<table role="presentation" cellpadding="0" cellspacing="0"><tr><td style="border-radius:999px;background:#E3B45C"><a href="{{{{link}}}}" style="display:inline-block;padding:14px 30px;font-family:{ff};font-size:17px;font-weight:600;color:#0E1324;text-decoration:none;border-radius:999px">{{{{button}}}}</a></td></tr></table>
<p class="mu" style="margin:22px 0 0;font-size:14px;color:#566079">{T['ign']}</p></td></tr>
<tr><td style="background:#0A0F1E;padding:22px 32px;direction:{d};text-align:center;font-family:{ff};font-size:13px;line-height:1.7;color:#AEB4C8">{T['foot']}<br><a href="{{{{unsubscribe}}}}" style="color:#E3B45C">{T['unsub']}</a></td></tr>
</table></td></tr></table></body></html>
'''
for l in ('en', 'ar'):
    (OUT / f'template-{l}.html').write_text(tpl(l), encoding='utf-8')
print('email ok')
