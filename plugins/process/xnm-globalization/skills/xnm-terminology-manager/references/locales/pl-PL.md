# pl-PL locale pack (Poland)

Meaning of the marks [C] [S] [G] [L] [J] and which status is possible: `_template.md`. Confirmed by a person: none.
**[C]** CLDR 48, formatted by ICU 78. **[S]** Rada Języka Polskiego, Zasady pisowni i interpunkcji polskiej, in force since 1 January 2026, https://rjp.pan.pl/app/uploads/2026/02/2_zalacznik-do-komunikatu-Zasady-pisowni-07-10-2024.pdf, and its notice of the changes, https://sjp.pwn.pl/zasady/komunikat-rady-jezyka-polskiego-w-sprawie-zmian-w-ortografii-od-stycznia-2026-r;3866473.html. **[S2]** PWN spelling rules, https://sjp.pwn.pl/zasady: rules 98 and 98.D.1 (quotation marks), 90.A.2 (comma), 20.2 (months), dates in digits. **[S3]** Główny Urząd Miar, writing of SI values, https://www2.gum.gov.pl/download/1/7064/8ZasadyzapisuwielkosciwyrazonychwjednostkachSI.pdf. **[G]** Mozilla, SUMO guide Polish, https://mozilla-l10n.github.io/styleguides/pl/sumo.html. **[G2]** Proton, guidance for Polish, https://localize.proton.me/t/guidance-for-polish/118. **[G3]** Sailfish OS, style guide Polish, https://docs.sailfishos.org/Develop/L10n/Style_Guides/Polish/. **[G4]** Unbabel, guidelines Polish, https://help.unbabel.com/hc/en-us/articles/360006833594-Language-Guidelines-Polish. All read January 2027, [S] in parts.

## Form of address and sentence form
- Second person singular, familiar, without the pronoun `ty`: `Sprawdź hasło`, `Masz 3 wiadomości`. Usual in software. [G, G2, G3] Or sentences without a person. **Pan/Pani** needs the gender of the reader and verbs in the third person; for letters and very formal services. [G4, J] One of them in the whole product.
- `Twój` or `twój`: the capital is a courtesy, free to the writer. [S 8.1.3] One form throughout. [J]
- Buttons: imperative, `Zapisz`, `Usuń plik`. [G, G3] Never the infinitive `Zapisać`. [J]
- Aspect: one finished action is perfective, `Wyślij`, `Dodaj`; a lasting one is not, `Zarządzaj subskrypcją`, `Przeglądaj`. A ban takes the imperfective: `Nie wyłączaj urządzenia`. [L]
- Titles of tasks: a noun, often in -anie, -enie: `Zmiana hasła`, `Generowanie kluczy`. [G2, L]
- What was done: the form in -no, -to, `Zapisano zmiany`, `Usunięto plik`: no person, no gender. [L] Negated, the object turns to the genitive: `Nie zapisano zmian`. [G4, L]
- States agree with their noun: `Kamera wyłączona`, `Mikrofon wyłączony`, `Powiadomienia wyłączone`. A lone "Off" needs its noun, or `HOLD`. [L]

## By kind of text
| Kind | Source | Good | Weak | Why |
|---|---|---|---|---|
| Button | Save changes | Zapisz zmiany | Zapisać zmiany; Zapisuj zmiany | imperative, perfective |
| State | Signed in | Zalogowano | Jesteś zalogowany | the ending takes the reader for a man |
| Progress | Downloading… | Pobieranie… | Pobierając… | a form in -ąc cannot stand alone |
| Error | Couldn't save. Check your connection. | Nie udało się zapisać zmian. Sprawdź połączenie z internetem. | Ups! Coś poszło nie tak. | what failed and what helps |
| Warning | This permanently deletes your account. | Konto zostanie trwale usunięte. Tej operacji nie można cofnąć. | To permanentnie usunie Twoje konto. | "to" as an actor copies the English |
| Form field | Email address | Adres e-mail | Email adres | word order |
| Form help | At least 8 characters | Co najmniej 8 znaków | Co najmniej 8 charakterów | false friend |
| Question | Delete 3 photos? | Usunąć 3 zdjęcia? | Czy jesteś pewien, że chcesz usunąć 3 zdjęcia? | short, and no gender |
| Notification | Your order has shipped | Zamówienie zostało wysłane | Twoje zamówienie zostało pomyślnie wysłane przez nas | no "successfully", no "by us" |

## Spelling and punctuation
- Quotation marks „ ”, not straight ones and not “ ”. [S2, G2] The full stop stands after the closing mark. [S2]
- A comma before `że`, `który`, `żeby`, `aby`, `jeśli`, `gdy`. [S2 for the list of words, L] None before `i`, `lub`, `oraz` that join two things. [G2, G3]
- Dash – with spaces in a sentence, ranges without: `10–20`. [G2, C] Never a hyphen. [G2]
- Capitals only for the first word and names, never for each word. [G2, G3] Months, weekdays [S 8.2] and languages [G2] in small letters.
- No full stop on titles, buttons, check boxes [G2] and single short texts; with two sentences both have one. [G3]
- No-break space after a word of one letter, `w`, `z`, `i`, `o`, `a`, `u`: it must not end a line. [G3] Also between number and unit. [G2]
- An abbreviation takes its ending after a hyphen [S 7.1]: `SMS-a`, `w PDF-ie`. [L] ą ć ę ł ń ó ś ź ż are spelling: `Usuń`, not `Usun`. [L]

