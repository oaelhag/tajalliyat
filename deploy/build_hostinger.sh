#!/usr/bin/env bash
# يبني نسخة الموقع المنشورة على Hostinger من فرع main دون تعديله.
# الاستخدام: deploy/build_hostinger.sh <مجلد-الإخراج> [المرجع، افتراضياً origin/main]
set -euo pipefail
# الأعلام الافتراضية = الحالة الحية (تُصدَّر لتراها السكربتات الفرعية): PWA وABOUT وSTATS مفعّلة (0 لإيقاف أي منها)
export PWA="${PWA:-1}" ABOUT="${ABOUT:-1}" STATS="${STATS:-1}" HERO="${HERO:-1}"
OUT=${1:?output dir}; REF=${2:-origin/main}
OLD='oaelhag.github.io/tajalliyat'; NEW='tajalliyat.com'
rm -rf "$OUT"; mkdir -p "$OUT"
git archive "$REF" | tar -x -C "$OUT"
# ملفات التطوير لا تُنشر
rm -rf "$OUT/source" "$OUT/docs" "$OUT/README.md" "$OUT/.gitignore" "$OUT/.nojekyll"
# تحويل الروابط المطلقة إلى الدومين الجديد (الملفات النصية فقط)
find "$OUT" -type f \( -name '*.html' -o -name '*.js' -o -name '*.json' -o -name '*.xml' -o -name '*.txt' -o -name '*.css' -o -name '*.ics' \) \
  -exec sed -i "s#https://$OLD/#https://$NEW/#g; s#https://$OLD#https://$NEW#g; s#$OLD#$NEW#g" {} +
python3 -I "$(dirname "$0")/patch_index.py" "$OUT" "$(dirname "$0")/contact-form-snippet.html"
# SEO: صفحات «قلبي الآن» + روابط قابلة للزحف + أوسمة ناقصة، ثم رسم صور المعاينة والأيقونات
python3 -I "$(dirname "$0")/gen_seo.py" "$OUT" gen
if node -e "require('playwright')" 2>/dev/null; then
  node "$(dirname "$0")/gen_images.js" "$OUT"
else
  echo "WARNING: playwright غير متاح: لن تُرسم صور المعاينة الجديدة (يُستعمل og/default.jpg)" >&2
