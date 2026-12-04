#!/usr/bin/env python3
"""تجربة: خلفية كريمية (#F8F4EA) في الوضع النهاري بدل الرمادي الفاتح، مثل الصفحة الإنجليزية. علم CREAM=1 (معاينة فقط).
لا يمسّ الوضع الليلي. الاستعمال: cream.py <مجلد-الإخراج>"""
import sys, pathlib

OUT = pathlib.Path(sys.argv[1])
SWAP = [('#F1F2F5', '#F8F4EA'),      # الخلفية
        ('#D9DCE5', '#E4DCC8'),      # خطوط التطبيق
        ('#d9dce4', '#E4DCC8')]      # خطوط الصفحات الثابتة
files = [OUT / 'index.html', OUT / 'athar.html', OUT / 'guide.html'] + sorted((OUT / 'feel').rglob('*.html')) + sorted((OUT / 'n').rglob('*.html'))
n = 0
for p in files:
    if not p.exists():
        continue
    s = p.read_text(encoding='utf-8'); o = s
    for a, b in SWAP:
        s = s.replace(a, b)
    if s != o:
        p.write_text(s, encoding='utf-8'); n += 1
print(f'cream: {n} pages (light mode background #F8F4EA)')
