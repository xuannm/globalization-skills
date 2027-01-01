# ru-RU locale pack (Russia)

Meaning of the marks [C] [S] [G] [L] [J] and which status is possible: `_template.md`. Confirmed by a person: none.
**[C]** CLDR 48, formatted by ICU 78. **[S]** Rules of Russian spelling and punctuation, academic handbook edited by V. V. Lopatin, § 2, 5, 19, 115, 159, 179, 202, as published at https://gramota.ru/biblioteka/spravochniki/pravila-russkoy-orfografii-i-punktuatsii, and the textbook there on the dash, https://gramota.ru/uchebnik/pravila/tire-mezhdu-podlezhashchim-i-skazuemym. **[S2]** ГОСТ 8.417-2002, units, section 8, https://meganorm.ru/Data1/11/11594/index.htm. **[G]** Ozon style guide, https://docs.ozon.ru/styleguide/writing/spelling/ with the pages voice-and-tone, syntax and glossary beside it. **[G2]** Fedora, translation guidelines Russian, https://fedoraproject.org/wiki/Translation_Guidelines/ru. **[G3]** Sailfish OS, style guide Russian, https://docs.sailfishos.org/Develop/L10n/Style_Guides/Russian/. **[G4]** Unbabel, guidelines Russian, https://help.unbabel.com/hc/en-us/articles/360006329414-Language-Guidelines-Russian. All read January 2027, the handbook and the ГОСТ in parts.

## Form of address and sentence form
- **вы**, or sentences without a person; **ты** only if the brand asks for it. One of them in the whole product. [G, G2, G3]
- `вы`, `ваш` in small letters: a screen speaks to everybody. [G2, G4] The rule keeps the capital for a letter to one person, but also names forms and leaflets [S § 202]: a project that writes `Вы` there makes no mistake. Never both forms in one product. [J]
- Buttons: infinitive, `Сохранить`, `Удалить файл`. [J; no guide read states it]
- Aspect: one finished action is perfective, `Отправить`, `Добавить`; a lasting one is not, `Управлять подпиской`. A ban takes the imperfective: `Не выключайте устройство`. [L]
- Instructions: imperative, `Введите код`. [G, G3] Titles: noun, `Смена пароля`, or the infinitive, one pattern. [J]
- States: short participle that agrees with its noun: `Камера выключена`, `Микрофон выключен`, `Уведомления выключены`. A lone "Off" needs its noun, or `HOLD`. [L]

## By kind of text
| Kind | Source | Good | Weak | Why |
|---|---|---|---|---|
| Button | Save changes | Сохранить изменения | Сохранять изменения; Сохраните изменения | perfective infinitive |
| State | Signed in | Вход выполнен | Вы залогинены | no jargon |
| Progress | Downloading… | Скачивание… | Скачивая… | a form in -я cannot stand alone |
| Error | Couldn't save. Check your connection. | Не удалось сохранить изменения. Проверьте подключение к интернету. | Упс! Что-то пошло не так. | what failed and what helps |
| Warning | This permanently deletes your account. | Аккаунт будет удалён навсегда. Отменить это действие нельзя. | Это перманентно удалит ваш аккаунт. | "это" as an actor copies the English |
| Form field | Email address | Электронная почта | Email адрес | Russian term [G]; two nouns side by side are English |
| Form help | At least 8 characters | Не менее 8 символов | Минимум 8 букв | digits and signs count too |
| Question | Delete 3 photos? | Удалить 3 фотографии? | Вы уверены, что хотите удалить 3 фотографии? | short, the verb first |
| Notification | Your order has shipped | Заказ отправлен | Ваш заказ был успешно отправлен | three words too many |

## Spelling and punctuation
- Quotation marks « », inside them „ “. [S, G, G4] Names in Latin letters take none. [G4] A full stop or comma stands after the closing mark, `?` and `!` inside only if they belong to the quoted words. [S § 159]
- Dash — with spaces, never a hyphen in its place. [G2, G3] It stands between two nouns and before `это`: `Пароль — это ключ к аккаунту`; not after a pronoun. [S] Ranges in digits: `10–20` [C, G], no spaces.
- **ё**: everywhere, or only where a word would be misread (`все`, `всё`), in rare words and in names. Both are allowed. [S § 5] For interfaces two guides take it everywhere [G, G2]. One policy, also in the glossary. [J]
- A comma before `что`, `чтобы`, `если`, `который` and around `пожалуйста`. [S § 115, G4]
- Capitals only for the first word and names, never for each word. [G2] Months, weekdays [S § 179] and languages [G4] in small letters.
- No full stop after a title of one sentence [S § 2] or after a single short text; with two sentences both have one. [G3]
- No-break space after short prepositions and conjunctions (`в`, `с`, `и`, `не`), before a unit and around a number with its noun. [G] Before the dash too. [J]