fi
rm -f "$OUT/_img_jobs.json"
python3 -I "$(dirname "$0")/gen_seo.py" "$OUT" check
# ملفات pdf/ لكل اسم: إعادة توليدها من print/*.html بعنوان الموقع الجديد
if node -e "require('playwright')" 2>/dev/null; then node "$(dirname "$0")/gen_pdfs.js" "$OUT"; else echo "ERROR: playwright مطلوب لتوليد PDF" >&2; exit 1; fi
# إزالة اسم المطوّر من كل الملفات (نصوص وPDF) مع التحقق
python3 "$(dirname "$0")/scrub_developer.py" "$OUT"
# 404 حقيقية: صفحة بمحتوى وروابط و noindex بدل التحويل التلقائي (يعدّه جوجل soft-404)
cat > "$OUT/404.html" <<'EOT'
<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>الصفحة غير موجودة | تجليات الأسماء</title><style>body{font-family:system-ui,sans-serif;text-align:center;padding:4rem 1rem;line-height:2}a{color:#0b6b5c}</style></head><body><h1>الصفحة غير موجودة</h1><p>ربما تغيّر الرابط أو كُتب خطأ.</p><p><a href="/">الصفحة الرئيسية</a> · <a href="/guide.html">اسم يناسب حالك</a> · <a href="/books/">الكتب المجانية</a></p></body></html>
EOT
cp "$(dirname "$0")/htaccess" "$OUT/.htaccess"
# «اسم يناسب حالك» دُمجت في «قلبي الآن»: guide.html تحويل ثابت، فنضيف 301 دائماً ونزيل رابطها من 404
if grep -q 'http-equiv="refresh"' "$OUT/guide.html"; then
  printf '\nRedirect 301 /guide.html https://%s/#feel\n' "$NEW" >> "$OUT/.htaccess"
  sed -i 's# · <a href="/guide.html">اسم يناسب حالك</a>##' "$OUT/404.html"
fi
echo "built $REF -> $OUT ($(git rev-parse --short "$REF"))"
# معنى «تجليات» في الصفحة الأولى: مفعّل افتراضياً (ABOUT=0 لإيقافه)
if [ "${ABOUT:-1}" = 1 ]; then
  python3 "$(dirname "$0")/texts.py" --check
  python3 "$(dirname "$0")/about.py" "$OUT"
fi
# إحصاء مجهول: مفعّل افتراضياً (STATS=0 لإيقافه)
if [ "${STATS:-1}" = 1 ]; then
  python3 "$(dirname "$0")/stats.py" "$OUT"
fi
# الصفحة الإنجليزية: تُنشر فقط إذا كانت كل وحداتها معتمدة؛ EN_PREVIEW=1 يولّدها كمسودة noindex للمراجعة
python3 "$(dirname "$0")/gen_en.py" "$OUT" ${EN_PREVIEW:+--preview}
# صفحة الفيديو التجريبية غير المعلنة (video.html + videos/exp + assets/lib) من فرع video-draft: تُضاف كل بناء حتى لا يمسحها النشر
# VIDEO_DRAFT=0 لإيقافها، VIDEO_REF لتثبيت مرجع بعينه (مثلاً commit)
if [ "${VIDEO_DRAFT:-1}" = 1 ]; then
  VREF="${VIDEO_REF:-2e5258e}"   # المرجع الموافَق عليه؛ يُحدَّث يدوياً بعد كل موافقة (لا يدخل أي commit جديد تلقائياً)
  if git rev-parse --verify -q "$VREF" >/dev/null; then
    git archive "$VREF" video.html risala.html videos/exp assets/lib assets/landing assets/bg 'assets/fonts/cairo-*' 'assets/fonts/poppins-*' assets/fonts/OFL-Poppins.txt | tar -x -C "$OUT"
    cp "$(dirname "$0")/fonts/video/OFL-Cairo.txt" "$OUT/assets/fonts/OFL-Cairo.txt"
    for pg in video risala; do
      grep -q "^Disallow: /$pg.html" "$OUT/robots.txt" || printf 'Disallow: /%s.html\n' "$pg" >> "$OUT/robots.txt"
      grep -q 'name="robots" content="noindex' "$OUT/$pg.html" || { echo "ERROR: $pg.html بلا noindex" >&2; exit 1; }
    done
    echo "video-draft: video.html + risala.html + videos/exp + assets/{lib,landing,bg} added from $(git rev-parse --short "$VREF") (unlisted, noindex)"
  else
    echo "WARNING: $VREF غير موجود: لا صفحة فيديو تجريبية" >&2
  fi
fi
# اسم الموقع على الفيديوهات (WATERMARK=0 لإيقافه)
if [ "${WATERMARK:-1}" = 1 ] && [ -d "$OUT/videos" ]; then python3 "$(dirname "$0")/watermark.py" "$OUT"; fi
# الهوية البصرية: صفحة /brand/ دائماً (مغلقة أمام الفهرسة)، وتطبيقها على الموقع BRAND=1 (معاينة فقط حتى الاعتماد)
python3 "$(dirname "$0")/brand.py" "$OUT" $([ "${BRAND:-1}" = 1 ] && echo --apply)
# صور المشاعر (معتمدة؛ FEELIMG=0 لإيقافها)
if [ "${FEELIMG:-1}" = 1 ]; then python3 "$(dirname "$0")/feelimg.py" "$OUT"; fi
# تجربة الخلفية الكريمية في الوضع النهاري (معتمدة؛ CREAM=0 لإيقافها)
if [ "${CREAM:-1}" = 1 ]; then python3 "$(dirname "$0")/cream.py" "$OUT"; fi
# رأس الصفحة الأولى العربية (معتمد؛ HERO=0 لإيقافه)
if [ "${HERO:-1}" = 1 ]; then python3 "$(dirname "$0")/hero.py" "$OUT"; fi
# PWA: مفعّل افتراضياً (PWA=0 لإيقافه)  [PWA_BASE=/pwa-preview/]  [PWA_PREVIEW=1 لمنع الفهرسة]
if [ "${PWA:-1}" = 1 ]; then
  python3 "$(dirname "$0")/pwa.py" "$OUT" "${PWA_BASE:-/}" ${PWA_PREVIEW:+preview}
fi
