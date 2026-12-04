#!/usr/bin/env python3
"""تجربة: خلفية كريمية (#F8F4EA) في الوضع النهاري بدل الرمادي الفاتح، مثل الصفحة الإنجليزية. علم CREAM=1 (معاينة فقط).
لا يمسّ الوضع الليلي. الاستعمال: cream.py <مجلد-الإخراج>"""
import sys, pathlib

OUT = pathlib.Path(sys.argv[1])
# الخلفية والخطوط
SWAP = [('#F1F2F5', '#F8F4EA'),      # الخلفية
        ('#D9DCE5', '#E4DCC8'),      # خطوط التطبيق
        ('#d9dce4', '#E4DCC8')]      # خطوط الصفحات الثابتة
# صناديق وبطاقات وأزرار: ألوان دافئة تناسب الكريمي، مع حفظ تباين النص (WCAG AA ≥ 4.5)
SWAP += [('--leaf:#FFFFFF', '--leaf:#FFFDF7'),               # البطاقات: أبيض دافئ
         ('--lapis-soft:#E3E8F4', '--lapis-soft:#E8E9F2'),   # بطاقة لازوردية أقل برودة
         ('--gold-soft:#F5EAD3', '--gold-soft:#F4E7C8'),     # كانت قريبة جداً من الكريمي فتختفي
         ('--rose-soft:#F6E3E1', '--rose-soft:#F6E3DD'),
         ('--sage-soft:#E2EFE6', '--sage-soft:#E5ECDE'),
         ('--gold-text:#8F600F', '--gold-text:#80560C'),     # نص ذهبي أغمق قليلاً على الخلفيات الدافئة
         ('--ink-soft:#4A5470', '--ink-soft:#474D66'),
         ('--done:#2F7A55', '--done:#2A7350'),
         ('--card:#fff', '--card:#FFFDF7'),                  # الصفحات الثابتة
         ('--gt:#8F600F', '--gt:#80560C')]
files = [OUT / 'index.html', OUT / 'athar.html', OUT / 'guide.html'] + sorted((OUT / 'feel').rglob('*.html')) + sorted((OUT / 'n').rglob('*.html'))
# عناصر خلفيتها var(--paper) فتختفي على الكريمي (أزرار المشاعر، الوسوم، حقل الكتابة، قائمة المشاركة): نرفعها للأبيض الدافئ وبحدّ أوضح
L = ':root[data-theme="light"] '   # التطبيق يضبط data-theme دائماً عند التحميل؛ الوضع الليلي لا يُمسّ
EXTRA = ('<style id="cream-css">'
         + L + '.fchip,' + L + '.chip,' + L + '.bname .tag{background:var(--leaf);border-color:#D8CDB2}'
         + L + '.fchip[aria-current="page"],' + L + '.chip[aria-pressed="true"]{background:var(--ink);border-color:var(--ink);color:var(--paper)}'
         + L + 'textarea{background:var(--leaf);border-color:#D8CDB2}'
         + L + '.shwrap .shmenu{background:var(--leaf);border-color:#D8CDB2;box-shadow:0 10px 26px -14px rgba(27,35,56,.35)}'
         '</style>')
n = 0
for p in files:
    if not p.exists():
        continue
    s = p.read_text(encoding='utf-8'); o = s
    for a, b in SWAP:
        s = s.replace(a, b)
    if p.name == 'index.html' and p.parent == OUT and 'id="cream-css"' not in s:
        i = s.rfind('</style>') + len('</style>'); s = s[:i] + '\n' + EXTRA + s[i:]
    if s != o:
        p.write_text(s, encoding='utf-8'); n += 1
print(f'cream: {n} pages (light mode background #F8F4EA)')
