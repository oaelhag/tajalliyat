import pathlib
OUT = pathlib.Path(__file__).parent / 'patterns'; OUT.mkdir(exist_ok=True)

def tile(stroke, op, name):
    # بلاطة 96×96: نجمة ثمانية كبيرة + نصف نجمة في الزوايا فتتصل عند التكرار
    s = (f'<svg xmlns="http://www.w3.org/2000/svg" width="96" height="96" viewBox="0 0 96 96"><g fill="none" stroke="{stroke}" stroke-opacity="{op}" stroke-width="1">'
         '<rect x="28" y="28" width="40" height="40"/><rect x="28" y="28" width="40" height="40" transform="rotate(45 48 48)"/>'
         '<circle cx="48" cy="48" r="3.2" fill="{stroke}" fill-opacity="{op}" stroke="none"/>'
         '<path d="M0 0l12 12M96 0L84 12M0 96l12-12M96 96L84 84"/></g></svg>\n').replace('{stroke}', stroke).replace('{op}', str(op))
    (OUT / name).write_text(s, encoding='utf-8')
tile('#E3B45C', .22, 'khatam-tile-gold-on-dark.svg')
tile('#8F600F', .16, 'khatam-tile-gold-on-light.svg')
tile('#FFFFFF', .10, 'khatam-tile-white.svg')

(OUT / 'radiance-bg.svg').write_text('''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1600 900" preserveAspectRatio="xMidYMid slice"><defs>
<radialGradient id="g" cx="50%" cy="0%" r="95%"><stop offset="0" stop-color="#26346A"/><stop offset=".55" stop-color="#0E1324"/></radialGradient>
<radialGradient id="l" cx="50%" cy="38%" r="40%"><stop offset="0" stop-color="#E3B45C" stop-opacity=".28"/><stop offset="1" stop-color="#E3B45C" stop-opacity="0"/></radialGradient>
<pattern id="p" width="96" height="96" patternUnits="userSpaceOnUse"><g fill="none" stroke="#E3B45C" stroke-opacity=".16"><rect x="28" y="28" width="40" height="40"/><rect x="28" y="28" width="40" height="40" transform="rotate(45 48 48)"/></g></pattern>
<mask id="m"><radialGradient id="mg" cx="50%" cy="40%" r="60%"><stop offset=".2" stop-color="#fff"/><stop offset="1" stop-color="#000"/></radialGradient><rect width="1600" height="900" fill="url(#mg)"/></mask></defs>
<rect width="1600" height="900" fill="url(#g)"/><rect width="1600" height="900" fill="url(#p)" mask="url(#m)"/><rect width="1600" height="900" fill="url(#l)"/></svg>
''', encoding='utf-8')

(OUT / 'divider-ornament.svg').write_text('''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 320 24" fill="none" stroke="#E3B45C" stroke-width="1.4"><path d="M0 12h130M190 12h130" stroke-opacity=".7"/><g transform="translate(148 0)"><rect x="4" y="4" width="16" height="16"/><rect x="4" y="4" width="16" height="16" transform="rotate(45 12 12)"/><circle cx="12" cy="12" r="1.8" fill="#E3B45C" stroke="none"/></g></svg>
''', encoding='utf-8')
print('patterns ok')
