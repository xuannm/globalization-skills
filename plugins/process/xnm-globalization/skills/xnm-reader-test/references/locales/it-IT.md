# it-IT locale pack (Italy)

Meaning of the marks [C] [S] [G] [L] [J] and which status is possible: `_template.md`. Confirmed by a person: none.
**[C]** CLDR 48, formatted by ICU 78. **[G]** Mozilla style guide Italian, https://mozilla-l10n.github.io/styleguides/it/ (read December 2026). Its impersonal style is that of classic software; many consumer products say tu.

## Form of address and sentence form
- Choose one: **impersonal** (`Controllare la connessione`), as the guide asks [G], or **tu** (`Controlla la connessione`), warmer. [J] `Lei` in formal services. [L] Without an answer: tu for a consumer product, impersonal for tools, and say so. [J]
- Buttons: imperative, second person, without article: `Salva modifiche`, `Annulla`. [G]
- Titles of windows: noun of the action: `Creazione account`. [G]
- Progress: noun with `in corso`: `Caricamento in corso…`. [G]
- States: participle that agrees with its noun: `Profilo salvato`, `Rete disattivata`. [L]

## By kind of text
| Kind | Source | Good | Weak | Why |
|---|---|---|---|---|
| Button | Save changes | Salva modifiche | Salvare le modifiche | imperative, no article [G] |
| State | Off (camera) | Disattivata | Spegni | agrees with its noun; the imperative is a command |
| Progress | Downloading… | Download in corso… | Scaricando… | a lone gerund is not used so [G] |
| Error | Couldn't save. Check your connection. | Impossibile salvare le modifiche. Controlla la connessione. | Oops! Qualcosa è andato storto! | what failed and what helps; no emphasis [G] |
| Warning | This permanently deletes your account. | L’account verrà eliminato definitivamente. L’operazione non può essere annullata. | Questo eliminerà permanentemente il tuo account. | "questo" as an actor copies the English |
| Form help | At least 8 characters | Almeno 8 caratteri | Minimo 8 personaggi | false friend |
| Question | Delete 3 photos? | Eliminare 3 foto? | Si è sicuri di voler eliminare 3 foto? | the short question is enough [G] |
| Notification | Your order has shipped | Il tuo ordine è stato spedito | Il tuo ordine è stato spedito con successo | "con successo" adds nothing |

## Spelling and punctuation
- Capital only for the first word and names, no English title case. [G] Months and weekdays in small letters. [L]
- Accents: `è`, `più`, `può`, `già`, `perché` (acute), `cioè` (grave). `È` with its accent, not `E'`. [L]
- Apostrophe ’ after elision: `l’app`, `un’immagine`, but `un account`. [L]
- Quotation marks “ ” or « », one form for the project. [J] No exclamation mark for emphasis. [G]

## Numbers, units, time
- `1.234.567,5`, four digits without a point: `1234,5`. `80%` without space, `21,5 °C`, `21,5 kg`, `1250,00 €`. [C]
- `21/12/2026`, `21 dicembre 2026`, `14:30`. [C; four digits of the year in the short date J]
- Plural `one`, `many`, `other`; `many` for millions. Ordinals `many` for 8, 11, 80, 800, others `other`. [C]

## Wording
- Loanwords stay: `file`, `browser`, `server`, `cookie`, `menu`; and they have no plural s: `3 file`, `i cookie`. [G]
- `clic`, `fare clic`, not `click`, `cliccare`. `accesso` for login, `cartella` for directory. [G]
- `eventualmente` is "if need be", `attualmente` is "at present", `sensibile` is "sensitive" (of people; data are `riservati` or, in law, `sensibili`). [L]

## Signs of a translated text
| Sign | Sounds translated | Written here |
|---|---|---|
| con successo | L’app è stata aggiornata con successo. | App aggiornata |
| si prega di, per favore [G] | Si prega di inserire la password. | Inserisci la password. |
| Si è sicuri di [G] | Si è sicuri di voler uscire? | Uscire? |
| "your" before every noun | Proteggi il tuo telefono con la tua impronta | Proteggi il telefono con l’impronta |
| the program as a person [G] | L’app eliminerà i dati. | I dati verranno eliminati. |
| a plural s [G] | Scarica i files | Scarica i file |
| a passive with da | La foto è stata eliminata dall’amministratore. | L’amministratore ha eliminato la foto. |

`tuo` is right where the thing could belong to somebody else. Basis: [J] except where marked. A sign is a place to look, no fault by itself.

## Points easily missed when translating into Italian
- Article and preposition depend on the next letter: `il file`, `lo schermo`, `l’app`, `nello`, `dell’`. Before a variable write a known noun or a colon: `Elimina file: {name}`. [L]
- Avoid forms that show the gender of the reader: `Accesso effettuato`, not `Sei connesso`. [J]
- About a quarter longer than English. [J]

## Ask a native speaker
tu or impersonal; loanword or Italian word for new terms; tone of notifications.

## What the scripts apply for this locale
`qa_check.py`: numbers, plural branches. `l10n_language.py look`: lost accents, `con successo`, `si prega di`, `si è sicuri di`, plural s on common loanwords; `drift`: tu and Lei.
