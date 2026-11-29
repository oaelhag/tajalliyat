# برومبتات توليد الصور والخلفيات (Gemini / Imagen / Veo)

> ما يمكن تصميمه بالكود (الشعار، الأيقونات، الأنماط، قوالب البريد، صور المشاركة) **مُنجز في هذا المجلد** وهو أدق وأخف من أي صورة مولَّدة.
> الذكاء الاصطناعي نستعمله فقط لما يحتاج **إحساساً فنياً**: خلفيات أجواء، نسيج، صور رأس. لا نولّد به الشعار ولا الخط العربي ولا الآيات (يخطئ في الحروف).

## أدوات مجانية مقترحة
| الحاجة | الأداة |
|---|---|
| توليد صور وخلفيات | **Gemini** (تطبيق أو gemini.google.com، «إنشاء صورة») أو **Google AI Studio** (Imagen). الحدود المجانية تتغيّر؛ راجعها قبل الاستعمال. |
| فيديو قصير (خلفية متحركة 5–8 ث) | **Veo** عبر Gemini/Flow إن كان متاحاً في حسابك |
| تعديل الصور وتغيير الحجم | **Canva** (مجاني) أو **Photopea** (مجاني، يشبه Photoshop) |
| رسم/تعديل SVG | **Inkscape** (مجاني) أو **Figma** (خطة مجانية) |
| ضغط الصور | **Squoosh** (squoosh.app) |

## قواعد ثابتة تُلصق في **كل** برومبت (آخر البرومبت)
```
Style rules: deep navy (#0E1324) base with warm gold (#E3B45C) accents, calm and contemplative mood, soft light, subtle Islamic geometric motifs (eight-pointed star, interlaced lines), generous empty space for text, premium editorial look. No people, no faces, no animals, no text, no letters, no calligraphy, no logos, no watermarks. Colors must stay within navy, gold, ivory (#F8F4EA).
```

## 1) خلفية رأس الصفحة (عريضة 16:9)
```
A wide cinematic background, 16:9: a deep navy night sky fading into a soft gold glow rising from the bottom center, like the first light of dawn. A very faint, large eight-pointed star geometric pattern fades in and out across the upper area. Smooth gradients, no sharp objects, large calm empty area in the center for a title.
```

## 2) نسيج ورقي دافئ (للبطاقات والخلفيات الفاتحة)
```
Seamless subtle ivory paper texture (#F8F4EA) with very faint hand-cut Islamic geometric lines in pale gold, extremely low contrast, evenly lit, square 2048x2048, tileable.
```

## 3) صور مشاعر «قلبي الآن» (13 مشهداً، مربّعة 1:1)
استبدل `{MOOD}` و`{SCENE}` من الجدول، وألصق القواعد الثابتة:
```
An abstract, poetic image expressing {MOOD}: {SCENE}. Soft light, painterly, minimal, no people. Square 1:1.
```
| MOOD | SCENE |
|---|---|
| sadness | a lone rain-streaked window at dusk, warm gold light inside |
| anxiety | calm water slowly settling after ripples, navy and gold |
| loneliness | a single lantern on a vast quiet desert at night |
| guilt / return | a door slightly open with golden light spilling out |
| anger | a stormy sky parting to a thin gold horizon |
| feeling wronged | scales of light balanced above still water |
| tiredness | a quiet path winding toward a warm gold sunrise |
| confusion | mist lifting from hills at first light |
| gratitude | a field of tiny golden lights opening like flowers |
| worry | tangled threads of light gradually becoming straight lines |
| fear | a small bright star in a deep navy sky, safe and steady |
| sustenance (rizq) | a quiet stream of gold light flowing through a dark valley |
| weakness | a young tree growing through stone toward the light |

## 4) خلفية متحركة (Veo، 8 ثوانٍ، قابلة للتكرار)
```
Slow, seamless looping motion background: a deep navy sky with gently drifting gold light particles and a faint eight-pointed star pattern that slowly glows and fades. Calm meditative pace, no camera shake, no people, no text. 16:9, 8 seconds, loopable.
```

## 5) مراجعة قبل الاستعمال (قائمة فحص)
- [ ] لا حروف ولا كتابة عربية/إنجليزية داخل الصورة (يشوّهها المولّد).
- [ ] لا وجوه ولا أشخاص ولا حيوانات.
- [ ] الألوان ضمن الكحلي والذهبي والعاجي (غيّر بـ Canva إن لزم).
- [ ] مساحة فارغة كافية للنص، والنص فوق طبقة كحلية ٥٥٪.
- [ ] الحجم النهائي: خلفيات ≤ 250KB (WebP)، وصور مشاعر ≤ 120KB. اضغطها بـ Squoosh.
