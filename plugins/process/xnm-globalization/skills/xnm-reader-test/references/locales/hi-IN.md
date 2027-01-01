# hi-IN locale pack (India)

Meaning of the marks [C] [S] [G] [L] [J] and which status is possible: `_template.md`. Confirmed by a person: none.
**[C]** CLDR 48, formatted by ICU 78. **[S]** Central Hindi Directorate (केंद्रीय हिंदी निदेशालय), standard of Devanagari and Hindi spelling, edition 2024, https://chd.education.gov.in/sites/default/files/devanagarilipiandhindivartanikamankikaran.pdf. **[S2]** W3C, Indic Layout Requirements, https://www.w3.org/TR/ilreq. **[G]** Mozilla style guide Hindi, https://www.github.com/mozilla-l10n/styleguides/blob/main/docs/hi-IN/README.md. **[G2]** Unbabel, language guidelines Hindi, https://help.unbabel.com/hc/en-us/articles/360008922813-Language-Guidelines-Hindi. **[G3]** Proton, guidance for Hindi, https://localize.proton.me/t/guidance-for-hindi/751. **[G4]** R. Ishida, Devanagari (Hindi) orthography notes, https://r12a.github.io/scripts/deva/hi. All read January 2027. W3C, Devanagari Script Resources (https://www.w3.org/TR/deva-lreq/) was read too: it asks the questions on lines and spacing and gives no figures.

## Form of address and sentence form
- **आप** with its verb forms, never beside `तुम`. [G] A guide for a chat product chooses a familiar form; that is a decision about the voice, not a default. [J]
- Buttons and instructions: polite imperative in `-एँ`/`-ें`: `सहेजें`, `हटाएँ`. [G] Not `सहेजो`, not the infinitive `सहेजना`. One ending on all buttons. [J]
- **Verbs show the gender of the reader**: `आप जारी रखना चाहते हैं` speaks to a man or to people in general. Write about the thing, or ask briefly: `जारी रखें?` [G2, G3] No `चाहते/चाहती`. [J]
- States: `है` or `हो गया`/`हो गई` that agrees with the noun: `कैमरा बंद है`, `फ़ाइल सहेजी गई`, `बदलाव सहेजे गए`. One ID for several nouns: `HOLD`, and suggest splitting it. [L]
- The verb stands at the end. [L]

## By kind of text
| Kind | Source | Good | Weak | Why |
|---|---|---|---|---|
| Button | Save changes | बदलाव सहेजें | बदलावों को बचाओ | polite form; बचाना is to rescue |
| State | Signed in | साइन इन किया हुआ है | हस्ताक्षरित | that is a signed paper |
| Progress | Downloading… | डाउनलोड हो रहा है… | डाउनलोड करें… | reads as the button |
| Error | Couldn't save. Check your connection. | बदलाव सहेजे नहीं जा सके। इंटरनेट कनेक्शन जाँचें। | उफ़! कुछ गलत हो गया। | what failed and what helps |
| Warning | This permanently deletes your account. | आपका खाता हमेशा के लिए मिट जाएगा। इसे वापस नहीं लाया जा सकेगा। | यह आपके खाते को स्थायी रूप से हटाता है। | यह as an actor copies the English |
| Form field | Email address | ईमेल पता | इलेक्ट्रॉनिक डाक पता | nobody says it |
| Form help | At least 8 characters | कम से कम 8 वर्ण | कम से कम 8 चरित्र | चरित्र is a person's character |
| Question | Delete 3 photos? | 3 फ़ोटो हटाएँ? | क्या आप 3 फ़ोटोज़ को हटाना चाहते हैं? | no gender of the reader, no English plural |
| Notification | Your order has shipped | आपका ऑर्डर भेज दिया गया है | आपका आदेश भेजा गया | आदेश is a command |

## Spelling and punctuation
- A sentence ends with `।`, not with `|`. [G, G2, G3] No space before it, one after. [G2, G4] Many products write a full stop instead; then everywhere. [J] None on titles and buttons. [G3] The other marks are those of English. [S]
- Colon: the standard sets it a little apart from the word, so that it is not read as the letter `ः` [S]; [G2] has no space before any mark, [G3] a no-break space. One form, and never `ः` typed for a colon.
- No comma before `और` and `या`. [G2, G3] The list format of CLDR has one: `A, B, और C`. [C] Check what the formatter gives.
- **Postpositions** stand apart from a noun and join a pronoun: `फ़ाइल में`, `आपको`, `उसने`; of two, the first joins: `आपके लिए`. Parts of a verb stand apart: `किया जा सकता है`. [S]
- `गया, गई, गए`; `अर्थात्`; `कॉलेज`, `ऑफिस` with `ॉ`. [S] `नई`, `नए` for the adjective is what most products write. [J]
- **Chandrabindu** where no sign stands above the line, otherwise a dot: `हटाएँ`, `जाँचें`, `में`. [S] [G3] and many products write only the dot: `हटाएं`. One way for the project.
- **Nukta**: the standard leaves it out of words that Hindi has absorbed (`कलम`, `दाग`) [S]; [G2] writes it for the sounds of क़ ख़ ग़ ज़ फ़; [G3] only in `ज़`. Without an answer: `ज़` and `फ़` where they are heard (`फ़ाइल`, `ज़रूरी`), never in `फिर`, `सफल`, `फल`. [J; फिर G2] `ड़` and `ढ़` are letters of their own and always keep the dot. [L]

