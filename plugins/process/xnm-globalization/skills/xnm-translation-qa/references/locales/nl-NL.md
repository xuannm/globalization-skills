# nl-NL locale pack (Netherlands, with what changes for Flanders)

Meaning of the marks [C] [S] [G] [L] [J] and which status is possible: `_template.md`. Confirmed by a person: none.
**[C]** CLDR 48, formatted by ICU 78. **[S]** Leidraad of the Taalunie, as published in the Staatscourant 2006, 49, https://zoek.officielebekendmakingen.nl/stcrt-2006-49-p12-SC73416.pdf (read in parts). **[S2]** Flemish government, De regels op een rij: Spelling, with the mark "Officiële spelling" and after the word list of 2015, https://publicaties.vlaanderen.be/view-file/51624 (read in parts). **[G]** Onze Taal, https://onzetaal.nl/taalloket/tijden-noteren and https://onzetaal.nl/taalloket/datumnotatie. **[G2]** Team Taaladvies, Flemish government, pages gradenteken-spatie, eenheden-en-symbolen-spatie and, under woordgebruik/standaardtaal, standaardtaal-verschillen-tussen-belgie-en-nederland of https://www.vlaanderen.be/team-taaladvies/taaladviezen/; https://www.vlaanderen.be/taaladvies/taaladviezen/euro-eur-eu; https://www.vlaanderen.be/intern/werkplek/ondersteuning/heerlijk-helder/u-of-je. **[G3]** Proton, https://localize.proton.me/t/guidance-for-dutch/122. **[G4]** Unbabel, https://help.unbabel.com/hc/en-us/articles/360006354814-Language-Guidelines-Dutch. **[G5]** IPLO, Dutch government, https://iplo.nl/digitaal-stelsel/toepasbare-regels/maken-testen/schrijfwijzer/juiste-spelling-interpunctie/. All read January 2027. The pages of taaladvies.net and woordenlijst.org were not read.

## Form of address and sentence form
- **je** or **u**: one of them in the whole product. [G2] Proton takes u [G3], many consumer products je. The project decides; without an answer je for a consumer product, u for a bank or an authority, and say so. [J]
- Possessives follow: `je` or `jouw`, `uw`. [G2] `je` is the plain form; `jij`, `jou`, `jouw` only with stress. [G2] `u`, `uw` in small letters. [S2, G3]
- Buttons and commands: infinitive, object first: `Wijzigingen opslaan`, `Annuleren`. This needs no address at all. [J]
- States: participle or adjective: `Ingelogd`, `Uit`, `Verbonden`. [J]
- Instructions in a sentence: imperative, the stem of the verb: `Controleer de verbinding`. Separable verbs split: `Log in`, `Meld je aan`, `Vul je naam in`. [L]

## By kind of text
| Kind | Source | Good | Weak | Why |
|---|---|---|---|---|
| Button | Save changes | Wijzigingen opslaan | Sla wijzigingen op | infinitive, object first |
| State | Signed in | Ingelogd | Je bent succesvol ingelogd | a state needs no sentence and no "successfully" |
| Progress | Downloading… | Bezig met downloaden… | Downloaden… | the infinitive alone reads as the button; fine beside a moving bar |
| Error | Couldn't save. Check your connection. | De wijzigingen zijn niet opgeslagen. Controleer je internetverbinding. | Oeps! Er ging iets mis. | what failed and what helps |
| Warning | This permanently deletes your account. | Je account wordt definitief verwijderd. Dit kan niet ongedaan worden gemaakt. | Dit zal je account permanent verwijderen. | "dit zal" copies the English; "permanent" is lasting, not final |
| Form field | Email address | E-mailadres | Email adres | one word, with the hyphen of e-mail |
| Form help | At least 8 characters | Minimaal 8 tekens | Tenminste 8 karakters | false friend; "ten minste" is two words |
| Question | Delete 3 photos? | 3 foto's verwijderen? | Weet je zeker dat je 3 foto's wilt verwijderen? | short, and the verb is seen sooner |
| Notification | Your order has shipped | Je bestelling is onderweg | Je order is verscheept | "verscheept" means by ship |

## Spelling and punctuation
- Compounds are one word, those with English parts too: `accountinstellingen`, `internetverbinding`. [S 6.2, 12.1] Never a space.
- A hyphen where vowels clash (`foto-upload`, `radio-uitzending`), with letters, digits and initialisms (`e-mail`, `pdf-bestand`, `24-uursservice`); allowed where a long word is hard to read. [S 6.3, 7.2; S2]
- Plural with `'s` only after a long vowel written with one letter: `foto's`, `pagina's`, `menu's`, `baby's`; and after initialisms: `pdf's`. Not after other endings: `accounts`, `updates`, `apps`, `cookies`, `cafés`, `cadeaus`. [S 13.2, S2; L for the examples]
- Trema where vowels clash inside one word: `geüpload`, `reünie`, `tweeën`. [S 7.2]
- English verbs take Dutch endings on the English stem: `downloaden, gedownload`; `updaten, geüpdatet`; `upgraden, geüpgraded`. [S 12.2, S2; L for updaten]
- No -t before `je` or `jij` as subject: `Heb je …?`, `Word je …?`; but `Wordt je account …?`, where the account is the subject. [S2]
- Capitals for the first word and names only, no title case. [G3] Languages take a capital (`het Nederlands`), days and months do not (`maandag`, `mei`). [S 16.3, 16.4] `IJ` is one letter: `IJsland`, and `IJs` at the start. [S2]
- Quotation marks: “ ” [G3], or ‘ ’ for names and mentions [G4]. One form in the project. `één` with accents where it means the number. [G4]

