# he-IL locale pack (Israel)

Meaning of the marks [C] [S] [G] [L] [J] and which status is possible: `_template.md`. Confirmed by a person: none.
**[C]** CLDR 48, formatted by ICU 78. **[S]** Academy of the Hebrew Language, rules of full spelling of 2017, https://hebrew-academy.org.il/wp-content/uploads/klalei-haktiv-2017.pdf, and its page on hyphen and dash, https://hebrew-academy.org.il/wp-content/uploads/Newsletter-05.05.21.pdf. **[S2]** W3C, Hebrew Layout Requirements, a draft, https://www.w3.org/TR/2024/DNOTE-hebr-lreq-20240709. **[S3]** Israeli Ministry of Education, on numerals, https://meyda.education.gov.il/files/Pop/0files/ivrit_habaah_lashon/pedagogia/shem-mispar.pdf. **[G]** Unbabel, language guidelines Hebrew, https://help.unbabel.com/hc/en-us/articles/4413927494167-Language-Guidelines-Hebrew. **[G2]** How Google Israel reworked its Hebrew, told by one of the team, https://medium.com/@Kinneret/a-glimpse-into-google-israels-great-language-and-localization-update-project-9fa83f4489c9. **[G3]** Hebrew texts of Firefox and GNOME: what products do, no rule. All read December 2026.

## Form of address and sentence form
- Verbs, adjectives and pronouns show the gender of the reader. In this order: wording without gender; plural, `שלכם`, `בחרו`; masculine singular only where the rest sounds clumsy. [G, G2 for the order; the plural there for help pages]
- `שלך` and `לך` are written the same for both. [L] Singular and plural address do not mix in one product. [J]
- No slashes and dots for two genders in running text, `בחר/י`: hard to read, and read aloud badly. [J]
- Buttons: verbal noun, `שמירה`, `ביטול`, `מחיקה`. [G, G3] Before its object it takes the joined form: `שמירת השינויים`, `מחיקת הקובץ`. [L]
- Instructions without gender: `יש` or `אפשר` with the infinitive: `יש להזין סיסמה`. [J] Future forms as commands (`תלחץ`) are spoken language. [G]
- "Please" is mostly left out. [G]
- States: adjective or participle that agrees with its noun: `כבוי`, `המצלמה כבויה`, `מחובר`, `מחוברת`. One ID for several nouns: `HOLD`, and suggest splitting it. [L]

## By kind of text
| Kind | Source | Good | Weak | Why |
|---|---|---|---|---|
| Button | Save changes | שמירת השינויים | שמור שינויים | a command to a man |
| State | Off | כבוי | כיבוי | names the action, not the state |
| Progress | Downloading… | מתבצעת הורדה… | מוריד… | "he downloads" |
| Error | Couldn't save. Check your connection. | השמירה נכשלה. יש לבדוק את החיבור לאינטרנט. | נכשל לשמור. בדוק את החיבור שלך. | English construction, and a command to a man |
| Warning | This permanently deletes your account. | החשבון יימחק לצמיתות ולא יהיה אפשר לשחזר אותו. | זה ימחק את החשבון שלך באופן קבוע. | the consequence; no "this" |
| Form help | At least 8 characters | לפחות 8 תווים | לפחות 8 דמויות | דמות is a figure in a story |
| Question | Delete 3 photos? | למחוק 3 תמונות? | האם אתה בטוח שאתה רוצה למחוק 3 תמונות? | the infinitive asks everybody, and is short |
| Notification | Your order has shipped | ההזמנה שלך נשלחה | ההזמנה שלך נשלחה על ידינו | no "by us" after a passive |

## Spelling and punctuation
- Full spelling without vowel signs, after the rules of 2017: `תוכנית`, `כוח`, `צוהריים`, `עיתון`, `עניין`; yes: `מיסים`, `ליבי`. Not a mixture of old and new forms. [S]
- Vowel signs only for a single word that would be misread. [S2 that everyday text has none, J]
- `. , : ; ? !` as in English, no space before them. [S2 for the marks, L] Few exclamation marks. [G]
- Hyphen joins without spaces, `שיתופי־פעולה`; dash separates with a space on both sides, `–`. [S] The hyphen of Hebrew is `־`; `-` is what most keyboards give. One of the two in the project. [J]
- Shortened words: `עמ'` or `עמ׳`; words made of first letters: `צה"ל` or `צה״ל`, the mark before the last letter. [G for the straight form] The marks `׳` `״` are the right letters; one form in the project. In JSON and code `״` also avoids a broken string. [J]
- Quotation marks: " " or “ ”, single ones inside. [S2]
- No capitals; emphasis with weight, rarely slanted. [S2] Spacing between letters is known for emphasis in print [S2], but do not use it in an interface. [J]
- `&` and `#` become words. [G]

