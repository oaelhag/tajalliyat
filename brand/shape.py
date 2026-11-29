"""تحويل نص إلى مسارات SVG (بعد التشكيل بـ HarfBuzz) فلا يحتاج الشعار إلى خط مثبّت."""
import io, pathlib
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
import uharfbuzz as hb

FONTS = pathlib.Path(__file__).parent.parent / 'deploy' / 'fonts' / 'en'
SITE = pathlib.Path(__file__).parent.parent / '.fontsrc'
_cache = {}


def load(path):
    if path not in _cache:
        f = TTFont(str(path)); f.flavor = None
        b = io.BytesIO(); f.save(b); data = b.getvalue()
        _cache[path] = (f, hb.Font(hb.Face(hb.Blob(data))))
    return _cache[path]


def shape(text, path, size, rtl=False, tracking=0):
    """يرجع (d, width, ascent_px, descent_px) والمسار بإحداثيات y لأسفل ومبدؤه عند الخط الأساسي (0,0)."""
    f, hf = load(path)
    upm = f['head'].unitsPerEm; k = size / upm
    buf = hb.Buffer(); buf.add_str(text); buf.guess_segment_properties()
    if rtl: buf.direction = 'rtl'
    hb.shape(hf, buf, {'kern': True, 'liga': True})
    gs = f.getGlyphSet(); order = f.getGlyphOrder()
    x = 0; parts = []
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        name = order[info.codepoint]
        pen = SVGPathPen(gs, ntos=lambda v: ('%.2f' % v).rstrip('0').rstrip('.'))
        gs[name].draw(TransformPen(pen, (k, 0, 0, -k, (x + pos.x_offset) * k + 0, -pos.y_offset * k)))
        d = pen.getCommands()
        if d: parts.append(d)
        x += pos.x_advance + (tracking * upm / 1000 if not rtl else 0)
    return ' '.join(parts), x * k
