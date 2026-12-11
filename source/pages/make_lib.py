"""أدوات مشتركة لبناء ملفات source/pages/feel/<id>.json من نصوص مكتوبة يدوياً.
كل آية تُستخرج من نص المصحف (quran-json) وتُتحقق بأن المقطع موجود فعلاً."""
import json, re, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[1]
Q = json.load(open(ROOT / 'vendor/node_modules/quran-json/dist/quran.json', encoding='utf-8'))
F = {f['id']: f for f in json.load(open(ROOT / 'data/feelings.json', encoding='utf-8'))}
H = re.compile('[ً-ٰٟۖ-ۭـ]')
def norm(s):
    s = H.sub('', s); s = re.sub('[ٱأإآ]', 'ا', s); s = re.sub('ى', 'ي', s); s = re.sub('ة', 'ه', s); return s.replace('ا', '').replace('و', '').replace('ي', '')
def ayah(ref, excerpt=None):
    s, a = map(int, ref.split(':')); ch = Q[s-1]; t = ch['verses'][a-1]['text'].lstrip('۞')
    if not excerpt:
        return {'ref': ref, 'surah': ch['name'], 'num': str(a), 'text': t, 'partial': False}
    w = t.split(); nw = [norm(x) for x in w]; ex = norm(excerpt).split()
    for i in range(len(w) - len(ex) + 1):
        if nw[i:i+len(ex)] == ex:
            return {'ref': ref, 'surah': ch['name'], 'num': str(a), 'text': ' '.join(w[i:i+len(ex)]), 'partial': True}
    raise SystemExit('excerpt not found ' + ref + ' ' + excerpt)
def A(x):
    """x = 'سورة:آية' أو ('سورة:آية', 'مقطع')"""
    return ayah(x) if isinstance(x, str) else ayah(*x)
def dua(x, note=''):
    a = A(x); pre = 'من ' if a['partial'] else ''
    d = {'text': a['text'], 'src': f"{pre}سورة {a['surah']}، الآية {a['num']}"}
    if note: d['flag'] = note
    return d
def build(fid, *, open, inside, ay, stories, comfort, comfort_ayah, steps, how, name_ayat=None,
          duas, companion=None, companion_title=None, faq, faq_title, situations, related,
          help=True, notes=()):
    f = F[fid]
    p = {'id': fid, 'status': 'in_review', 'topic': f['topic'], 'label': f['label'], 'hue': f['hue'],
         'open': open, 'ayah': A(ay), 'inside': inside,
         'stories': [{'title': t, 'text': x, 'ayat': [A(a) for a in ats], 'hadith': []} for t, x, ats in stories],
         'comfort': comfort, 'comfort_ayah': A(comfort_ayah), 'steps': steps,
         'names': list(how.keys()), 'how': how,
         'name_ayat': {k: A(v) for k, v in (name_ayat or {}).items()},
         'dua': duas, 'companion': companion or [], 'faq': [{'q': q, 'a': a} for q, a in faq], 'faq_title': faq_title,
         'situations': [{'title': t, 'scene': s, 'name': n, 'here': h, 'act': a} for t, s, n, h, a in situations],
         'related': related, 'help': help}
    if companion_title: p['companion_title'] = companion_title
    p['review'] = [
        {'date': '2026-12-04', 'by': 'Claude', 'note': 'كُتبت من الصفر على قالب صفحة الحزن المعتمد. كل الآيات من نص المصحف بـ quran-json مع التحقق من وجود المقطع. لا أحاديث في الصفحة عمداً (لا رقم يُخترع)، والأدعية من القرآن فقط. الحالة in_review: لا تُنشر ولا تحل محل الصفحة المنشورة قبل «اعتمد».'}]
    for n in notes:
        p['review'].append({'date': '2026-12-04', 'by': 'Claude', 'note': n})
    out = ROOT / 'pages' / 'feel' / f'{fid}.json'
    out.write_text(json.dumps(p, ensure_ascii=False, indent=1), encoding='utf-8')
    print('ok', fid, len(json.dumps(p, ensure_ascii=False)))
