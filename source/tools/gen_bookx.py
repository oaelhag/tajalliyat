#!/usr/bin/env python3
"""يستخرج من كتب الشاب والأب والأم (source/books/book_*.md) ما تحتاجه صفحة «قلبي الآن»:
لكل اسم في كل كتاب: الفصل، «موقف»، مشاهد «من الواقع»، «السؤال». ويقرأ ربط الحالات بالفصول من
source/books/feeling_situations.json، ثم يكتب bookx.js في جذر الموقع.

الاستعمال: python3 -I source/tools/gen_bookx.py            (يكتب bookx.js)
           python3 -I source/tools/gen_bookx.py --check    (يتحقق دون كتابة)
لا نص يُكتب يدويًا: كل ما يظهر في الموقع مأخوذ حرفيًا من نصوص الكتب المعتمدة.
"""
import json, re, sys, pathlib

ROOT = pathlib.Path(__file__).resolve().parents[2]
BOOKS = {'youth': 'book_youth.md', 'father': 'book_father.md', 'mother': 'book_mother.md'}
AR = str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789')
problems = []


def parse(book):
    lines = (ROOT / 'source/books' / BOOKS[book]).read_text(encoding='utf-8').split('\n')
    ch_no, ch_title = 0, ''
    chapters, names = {}, {}
    i = 0
    while i < len(lines):
        ln = lines[i]
        m = re.match(r'^# الفصل ([\d٠-٩]+): (.+)$', ln)
        if m:
            ch_no = int(m.group(1).translate(AR)); ch_title = m.group(2).strip(); chapters[ch_no] = ch_title
        if ln.startswith('## ') and ch_no:
            j = i + 1
            while j < len(lines) and not lines[j].strip():
                j += 1
            if j < len(lines) and lines[j].startswith('**موقف:**'):
                k = j + 1
                while k < len(lines) and not lines[k].startswith('## ') and not lines[k].startswith('# '):
                    k += 1
                names_block = lines[i:k]
                rec = {'c': ch_no, 'n': ln[3:].strip()}
                rec['m'] = lines[j].replace('**موقف:**', '').strip()
                scenes = []
                for bl in names_block:
                    sm = re.match(r'^- \*\*(.+?):\*\* (.+?) ← \*\*الاسم هنا:\*\* (.+)$', bl)
                    if sm:
                        scenes.append([sm.group(1).strip(), sm.group(2).strip(), sm.group(3).strip()])
                rec['s'] = scenes
                for bl in names_block:
                    if bl.startswith('**السؤال:**'):
                        rec['q'] = bl.replace('**السؤال:**', '').strip()
                    fm = re.match(r'^\*\*في الموقع:\*\*(.*)`n/([a-z]+)/`', bl)
                    if fm:
                        rec['id'] = fm.group(2)
                        body = fm.group(1).replace('يناسب من يشعر بـ:', '').strip().rstrip('.').strip()
                        body = re.sub(r'\s*وصفحة الاسم:?\s*$', '', body).strip().rstrip('.').strip()
                        rec['f'] = [x.strip() for x in body.split('،') if x.strip()]
                if 'id' not in rec:
                    problems.append(f'{book}: لا معرّف للاسم «{rec["n"]}»')
                elif not rec['m'] or len(rec['s']) < 3 or 'q' not in rec:
                    problems.append(f'{book}: نقص في «{rec["n"]}» (موقف/مشاهد/سؤال)')
                else:
                    names[rec['id']] = rec
                i = k
                continue
        i += 1
    return chapters, names


def main():
    out = {'ch': {}, 'n': {}}
    for b in BOOKS:
        chapters, names = parse(b)
        if len(names) != 42:
            problems.append(f'{b}: وُجد {len(names)} اسمًا بدل 42')
        out['ch'][b] = {str(k): v for k, v in chapters.items()}
        out['n'][b] = {id_: {'c': r['c'], 'm': r['m'], 's': r['s'], 'q': r['q'], 'f': r['f']} for id_, r in names.items()}
    mp = json.loads((ROOT / 'source/books/feeling_situations.json').read_text(encoding='utf-8'))
    for fid, d in mp.items():
        for b, nums in d.items():
            for n in nums:
                if str(n) not in out['ch'][b]:
                    problems.append(f'feeling_situations: {fid}/{b}: لا فصل {n}')
    out['map'] = mp
    if problems:
        print('\n'.join(problems)); sys.exit(1)
    js = 'window.BOOKX=' + json.dumps(out, ensure_ascii=False, separators=(',', ':')) + ';'
    if '--check' in sys.argv:
        cur = (ROOT / 'bookx.js').read_text(encoding='utf-8') if (ROOT / 'bookx.js').exists() else ''
        print('bookx.js محدّث' if cur == js else 'bookx.js يحتاج إعادة توليد'); sys.exit(0 if cur == js else 1)
    (ROOT / 'bookx.js').write_text(js, encoding='utf-8')
    print(f'ok: bookx.js {len(js.encode("utf-8"))//1024} KB،', {b: len(out['n'][b]) for b in BOOKS}, 'اسمًا لكل كتاب')


if __name__ == '__main__':
    main()
