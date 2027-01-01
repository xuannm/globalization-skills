# ar-SA locale pack (Saudi Arabia, with what changes for other Arab countries)

Meaning of the marks [C] [S] [G] [L] [J] and which status is possible: `_template.md`. Confirmed by a person: none.
**[C]** CLDR 48, formatted by ICU 78. **[S]** W3C, Arabic and Persian Layout Requirements, https://www.w3.org/TR/alreq/. **[S2]** Saudi Council of Ministers on the calendar, as reported by the Saudi Gazette, https://saudigazette.com.sa/article/637258. **[S3]** Rule for the riyal symbol, as reported by Arabian Business, https://www.arabianbusiness.com/industries/banking-finance/saudi-arabia-announces-new-rules-for-use-of-riyal-symbol. **[G]** Proton, guidance for Arabic, https://localize.proton.me/t/guidance-for-arabic/3339. **[G2]** Unbabel, language guidelines Arabic, https://help.unbabel.com/hc/en-us/articles/360008930373-Language-Guidelines-Arabic. **[G3]** Arabic texts of Firefox and GNOME: what products do, no rule. All read December 2026. The Arabic guide of Mozilla was read and not used: its examples are Swahili.

**Why this locale:** interfaces are written in Modern Standard Arabic in every Arab country, so wording, grammar and marks below hold for all. Countries differ in digits, separators, month names, calendar and money. Saudi Arabia has the most of these to get right: Eastern digits in CLDR, two calendars, a currency symbol of its own. The table "Other Arab countries" says what to change for the Emirates, Egypt and Morocco. [C for the formats, J for the choice]

**Contents:** Form of address and sentence form · By kind of text · Spelling and punctuation · Numbers, units, time · Number and noun · Other Arab countries · Wording · Signs of a translated text · Points easily missed when translating into Arabic · Ask a native speaker · What the scripts apply for this locale

## Form of address and sentence form
- Modern Standard Arabic, no dialect, plain words. [G2 for formal texts, J]
- Verbs, adjectives and "you" show the gender of the reader. Do not take the masculine for granted: rephrase. `في حال عدم رضاك`, not `إذا لم تكن راضيًا`. [G] The endings `ـك` and `ـتَ/ـتِ` look the same for both without vowel signs: `حسابك`, `طلبك` are safe. [L]
- Buttons, two schools: verbal noun, `حفظ`, `حذف`, `نسخ الرابط` [G], which addresses nobody; or the imperative, `احفظ`, `ألغِ` [G3], which is masculine. Verbal noun unless the project says otherwise; never both in one product. [J]
- Titles and settings: verbal noun or noun, with the article where the thing is known: `إدارة الحساب`, `الإشعارات`. [G for the verbal noun, J]
- Instructions: `يُرجى` with the verbal noun is neutral: `يُرجى إدخال كلمة المرور`. Leave "please" out where the English is only a habit. [G, J]
- States: participle or adjective, `متصل`, `غير مفعّل`; running: `جارٍ` with the verbal noun. [G for جارٍ, L] The state agrees with its noun: `الشبكة متصلة`, `الجهاز متصل`. One ID for several nouns: `HOLD`, and suggest splitting it. [L]

## By kind of text
| Kind | Source | Good | Weak | Why |
|---|---|---|---|---|
| Button | Save changes | حفظ التغييرات | قم بحفظ التغييرات | قم بـ adds nothing and is masculine |
| State | Off | غير مفعّل | إيقاف | names the action, not the state |
| Progress | Downloading… | جارٍ التنزيل… | تنزيل… | reads as the button; جارٍ shows that it runs [G] |
| Error | Couldn't save. Check your connection. | تعذّر الحفظ. يُرجى التحقق من الاتصال بالإنترنت. | فشل في الحفظ. تحقق من اتصالك. | no word for word "failed" [G]; the imperative is masculine |
| Warning | This permanently deletes your account. | سيُحذف حسابك نهائيًا ولن تمكن استعادته. | هذا يقوم بحذف حسابك بشكل دائم. | the consequence first; no "this", no بشكل |
| Form help | At least 8 characters | ٨ أحرف على الأقل | على الأقل ٨ حرف | after 3 to 10 the noun is plural |
| Question | Delete 3 photos? | هل تريد حذف ٣ صور؟ | حذف ٣ صورة? | plural after 3; Arabic question mark |
| Notification | Your order has shipped | تم شحن طلبك | تم شحن طلبك من قبلنا | no "by us" after a passive |

