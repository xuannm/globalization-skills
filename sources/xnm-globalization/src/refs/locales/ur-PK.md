# ur-PK locale pack (Pakistan)

Meaning of the marks [C] [S] [G] [L] [J] and which status is possible: `_template.md`. Confirmed by a person: none.
**[C]** CLDR 48, formatted by ICU 78. **[S]** R. Ishida (W3C), Urdu orthography notes, https://r12a.github.io/scripts/arab/ur. No text of a Pakistani language authority was read. **[G]** Mozilla style guide Urdu, https://mozilla-l10n.github.io/styleguides/ur. **[G2]** Unbabel, language guidelines Urdu, https://help.unbabel.com/hc/en-us/articles/16469197544087-Language-Guidelines-Urdu. **[G3]** Urdu texts of Firefox: what a product does, no rule; they hold spelling mistakes. All read December 2026.

## Form of address and sentence form
- `آپ` with the polite verb, `کریں`; not `تم`, not `تو`. [G for آپ, G2]
- Clear, friendly, everyday words, not office Urdu. [G]
- Buttons: polite command, verb last: `محفوظ کریں`, `حذف کریں`, `منسوخ کریں`. [G3] One word is enough where the noun is clear: `تلاش`, `ترتیبات`. [J]
- Verbs show gender and number. `چاہتے ہیں` takes the masculine plural for everybody; that is accepted for a person nobody knows [G2]. A question with `کریں؟` avoids it. [J]
- States: adjective or participle, `بند`, `منسلک`, `محفوظ ہو گیا`; running: `ہو رہا ہے`, which agrees with the thing: `فائل ڈاؤن لوڈ ہو رہی ہے`. [L]

## By kind of text
| Kind | Source | Good | Weak | Why |
|---|---|---|---|---|
| Button | Save changes | تبدیلیاں محفوظ کریں | تبدیلیاں محفوظ کرو | the familiar form |
| State | Off | بند | بند کریں | reads as a command |
| Progress | Downloading… | ڈاؤن لوڈ ہو رہا ہے… | ڈاؤن لوڈنگ… | the English -ing form is not taken over |
| Error | Couldn't save. Check your connection. | محفوظ نہیں ہو سکا۔ اپنا انٹرنیٹ کنکشن چیک کریں۔ | محفوظ کرنے میں ناکام۔ | half a sentence, and no help |
| Warning | This permanently deletes your account. | آپ کا اکاؤنٹ ہمیشہ کے لیے حذف ہو جائے گا اور بحال نہیں ہو سکے گا۔ | یہ آپ کے اکاؤنٹ کو مستقل حذف کرتا ہے۔ | the consequence; no "this" |
| Form help | At least 8 characters | کم از کم 8 حروف | کم از کم 8 کردار | کردار is a figure in a story |
| Question | Delete 3 photos? | 3 تصاویر حذف کریں؟ | کیا آپ 3 تصویر کو حذف کرنا چاہتے ہیں؟ | plural after 3; short, without gender |
| Notification | Your order has shipped | آپ کا آرڈر روانہ کر دیا گیا ہے | آپ کا آرڈر ہمارے ذریعے بھیجا گیا | no "by us" after a passive |

## Spelling and punctuation
- `۔` ends a sentence, not `.`; `،` `؛` `؟`. [G, S] No full stop on buttons and titles. [J]
- Quotation marks “ ”. They are not mirrored: check on the screen which one stands at the start. [G, S]
- **Letters**: `ی` U+06CC, `ک` U+06A9, `ہ` U+06C1, not the Arabic `ي`, `ك`, `ه`: they look alike in many fonts and break search. [S] `ھ` only in letter pairs such as `بھ`, `کھ`: `ہ` and `ھ` are two letters. [S for the pairs, L]
- `ں` and `ن`, `ے` and `ی` are different letters. [L]
- Postpositions stand apart: `علی نے`, `اس کی`. [G2] `کے لیے`, `کر دیا`, `جائے گا` with spaces. [L]
- Words are separated by spaces, also after a letter that does not join. [S] Without the space the text looks right and cannot be found. [J]
- Tatweel is not used in Urdu. [S] No spacing between letters. [L]
- A list: CLDR writes `A، B، اور C` [C]; the guide [G2] leaves out the comma before `اور`. One form in the project.