## Numbers, units, time
- Digits 0 to 9: `1,234,567.5`, `80%`, `21.5°C`, `21.5 ק״ג`, `50 קמ״ש`. [C]
- `1,250.00 ₪`: the amount first. [C, G]
- `21.12.2026`, `21 בדצמבר 2026`, `14:30`. [C] The guide [G] writes `DD-MM-YYYY`; take the formatter.
- A list: `A, B ו-C`. [C]
- Week starts on Sunday. [L]

## Number and noun
- Branches one, two, other. [C] `קובץ אחד`, `שני קבצים`, `{count} קבצים`. After one: noun first, then the word. [L]
- Two has its joined form before a noun: `שני קבצים`, `שתי תמונות`, not `שתיים תמונות`. [L] Several units have a dual: `שעתיים`, `יומיים`, `שבועיים`. [L]
- Written in words, the number takes the gender of the noun, and its endings look reversed: `ארבע מחברות` feminine, `ארבעה שולחנות` masculine. Numbers that count nothing (codes, telephone numbers) are feminine: important for voice. [S3]
- From 11 the noun may stay in the singular: `20 שנה` or `20 שנים`. [S3] One form in the project. [J]

## Wording
- A Hebrew word where people use one, the English word where that is better known: `לשונית` for tab stayed, "campaign" went back to the borrowed word. [G2] Ask what the readers say.
- `הגדרות`, `חשבון`, `סיסמה`, `התחברות`. [J] Names of products in Latin letters. [J]

## Signs of a translated text
| Sign | Sounds translated | Written here |
|---|---|---|
| אתה for a reader nobody knows | אם אתה רוצה לשנות את השפה | לשינוי השפה |
| על ידי for "by" | הקובץ נמחק על ידי המנהל | המנהל מחק את הקובץ |
| בהצלחה for "successfully" | האפליקציה עודכנה בהצלחה | האפליקציה עודכנה |
| אנא before a request [G] | אנא הזן סיסמה | יש להזין סיסמה |
| זה for "this" as subject | זה יעצור את ההורדה | ההורדה תיעצר |
| באופן with an adjective | הקובץ נשמר באופן אוטומטי | הקובץ נשמר אוטומטית |
| "be able" in every sentence | אתה יכול לשנות את השם | אפשר לשנות את השם |
| "in order to" as three words | על מנת להמשיך, יש להתחבר | כדי להמשיך, יש להתחבר |

`בהצלחה` as a wish is right. `על ידי` stands where who did it is the news and the active voice does not fit. Basis: [J] except where marked. A sign is a place to look, no fault by itself.

## Points easily missed when translating into Hebrew
- `ב`, `ל`, `מ`, `ה`, `ו`, `ש`, `כ` join the next word. Before Latin letters, digits and variables they take a hyphen: `מ־{url}`. [G3] The article hides in `ב` and `ל`, so a variable cannot show it: put a noun that is known before it: `באתר {url}`. [L]
- Isolate variables and Latin names (`<bdi>`, U+2068 and U+2069); a mark at the end after a Latin word jumps to the wrong side. [L; how: W3C, https://www.w3.org/International/articles/inline-bidi-markup/] Look at the picture.
- Digits inside a number run left to right. [S2]
- Hebrew is mostly shorter than English and looks smaller beside Latin capitals. [L for the first; Apple, Right to left, for the second]
- "Left" and "right" in the source: the mirrored place or a real direction? [L]

## Ask a native speaker
Plural or wording without gender for this brand; which terms stay English; `־` or `-`; `׳ ״` or straight marks; whether `יש` with the infinitive sounds too official.

## What the scripts apply for this locale
`qa_check.py`: numbers, the plural branches one, two, other. `l10n_language.py look`: two genders with a slash, `אתה`, vowel signs in running text, a prefix right before Latin letters, a plural after 1, `על ידי`, `בהצלחה`; `drift`: `שלך` and `שלכם`. The gender of a verb form is not seen by a script: `שמור` can be a command or an adjective.