**Changed on 1 January 2026**, as far as screens show it [S]:
- `nie` is always joined to participles that decline, without the old exceptions: `niezapisane zmiany`, `jeszcze nieprzeczytane`; to compared adjectives too: `nienajlepszy`. Separate stay verbs and the forms in -no, -to, -ąc: `nie zapisano` [L], `nie zapisując`.
- One item of a brand keeps the capital: `czerwony Ford`; a brand name that became a word for the kind does not: `adidasy`.
- People of a town take a capital: `Warszawianin`. In names of places (maps, addresses) the first word does too: `Plac Zbawiciela`, `Most Poniatowskiego`, but `ulica Długa`.
- `super`, `mini`, `eko`, `mega` and the like may stand apart or joined: `miniaplikacja` or `mini aplikacja`, one form in the glossary.

## Numbers, units, time
- `1 234 567,5`, four digits without a gap: `1234,5`; `80%`; `21,5 kg`; `1250,00 zł`. [C] The unit comes with a plain space: make it a no-break space where the line can wrap. [J]
- **Percent**: CLDR and the guides write `80%` [C, G2, G3, G4]; the metrology office asks for the space, `80 %` [S3]. `80%` unless the project is technical or official. [J]
- **Temperature**: CLDR's short form is `21,5 st. C`. [C] The symbol is `°C`: `21,5 °C` with a space by the office's general rule for units [S3, L]; do not show `st. C` beside other symbols. [J]
- `21.12.2026`, `21 grudnia 2026`, `14:30`. [C] In a sentence usually with `r.`: `21 grudnia 2026 r.`; the month in the genitive. [L] Dots and the order day, month, year; no hyphens or slashes. [S2]

Plural, whole numbers; **only 1 is one**, 21 and 101 are many:

| Branch | Numbers | Text for "files" | Note |
|---|---|---|---|
| one | 1 | {count} plik | nominative singular |
| few | 2 to 4, 22 to 24, 102 to 104, 122 to 124 | {count} pliki | nominative plural |
| many | 0, 5 to 21, 25 to 31, 100, 101, 111 to 114, 1000 | {count} plików | genitive plural; for 0 better `Brak plików` |
| other | - | {count} pliku | fractions: `1,5 pliku` |

[C for the branches, L for the forms]
- The verb changes too: `1 plik został usunięty`, `2 pliki zostały usunięte`, `5 plików zostało usuniętych`. With -to it stays: `Usunięto 1 plik`, `Usunięto 2 pliki`, `Usunięto 5 plików`. [L]
- Men and mixed groups take the genitive from 2 on, with a singular verb: `2 użytkowników dołączyło`. [L]
- After a preposition other forms: `z 1 pliku`, `z 2 plików`, `w 5 plikach`. [L]

## Wording
- `pobrać` is download, `przesłać` upload; `zaloguj się`, with `się`, when the reader signs in himself or herself. [L] `link` or `odnośnik`: one in the glossary. [J]
- A loanword that everybody uses stays, without an English plural -s. [G2]
- False friends: `aktualnie` is "currently", `ewentualnie` is "possibly", `charakter` is no character of a text. [L]

## Signs of a translated text
| Sign | Sounds translated | Written here |
|---|---|---|
| pomyślnie in every message | Plik został pomyślnie zapisany. | Zapisano plik. |
| "your" before every noun [G2] | Wpisz swój adres e-mail i swoje hasło | Wpisz adres e-mail i hasło |
| proszę in every request [G2] | Proszę wpisać hasło. | Wpisz hasło. |
| "this" as subject | To usunie wszystkie zdjęcia. | Wszystkie zdjęcia zostaną usunięte. |
| a passive that names who did it | Plik został usunięty przez administratora. | Administrator usunął plik. |
| nouns instead of verbs | Dokonaj wyboru języka aplikacji | Wybierz język aplikacji |
| a classifying adjective before its noun | Mobilna aplikacja | Aplikacja mobilna |
| the pronoun that the verb already says [G2] | Jeśli ty chcesz zmienić język, otwórz ustawienia. | Jeśli chcesz zmienić język, otwórz ustawienia. |

`Twój` is right where the thing could belong to somebody else, `proszę` in letters and in the formal style. Basis: [J] except where marked. A sign is a place to look, no fault by itself.

## Points easily missed when translating into Polish
- A variable has no case. Write a noun that carries it: `Usunąć plik „{name}”?`, `w folderze „{folder}”`, `dla użytkownika {name}`. `w` or `we`, `z` or `ze` also depend on the next word. [L]
- The past tense and adjectives show the gender of the reader: not `Zapomniałeś hasła?` but `Nie pamiętasz hasła?`; not `Czy jesteś pewien` but `Czy na pewno`. [G, G2 for neutral forms; L]
- The same for a name: not `{name} dodał zdjęcie` but `Użytkownik {name} dodał zdjęcie`, where the verb agrees with the noun. [L]
- `Brak` and `nie ma` take the genitive: `Brak nowych wiadomości`. [L]
- Often a fifth to a third longer than English. [J]

## Ask a native speaker
ty or Pan/Pani; `Twój` or `twój`; `link` or `odnośnik`; tone of errors.

## What the scripts apply for this locale
`qa_check.py`: numbers, decimal comma, the plural branches of CLDR. `l10n_language.py look`: other quotation marks, `nie` apart from a participle, missing commas and Polish letters, `1 plików`, `5 pliki`, endings in brackets, forms that show the gender of the reader, capitals, `pomyślnie`; `drift`: ty and Pan/Pani. Cases, aspect and no-break spaces are read.
