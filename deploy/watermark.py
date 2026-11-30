#!/usr/bin/env python3
"""اسم الموقع على كل فيديو: علامة «تجليات الأسماء» شفافة في أعلى الإطار طوال المدة (تبقى لو قُصّ المقطع)، وعلى صورة الغلاف.
تُطبَّق وقت البناء على نسخة الإخراج فقط (المصدر في main لا يتغير). الاستعمال: watermark.py <مجلد-الإخراج>"""
import sys, pathlib, subprocess, hashlib, shutil
from PIL import Image

HERE = pathlib.Path(__file__).parent
OUT = pathlib.Path(sys.argv[1])
WM = HERE.parent / 'brand' / 'watermark' / 'wm-video.png'
CACHE = HERE / '.cache' / 'videos'; CACHE.mkdir(parents=True, exist_ok=True)
Y = 150          # بعد منطقة أزرار الواجهة في واتساب/إنستغرام (≈8% من الارتفاع)
OPACITY = 0.7
if not WM.exists():
    sys.exit('watermark: ' + str(WM) + ' missing')
wmh = hashlib.sha1(WM.read_bytes()).hexdigest()[:8]
n = 0
for v in sorted((OUT / 'videos').glob('*.mp4')):
    key = hashlib.sha1(v.read_bytes() + wmh.encode() + f'{Y}{OPACITY}'.encode()).hexdigest()[:16]
    c = CACHE / (key + '.mp4')
    if not c.exists():
        tmp = CACHE / (key + '.tmp.mp4')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(v), '-i', str(WM), '-filter_complex',
                        f'[1:v]format=rgba,colorchannelmixer=aa={OPACITY}[w];[0:v][w]overlay=(W-w)/2:{Y}:format=auto[o]',
                        '-map', '[o]', '-map', '0:a?', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p',
                        '-c:a', 'copy', '-movflags', '+faststart', str(tmp)], check=True)
        tmp.rename(c)
    shutil.copy(c, v)
    # الغلاف
    j = v.with_suffix('.jpg')
    if j.exists():
        im = Image.open(j).convert('RGBA'); w = Image.open(WM).convert('RGBA')
        k = im.width / 1080; w = w.resize((int(w.width * k), int(w.height * k)))
        a = w.getchannel('A').point(lambda p: int(p * OPACITY)); w.putalpha(a)
        im.alpha_composite(w, ((im.width - w.width) // 2, int(Y * k)))
        im.convert('RGB').save(j, quality=88, optimize=True)
    n += 1
print(f'watermark: {n} videos + posters stamped')