## Spelling and punctuation
- `،` `؛` `؟`, no space before them, one after. Full stop, colon and exclamation mark as in English. [G2 for ، and ؟ and the space, L]
- No full stop on titles, buttons and noun phrases such as `خطأ غير معروف`. [G]
- Quotation marks: " " [G] or “ ” [G2] or « » [L]. One form in the project.
- In a list `و` stands before every item but the first: `A وB وC` [C]; no comma before `و` or `أو` [G].
- Hamza and dots are spelling, not decoration: `إ أ آ` are not `ا`; `ة` is not `ه`; `ي` is not `ى`. `إعدادات`, not `اعدادات`. [L]
- Vowel signs only where a word would be misread: `يُحذف`, `جارٍ`, `تعذّر`. [G2 that they are usually left out, L]
- No italics [S names no such style; L], no spacing between letters: joined letters are stretched, not spaced [S]. Tatweel `ـ` is not typed to fill a line. [J]
- `&` becomes `و` unless it belongs to a name. [G]

## Numbers, units, time
- **Digits**: CLDR formats ar-SA with Eastern digits: `١٬٢٣٤٬٥٦٧٫٥`, `٨٠٪`, `٢١٫٥°م`, `٢١٫٥ كغم`. [C] Many products in the Gulf use 0 to 9. [J] The project decides once, for all screens; the two sets never mix in one text. [G2]
- Separators belong to the digits: `٫` and `٬` with Eastern digits, `.` and `,` with Western ones. [S, C]
- **Percent**: CLDR writes the sign after the number, `80%`; the guide [G2] writes `%100`, sign on the left. Let the formatter write it, do not place it by hand.
- **Money**: `١٬٢٥٠٫٠٠ ر.س.` [C]. The riyal symbol of 2025 stands to the left of the number with a space between. [S3] Fonts may lack it: look at the picture, keep `ر.س.` as the way out. [J]
- **Calendar**: official periods are counted in the Gregorian calendar, except where religious law or a rule names the Hijri one. [S2] CLDR 48 formats ar-SA in the Gregorian calendar, `٢١ ديسمبر ٢٠٢٦` [C]; older systems may give Hijri dates, so set the calendar in the code [L]. Hijri beside it: `١٢ رجب ١٤٤٨ هـ`. [C]
- `٢١/١٢/٢٠٢٦`, `٢:٣٠ م`, with `ص` and `م`. [C] Names of days and months are not shortened. [G]
- Digits inside a number run left to right. [S] A range is safer in words: `من ١٠ إلى ٢٠ سبتمبر`. [G]

## Number and noun
Six branches, and from 100 on the last two digits decide: 103 is few like 3, 111 is many like 11. Only 100 to 102, 200 to 202 and so on are other. [C]

| Branch | Numbers | Text for "files" | Note |
|---|---|---|---|
| zero | 0 | لا توجد ملفات | a sentence, not "0" |
| one | 1 | ملف واحد | the word, without a digit |
| two | 2 | ملفان | the dual; after a verbal noun `ملفين` |
| few | 3 to 10, 103 to 110, 1003 | {count} ملفات | plural |
| many | 11 to 99, 111 to 199, 1011 | {count} ملفًا | singular with tanwin |
| other | 100 to 102, 200 to 202, 1000 | {count} ملف | singular |

[C for the branches; G for writing 1 and 2 in words; L for the forms] The number itself is mostly shown as a digit, so the reversed gender of 3 to 10 shows only when it is written in words: `ثلاث صور`, `ثلاثة ملفات`. [G2]

