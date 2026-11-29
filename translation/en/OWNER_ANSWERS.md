# Owner's answers — 29 Nov 2026

Recorded from the owner's reply to `DECISIONS_AR.md`. "Pending reviewer" means the owner has given a view but the Sharia reviewer must confirm before anything is published. Nothing here is approved for publication.

| # | Choice | Decision recorded | Status |
|---|---|---|---|
| 1 | ب | Owner: use a public-domain translation (Pickthall or Yusuf Ali) after verifying the edition. Candidate: Pickthall 1930 first edition. Pending: edition/licence verification + reviewer. | owner decided · pending verification + reviewer |
| 2 | أ | Keep 'the highest attribute' (as the edition). | owner decided · pending reviewer |
| 3 | أ | Capitalise He/Him/His. | decided |
| 4 | أ | '(peace be upon him)' after the Prophet's name in each section. | decided |
| 5 | أ | 'The Protecting Ally'. | owner decided · pending reviewer |
| 6 | ب | Use the wording of a published translation of the hadith and record which one. | owner decided · pending reviewer |
| 7 | أ | Leave root notes [N] out of anything published until verified against a lexicon. | owner decided · pending reviewer |
| 8 | أ | Reviewer approves/amends each gloss; the four sensitive ones first (Al-Jabbār, Al-Muhaymin, Aṣ-Ṣamad, As-Sittīr). | owner decided · pending reviewer |
| 9 | ب | Claude does a first-pass cross-check against an online hadith library; the reviewer still verifies. | owner decided · pending reviewer |
| 10 | أ | Level of explanation for non-Muslim readers is right. | owner decided · pending reviewer |
| 11 | أ | Boy and girl share one English card. | decided |
| 12 | — (own wording) | Keep 'manifestations': headings and cover read 'manifestations of the Names' (never 'of Allah'). Reason: the site is for Muslims and non-Muslims, so this is easier to understand. The approved definition text stays as it is. | owner decided · pending reviewer |
| 13 | أ | All 42 Names. | decided |
| 14 | أ | 'Tajalliyat' on the website; the macron form in print. | decided |
| 15 | أ | Re-translate question 10 and Experience task 7 from the current Arabic; correct the methodology sentence. | decided |
| 16 | ب | Start now with the English interface and the first page only. | decided |
| 17 | أ | Next batch: Al-Walī, Al-Laṭīf, Al-Mujīb, Al-Jabbār, Al-Wāḥid Al-Qahhār. | decided (after items 5, 8, 12 are answered — they now are) |

## Notes on items where the answer needs follow-up
- **Item 1:** the dataset used by the site (`quran-json` 3.1.2) carries the Saheeh International translation sourced from tanzil.net, so it is *not* public domain. Pickthall (1930) is listed by Project Gutenberg (ebook 16955) as public domain in the USA; its status elsewhere and the exact edition still need checking. Pickthall's English is archaic in style ("Lo!", "ye", "hath"), which affects readability for non-Muslim readers, and every verse in the draft sample would have to be re-taken from the new edition. The Gutenberg text could not be fetched from the build sandbox (domain not allowed).
- **Item 12:** the approved English definition ("…noticing the signs of Allah's Beautiful Names…") stays unchanged. The headings use "manifestations of the Names". The build lint now forbids "manifestation(s) of Allah/God" but allows "manifestations of the Names" and "of Allah's Beautiful Names".
