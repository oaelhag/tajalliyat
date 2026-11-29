# Tajalliyat — English edition

**ملخص بالعربي:** هذا المجلد هو مشروع الترجمة الإنجليزية لموقع «تجليات الأسماء». الحالة الآن: مسودة عيّنة للمراجعة (8 نوفمبر 2026) فيها منهجية ومسرد 31 اسمًا وقسم تأمل جديد وثلاثة أسماء كاملة. **لا شيء معتمد للنشر.** القرارات المفتوحة في `DECISIONS.md`، ونتيجة مطابقتها بالعربي الحالي في `SYNC_REPORT.md`.

## Status (updated 29 Nov 2026)
- Owner answered the decisions: see [OWNER_ANSWERS.md](OWNER_ANSWERS.md). Items needing the reviewer are marked.
- **English first page (decision 16-ب):** drafted in `site/home.json` (14 units, all draft). Built by `deploy/gen_en.py`. It is **published only when every unit is approved**; until then a normal build produces nothing English, and `EN_PREVIEW=1` builds a `noindex` draft with a banner. Review table: [`site/REVIEW_HOME_AR.md`](site/REVIEW_HOME_AR.md).
- Draft sample for review: [`draft-sample/Tajalliyat_English_Draft_Sample.pdf`](draft-sample/Tajalliyat_English_Draft_Sample.pdf) (text copy: `draft-sample/draft-sample.txt`).
- **Nothing here is approved or published.** Everything is `draft_in_review` or `todo`.

## Files
| File | What it is |
|---|---|
| `STYLE.md` | Translation principles, taken from the sample's methodology |
| `DECISIONS.md` | The 11 open decisions (Part D) + 5 found when checking against the current site |
| `SYNC_REPORT.md` | Sample vs the current Arabic site: what matches, what differs |
| `OWNER_ANSWERS.md` | The owner's answers (29 Nov 2026) and follow-ups |
| `DECISIONS_AR.md` | Arabic line-by-line table used to collect the answers |
| `site/home.json` | English first page: text units (ar, en, status, who reviews) |
| `glossary_names.json` | The Names: 31 drafted (from Part A), 11 `todo` with unreviewed suggestions |
| `../deploy/content/glossary.json` | Terms glossary used by the site build (`tajallī`, `Tajalliyat` approved; others draft) |
| `../deploy/content/site_texts.json` | Approved Arabic/English site texts (the approved definition of Tajalliyat) |

## Method (from the sample)
1. Work in batches of **four to six Names** after the reviewer's notes.
2. For each Name: Name page (simple and deep meaning, verses, hadith), the reflection article, and the six group cards (10 questions, 20 manifestations, 20 tasks; boy and girl share one English card if approved).
3. Mark anything beyond the Arabic as **[N]**, reviewer questions as **[R]**.
4. Reviewer answers; only then does a unit become `approved`. Only approved units may ever be published.

## Rules that always apply
- Never use "manifestation of Allah" / "self-disclosure of Allah" style wording for *tajallī*: the approved meaning is "the signs of Allah's Beautiful Names that we notice in our everyday lives" (Arabic rule: no «تجلّي الله» and no «تجلّي الذات»).
- Qur'an English wording is published only after the edition and its permissions are confirmed (Decision 1).
- No secrets in this repository.

## Blocked until the owner answers
Decisions 1, 3, 4, 5, 8, 12 and 14 change the style guide and the glossary, so the next batch of Names should wait for them. See `DECISIONS.md`.