## Other Arab countries
| | Saudi Arabia ar-SA | Emirates ar-AE | Egypt ar-EG | Morocco ar-MA |
|---|---|---|---|---|
| Digits | ١٢٣ | 123 | ١٢٣ | 123 |
| Number | ١٬٢٣٤٫٥ | 1,234.5 | ١٬٢٣٤٫٥ | 1.234,5 |
| Money | ١٬٢٥٠٫٠٠ ر.س. | 1,250.00 د.إ. | ١٬٢٥٠٫٠٠ ج.م. | 1.250,00 د.م. |
| December | ديسمبر | ديسمبر | ديسمبر | دجنبر |
| Clock | ٢:٣٠ م | 2:30 م | ٢:٣٠ م | 14:30 |

All of it [C]. For these three countries the rest of this pack holds, with this table instead of the section above. The good examples then take the digits of the country. Iraq, Syria, Lebanon and Jordan have other month names (`كانون الأول`): ask CLDR. [L] One product for all countries: tag it `ar`, CLDR gives Western digits. [C]

## Wording
- Names of products stay in Latin letters; well known loan words in Arabic letters: `بلوتوث`, `إنترنت`. Follow the glossary for the rest. [J]
- One word for one thing: `تنزيل` or `تحميل` for download; `تحميل` is also used for upload and for loading, so `تنزيل` is clearer. [J]
- `الإعدادات`, `الحساب`, `كلمة المرور`, `تسجيل الدخول`. [J]
- Shortened words only where room is short. [G]

## Signs of a translated text
| Sign | Sounds translated | Written here |
|---|---|---|
| قم بـ or يقوم بـ before a verbal noun | قم بإدخال كلمة المرور | يُرجى إدخال كلمة المرور |
| من قبل for "by" | تم حذف الملف من قبل المدير | حذف المدير الملف |
| بنجاح for "successfully" [G] | تم تحديث التطبيق بنجاح | تم تحديث التطبيق |
| بشكل with an adjective for an adverb | يُحفظ الملف بشكل تلقائي | يُحفظ الملف تلقائيًا |
| أنت where the verb says it [G] | أنت تستطيع تغيير اللغة | يمكنك تغيير اللغة |
| the noun first, as in English | الاتصال انقطع | انقطع الاتصال |
| "this" as subject | هذا سوف يوقف التنزيل | سيتوقف التنزيل |
| the possessive split with خاص بـ | الحساب الخاص بك | حسابك |

`تم` alone is usual in notifications; it is a sign only when every sentence starts with it. A noun first is right in a title and for contrast. Basis: [J] except where marked. A sign is a place to look, no fault by itself.

## Points easily missed when translating into Arabic
- A variable does not tell its gender: `{name} أضاف` is masculine. Put a noun that is known before it: `المستخدم {name}`, or use the verbal noun: `إضافة من {name}`. [L]
- `الـ`, `بـ`, `لـ`, `و` join the next word. Before a variable or a Latin name put a noun: `في تطبيق {name}`, not `بـ{name}`. [L, J]
- Latin names, versions, telephone numbers and paths jump inside an Arabic line: isolate each variable (`<bdi>`, U+2068 and U+2069) and look at the picture. [L; how: W3C, https://www.w3.org/International/articles/inline-bidi-markup/]
- Opening brackets are typed as opening brackets; the system turns them. [L]
- Letters reach further up and down than Latin ones: more space between lines, and signs above letters must not be cut. [S]
- "Left" and "right" in the source: does the text mean the mirrored place or a real direction? [L]

## Ask a native speaker
Eastern or Western digits for this product; verbal noun or imperative on buttons; `تم` or a passive verb in notifications; loan words among the central terms; the riyal symbol or `ر.س.`.

## What the scripts apply for this locale
`qa_check.py`: numbers in both sets of digits, the six plural branches, decimal comma for Morocco. `l10n_language.py look`: `, ; ?` after an Arabic letter, a space before `،` or `؟`, Persian letters that look like Arabic ones, two sets of digits, stretched letters, `قم بـ`, `تم … من قبل`, `بنجاح`. `screen_fit.py`: spaced letters, mixed direction. Gender, hamza and the order in the line are read by a person or an assistant.