## Numbers, units, time
- `1.234.567,5`, four digits with the point too: `1.234,5`. `80%`, `21,5°C`, `21,5 kg`, `€ 1.250,00`. [C] After `€` stands a no-break space; before a unit in your own texts too. [G3]
- **%**: no space. [C, G3, G4] Scientific texts put one. [G4]
- **°C**: CLDR writes no space; ISO asks for one, `21,5 °C`, above all in technical texts. In other texts both are accepted. [G2] Units: a space, `30 cm`; none inside a compound, `12V-lader`. [G2]
- **Money**: sign first, then a space. [C, G2, G5] Whole amounts often end in `,-` in the Netherlands: `€ 30,-`, less so in Belgium. [G2]
- **Time**: CLDR writes `14:30`, fit for clocks, lists and tables. [C, G] In a sentence Onze Taal prefers `14.30 uur`, with a point. [G]
- `21-12-2026`, `21 december 2026`. [C] CLDR keeps the zero, `01-01-2027`; without it is as correct and somewhat more usual. [G]
- "Billion" is `miljard`, "trillion" `biljoen`. [G4]

Plural:

| Branch | Numbers | Text for "files" | Note |
|---|---|---|---|
| one | 1 | {count} bestand | the verb is singular: `1 bestand is verwijderd` |
| other | 0, 2 to 999, 1000, 1000000 | {count} bestanden | `0 bestanden`; `Geen bestanden` in a branch `=0` reads better [J] |

[C for the branches, L for the forms] After a number these stay singular: `euro`, `uur`, `jaar`, `kilo`, `keer`: `3 uur`, `5 euro`. These do not: `3 dagen`, `5 minuten`, `2 weken`, `6 maanden`. [L] Most nouns take -en (`bestanden`, `berichten`), those in -el, -en, -er, -je and most loanwords -s (`sleutels`, `computers`, `berichtjes`, `links`). [L]

## Wording
- Loanwords that everybody uses stay: `app`, `account`, `update`, `downloaden`. Dutch where the word is alive: `instellingen`, `wachtwoord`, `bestand`, `map`, `scherm`. [J]
- False friends: `eventueel` is "possibly" ("eventually": `uiteindelijk`); `actueel` is "current" ("actual": `werkelijk`); `controleren` is "check" ("control": `beheren`, `bedienen`); `karakter` is "nature" ("character" typed: `teken`). [L] "Apply for" is `aanvragen`, "apply" on a button `Toepassen`. [L]
- For a person not known avoid `hij` and `zijn`: plural, or the name again. [J]
- **Flanders, nl-BE**: same spelling, mostly the same words; choose a word that both use. [G2] Dates `21/12/2026`. [C] `gsm` for `mobiel`, postcodes of four digits without letters. [L] `'s middags` is around noon in Belgium, the whole afternoon in the Netherlands: write the hour. [G2]

## Signs of a translated text
| Sign | Sounds translated | Written here |
|---|---|---|
| succesvol for every success | De app is succesvol bijgewerkt. | De app is bijgewerkt. |
| alsjeblieft, alstublieft in instructions | Voer alsjeblieft je wachtwoord in. | Voer je wachtwoord in. |
| "will" as zullen | We zullen je een e-mail sturen. | We sturen je een e-mail. |
| "this" as subject | Dit zal al je foto's verwijderen. | Hiermee verwijder je al je foto's. |
| a passive that names who did it | De foto is verwijderd door de beheerder. | De beheerder heeft de foto verwijderd. |
| "once" as eenmaal | Eenmaal opgeslagen, verschijnt het bestand hier. | Zodra het bestand is opgeslagen, zie je het hier. |
| the -ing title as a noun | Het wijzigen van je wachtwoord | Wachtwoord wijzigen |
| "make sense" | Dat maakt geen zin. | Dat is niet logisch. |

`succesvol` is right as a plain adjective: `een succesvol bedrijf`. `je` before a noun is usual in Dutch and no sign by itself. Basis: [J] except that `maakt geen zin` is no Dutch idiom [L]. A sign is a place to look, no fault by itself.

## Points easily missed when translating into Dutch
- **de or het** decides `deze/dit`, `die/dat`, `welke/welk` and the adjective: `een nieuw bestand`, `een nieuwe map`. Before a variable write the noun that carries them: `Bestand {name} verwijderen?`, `in de map {folder}`. Never `de {name}`. [L]
- **Order**: the verb is second in a main clause, also after an opening part: `Na de update start het apparaat opnieuw.` In a subordinate clause it goes to the end: `als je het apparaat uitschakelt`. [L]
- **Separable verbs**: one word as infinitive and participle, `inloggen`, `ingelogd`; two in the imperative, `Log in`; with te in between, `om in te loggen`. [L]
- The plural changes the verb too: `{count, plural, one {# bestand is verwijderd} other {# bestanden zijn verwijderd}}`. [L]
- A name in the genitive: `Anna's foto's`, but `Max' foto's`. Before a variable use van: `De foto's van {name}`. [L]
- A quarter to a third longer than English, with long words that do not wrap. [J]

## Ask a native speaker
je or u for this brand; `inloggen` or `aanmelden`; which English words stay; tone of errors; one Dutch for both countries or two.

## What the scripts apply for this locale
`qa_check.py`: decimal comma, numbers, plural branches. `l10n_language.py look`: common compounds in two words, `email`, `fotos` and `app's`, `geupdate`, `wordt jij`, `Ijsland`, months with a capital, `succesvol`, `karakters` in a length; `drift`: je and u. Articles, verb order and -d or -t are read.