## Numbers, units, time
- Digits 0 to 9: `1,234,567.5`, `80%` without a space. [C, G, G2] India uses other digits in CLDR: this pack is not for ur-IN. [C]
- `21.5°C`, `21.5 kg`; in words `کلو گرام`, `کلو میٹر`. [C, G] One form in the project.
- `Rs 1,250`. [C] The guide [G] writes `روپیہ 100`. Large amounts are spoken in `لاکھ` and `کروڑ`: ask whether they are wanted in texts. [J]
- `21 دسمبر، 2026`, short `21/12/26`, `2:30 PM`. [C] In running text `دوپہر 2:30 بجے`. [G2] The guide [G] also shows month first for the short form: not for Pakistan, take CLDR.
- Month names are not shortened. [G]

## Number and noun
- Branches one and other. [C] `1 تصویر`, `3 تصاویر`; masculine nouns in ا change to ے: `1 پیغام`, `3 پیغامات`, `1 گھنٹہ`, `3 گھنٹے`. [L]
- Before a postposition the noun changes: `3 گھنٹے`, `3 گھنٹوں میں`. A counted noun inside a sentence needs the whole sentence in each branch. [L]

## Wording
- The word people know, often English in Urdu letters: `سیکورٹی`, not `سلامتی`. [G] Translate where a common Urdu word exists, otherwise write it in Urdu letters. [G2] `پاس ورڈ`, `اکاؤنٹ`, `ڈاؤن لوڈ`. [J]
- Names by their sound or their known Urdu form: `نیو یارک`, `دمشق`. [G]
- `فائل`, not `مسل`: the second is found in products [G3], few readers know it. [J]

## Signs of a translated text
| Sign | Sounds translated | Written here |
|---|---|---|
| کے ذریعے for "by" | فائل منتظم کے ذریعے حذف کی گئی | منتظم نے فائل حذف کر دی |
| کامیابی سے for "successfully" | ایپ کامیابی سے اپ ڈیٹ ہو گئی | ایپ اپ ڈیٹ ہو گئی |
| براہ کرم in every line | براہ کرم پاس ورڈ درج کریں | پاس ورڈ درج کریں |
| یہ for "this" as subject | یہ ڈاؤن لوڈ کو روک دے گا | ڈاؤن لوڈ رک جائے گا |
| the verb in the middle | آپ بدل سکتے ہیں زبان ترتیبات میں | آپ ترتیبات میں زبان بدل سکتے ہیں |
| the whole English question | کیا آپ واقعی باہر نکلنا چاہتے ہیں؟ | باہر نکلیں؟ |
| an office word for a daily one | معلومات کا اندراج فرمائیں | معلومات درج کریں |

`کے ذریعے` is right for a means: `ای میل کے ذریعے بھیجیں`. One `براہ کرم` is right where something is really asked as a favour. Basis: [J] except where marked. A sign is a place to look, no fault by itself.

## Points easily missed when translating into Urdu
- **Font**: Urdu is normally written in Nastaliq, which steps down along the word and needs much more space between lines; the letters are the same as in Naskh, only the font differs. [S] Naskh fonts are common on small screens. The project chooses; with Nastaliq try the tallest line in buttons and lists for cut letters. [J]
- Test the language tag `ur` on the element: without it the system may take an Arabic font, with other shapes. [L]
- Variables have no gender: `{name} نے شامل کیا` works, because with `نے` the verb follows the object. `{name} آیا` does not. [L]
- The word before a variable or after it changes with `کا`, `کے`, `کی`: they follow the thing that is owned: `{name} کی فائل`. [L]
- Isolate variables and Latin names (`<bdi>`, U+2068 and U+2069) and look at the picture. [L; how: W3C, https://www.w3.org/International/articles/inline-bidi-markup/]

## Ask a native speaker
Nastaliq or Naskh; loan word or Urdu word for central terms; `لاکھ` and `کروڑ`; whether the polite command on buttons is wanted or a noun.

## What the scripts apply for this locale
`qa_check.py`: numbers, plural branches. `l10n_language.py look`: `. , ; ?` after an Urdu letter, Arabic `ي ك ه ى`, digits of the Arabic set, two sets of digits, stretched letters, `کرو` at the end, `کامیابی سے`; `drift`: `آپ` and `تم`. `screen_fit.py`: spaced letters, mixed direction. Agreement and missing spaces are read.