## Numbers, units, time
- **Groups of lakh and crore**: `12,34,567.5`, `1,00,000`, not `100,000`. [C, G, G3, G4]
- Digits 0 to 9, the official form too [S]; not ०१२ [G, G2, G3]. `80%`, no space. [C, G2]
- `21.5 कि॰ग्रा॰`, `21.5°से॰` [C]; `किग्रा` or `kg` is usual on screens [J].
- `₹1,250.00` [C]; [G2, G3] put a space after the sign. Large amounts in words: `12 लाख`. [C]
- `21 दिसंबर 2026`; short `21/12/26` [C], better with the full year where it matters [J].
- **Clock**: `2:30 pm` [C], with Latin letters. In a sentence `2:30 बजे` [G for बजे], with the part of the day `दोपहर 2:30` [C]; [G3] takes 24 hours. Decide, do not mix.

| Branch | Numbers | Text for "files" | Note |
|---|---|---|---|
| one | 0 to 1 | {count} फ़ाइल | for 0 better a sentence: कोई फ़ाइल नहीं |
| other | 2 to 1000 | {count} फ़ाइलें | the verb agrees too |

[C for the branches, L for the forms] 0 is in `one`, not in `other`; so is a part of one, such as 0.5. [C] The noun after a number:
- feminine, plural form: `3 फ़ाइलें हटाई गईं`; masculine in -ा: `3 महीने`; other masculine nouns do not change, the verb does: `3 संदेश हटाए गए`. [L]
- **Before a postposition the oblique form**: `3 फ़ाइलों में`, `3 संदेशों को`, `1 महीने में`. Two sentences with the same noun need two texts. [L]

## Wording
- Everyday English words in Devanagari: `फ़ाइल`, `पासवर्ड`, `डाउनलोड`, `सेटिंग`. [G3] Names of products and firms stay in Latin letters. [G, G2] A hard term is explained or transliterated. [G]
- One word never mixes both scripts; with a space it is right: `PIN डालें`, `Wi-Fi बंद है`. [L]
- No English plural s on a loanword: `3 ईमेल`, not `3 ईमेल्स`. [G3]
- Each loanword needs a gender in the glossary: speakers differ (`ईमेल`, `फ़ोटो`). [J]
- `सहेजें` or `सेव करें`, `हटाएँ` or `मिटाएँ`: one of each pair. [J]

## Signs of a translated text
| Sign | Sounds translated | Written here |
|---|---|---|
| के द्वारा for every "by" | फ़ाइल व्यवस्थापक के द्वारा हटाई गई। | व्यवस्थापक ने फ़ाइल हटाई। |
| सफलतापूर्वक for "successfully" | फ़ाइल सफलतापूर्वक अपलोड हो गई। | फ़ाइल अपलोड हो गई। |
| कृपया in every request | कृपया अपना नाम डालें। | अपना नाम डालें। |
| "this" as subject | यह आपकी सभी फ़ाइलों को मिटा देगा। | इससे आपकी सभी फ़ाइलें मिट जाएँगी। |
| एक for "a" | जारी रखने के लिए एक फ़ाइल को चुनें। | जारी रखने के लिए फ़ाइल चुनें। |
| को after every object | इस संदेश को हटाएँ | यह संदेश हटाएँ |
| "your" before every noun | अपने फ़ोन को अपने फ़िंगरप्रिंट से सुरक्षित करें | फ़ोन को फ़िंगरप्रिंट से सुरक्षित करें |
| the order of an English clause | वह फ़ाइल, जिसे आपने चुना है, बहुत बड़ी है। | आपकी चुनी हुई फ़ाइल बहुत बड़ी है। |

`द्वारा` is right in formal texts and where the doer is the news; `को` where one certain thing is meant; `कृपया` where people must wait. Basis: [J]. A sign is a place to look, no fault by itself.

## Points easily missed when translating into Hindi
- "Your" is `अपना` when the reader is the one who acts: `अपना पासवर्ड बदलें`, not `आपका पासवर्ड बदलें`. It agrees with the thing: `अपनी फ़ाइल`, `अपने खाते में`. [L]
- A variable does not show its gender. With `ने` the verb follows the object, so the doer stays open: `{name} ने फ़ाइल हटाई`. `{name} शामिल हुआ` takes a man for granted; `{name} अब ग्रुप में है` does not. [L]
- Before a postposition a noun changes: put a known one behind the variable: `{name} फ़ोल्डर में`. [L]
- **Joined letters** (`क्ष`, `द्ध`, `ट्ट`) and vowel signs belong to one syllable: never cut inside it for a line, a shortened text or a first letter; no line starts with `।`. [S2] Spacing between letters breaks the line on top. [G4]
- Signs stand above and below the letters, higher than in Latin. [G4] Line height from about 1.4, and look at `हूँ`, `ट्ठ`, `र्कृ` in the picture. [J] A circle instead of a letter, or a sign beside its letter, is a font or encoding fault. [L]
- No capitals and no italics to stress a word: use weight. [J]
- Roughly as long as English, but taller. [J]

## Ask a native speaker
How many English words; nukta and chandrabindu; `।` or a full stop; gender of the central loanwords; `सहेजें` or `सेव करें`.

## What the scripts apply for this locale
`qa_check.py`: numbers, plural branches. `l10n_language.py look`: a vowel sign without its letter, Latin letters inside a Hindi word, `|` or a space at the end of a sentence, groups of three digits, two sets of digits, a pronoun split from its postposition, `फ़िर`, two genders with a slash, an English plural s, `के द्वारा`, `सफलतापूर्वक`; `drift`: आप and तुम. Gender, the oblique form and joined letters in the picture are read by a person or an assistant.
