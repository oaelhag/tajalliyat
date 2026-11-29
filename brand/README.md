# الهوية البصرية — تجليات / Tajalliyat

افتح **`GUIDELINES.html`** في المتصفح: الدليل الكامل (الشعار، الألوان، الخطوط، الأيقونات، الأنماط، البريد، ثنائية اللغة، الصوت).

| المجلد/الملف | المحتوى |
|---|---|
| `tokens.css` / `tokens.json` | رموز التصميم: المصدر الوحيد للألوان والخطوط والمسافات |
| `logo/` | 18 شعاراً SVG (4 تركيبات × 4 ألوان) + أيقونة التطبيق + `png/` |
| `icons/` | 24 أيقونة خطّية + `sprite.svg` |
| `patterns/` | بلاطات النجمة الثمانية، خلفية «الإشراق»، فاصل زخرفي |
| `social/` | صورة مشاركة عربي/إنجليزي، صورة الحساب، الغلاف |
| `email/` | قالب عربي وإنجليزي + رأسان |
| `PROMPTS.md` | برومبتات Gemini/Imagen/Veo للخلفيات |

إعادة التوليد (يحتاج `pip install fonttools brotli uharfbuzz` وPlaywright):
`python3 build_logos.py && python3 build_icons.py && python3 build_patterns.py && python3 build_email.py && node render.js && python3 build_guidelines.py`