## Numbers, units, time
- `1 234 567,5`, `1 234,5`; `80 %`; `21,5 °C`, `21,5 кг`; `1 250,00 ₽`. [C] The units come with a plain space: make it a no-break space where the line can wrap. [J]
- **Percent**: the standard has the space, `80 %` [S2, C]; product guides leave it out, `80%` [G, G3, G4]. One form, and let the formatter write it. [J]
- `21.12.2026`, `21 декабря 2026 г.`, `14:30`. [C] The month stands in the genitive with a day, in the nominative alone: `декабрь 2026 г.` [C] In a sentence `в 2026 году`. [L]

Plural, whole numbers; the last two digits decide, 11 to 14 are always many:

| Branch | Numbers | Text for "files" | Note |
|---|---|---|---|
| one | 1, 21, 101, 121 | {count} файл | **not only 1**: always show the number |
| few | 2 to 4, 22 to 24, 102 to 104, 122 to 124 | {count} файла | genitive singular |
| many | 0, 5 to 20, 25 to 30, 100, 111 to 114, 1000 | {count} файлов | genitive plural; for 0 better `Нет файлов` |
| other | - | {count} файла | fractions: `1,5 файла` |

[C for the branches, L for the forms]
- The verb changes too: `Удалён 21 файл`, `Удалено 5 файлов`; for 2 to 4 `Удалено 2 файла` or `Удалены 2 файла`. Put the whole sentence into each branch. [L]
- As an object a feminine noun changes in `one`: `Удалить 21 фотографию?` An adjective after 2 to 4 is plural: `2 новых файла`. [L]
- After a preposition other forms: `из 21 файла`, `из 2 файлов`, `в 5 файлах`. [L]

## Wording
- `скачать` is download, `загрузить` may be download, upload or load: for upload say where to, `Загрузить на сервер`. [J]
- `аккаунт` or `учётная запись`, `настройки` or `параметры`: one each, in the glossary. `нажмите`, not `кликните`; `кеш`, `тег` with е. [G]
- `этот`, not `данный`. [J]
- False friends: `аккуратный` is "tidy", not "accurate" (`точный`); `перманентный` is "constant". [L]

## Signs of a translated text
| Sign | Sounds translated | Written here |
|---|---|---|
| является for "is" | Этот файл является доступным только для чтения. | Этот файл доступен только для чтения. |
| успешно in every message | Файл был успешно сохранён. | Файл сохранён. |
| "your" before every noun [G4] | Введите ваш номер телефона и ваш пароль | Введите номер телефона и пароль |
| пожалуйста in every request [G2] | Пожалуйста, введите пароль. | Введите пароль. |
| "this" as subject | Это удалит все фотографии. | Все фотографии будут удалены. |
| nouns instead of verbs | Выполните проверку наличия обновлений | Проверьте, есть ли обновления |
| a passive that names who did it [G] | Файл был удалён администратором. | Файл удалил администратор. |
| the new thing first, as in English | Новое сообщение получено | Получено новое сообщение |
| вы можете in a chain | Вы можете изменить язык в настройках. | Язык можно изменить в настройках. |

`ваш` is right where the thing could belong to somebody else, `является` in definitions and legal texts. Basis: [J] except where marked. A sign is a place to look, no fault by itself.

## Points easily missed when translating into Russian
- A variable has no case. Write a noun that carries it: `Удалить файл «{name}»?`, `в папке «{folder}»`, `для пользователя {name}`. `в` or `во`, `с` or `со` also depend on the next word. [L]
- Gender: with `вы` the past tense is plural and shows nothing, `Вы вышли из аккаунта`. With `ты` (`ты вышел`, `ты вышла`) and after a name it shows: not `{name} добавил фото` but `Пользователь {name} добавил фото`, where the verb agrees with the noun. [L]
- `Нет` takes the genitive: `Нет новых сообщений`. Letters that look alike (а, е, о, р, с, х) typed in Latin break search. [L]
- Often a fifth to a third longer than English. [J]

## Ask a native speaker
вы or ты; ё everywhere or not; `аккаунт` or `учётная запись`; a space before % or not; tone of errors.

## What the scripts apply for this locale
`qa_check.py`: numbers, decimal comma, the plural branches of CLDR. `l10n_language.py look`: other quotation marks, Latin letters in a word, `Вы` with a capital in a sentence, a hyphen for the dash, `является`, `успешно`, `данный`, missing commas, capitals, `1 файлов`, endings in brackets; `drift`: вы and ты. Cases, aspect and no-break spaces are read.
