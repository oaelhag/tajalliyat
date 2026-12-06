# tajalliyat backend

Deployed to `/backend` on the hosting. `_private/config.php` is created on the server only and never committed.

## الإحصاء المجهول (`api/hit.php` و`api/stats.php`)
- `hit.php`: يستقبل أحداثاً رقمية فقط من الموقع (نوع + عنصر من قوائم مسموحة)؛ لا يحفظ IP ولا نصاً حراً. يحتاج جدولي `stats_daily` و`stats_rl` (ملف SQL يُشغَّل يدوياً في phpMyAdmin ولا يُحفظ في الريبو). قبل وجود الجداول يرد `503 not_ready` ولا يؤثر على الموقع.
- أحداث «إليك» (`e_*`) وصفحاتها (`risala` و`video` وغيرها): اختيارات من قوائم ثابتة فقط، بلا اسم يكتبه المستخدم ولا نص.
- `stats.php`: لوحة عرض محمية بـ `stats_token` (16 حرفاً على الأقل) في `config.php` على الخادم فقط. بدونه ترد اللوحة بأنها غير مفعّلة.
- مفاتيح `config.php` الاختيارية: `stats_token` و`stats_tz`. راجع `_private/config.sample.php`.
- `_private/labels.json`: أسماء عربية للمعرّفات في اللوحة؛ يُعاد توليده عند إضافة أسماء جديدة.
- الاختبار: `php tests/stats_test.php` (SQLite في الذاكرة).

## قائمة انتظار النسخة الإنجليزية (`subscribe.php` و`confirm.php` و`unsubscribe.php`)
- تسجيل مزدوج التأكيد: رسالة تأكيد بالبريد (`mail()`)، ولا يُعدّ العنوان مشتركاً إلا بعد فتح الرابط. ردّ `subscribe.php` واحد دائماً لمن سجّل مسبقاً (لا كشف لوجود العنوان). حدّ 5 محاولات/ساعة/IP، ومصيدة honeypot، وفحص Origin.
- يحتاج جدول `subscribers` (SQL يُشغَّل يدوياً في phpMyAdmin ولا يُحفظ في الريبو). قبل وجوده ترد `subscribe.php` بـ 500 ولا يتأثر الموقع.
- مفتاح اختياري في `config.php`: `site_url`.
- الاختبار: `php tests/subscribe_test.php`.
