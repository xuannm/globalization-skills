# es-ES locale pack (Spain)

Meaning of the marks [C] [S] [G] [L] [J] and which status is possible: `_template.md`. Confirmed by a person: none.
**[C]** CLDR 48, formatted by ICU 78. **[G]** Mozilla style guide es-ES, https://mozilla-l10n.github.io/styleguides/es-ES/. **[G2]** Mozilla Hispano, guide for its site, https://github.com/mozilla-l10n/styleguides/blob/main/docs/es/ff.md. All read December 2026. No official orthography was read: such lines are [L].

## Form of address and sentence form
- **tú** or **usted**, one of them, or sentences without a person. Mozilla has all three: usted or impersonal in the product [G], tú on its sites [G, G2]. The project decides; without an answer tú for a consumer product, and say so. [J]
- Several persons: `vosotros` in Spain, `ustedes` in Latin America. [L]
- Buttons: infinitive without article: `Guardar cambios`. Titles of tasks in the infinitive, not the gerund: `Personalizar el escritorio`, not `Personalizando`. [G for titles, L]
- States: participle that agrees with its noun: `Wifi desactivado`, `Cámara desactivada`. A lone "Off" needs its noun. [L]

## By kind of text
| Kind | Source | Good | Weak | Why |
|---|---|---|---|---|
| Button | Save changes | Guardar cambios | Guarde los cambios | infinitive, no article |
| State | Signed in | Sesión iniciada | Estás logueado | no gender of the reader, no borrowed verb |
| Progress | Downloading… | Descargando… | Está siendo descargado | short gerund is right here |
| Error | Couldn't save. Check your connection. | No se han guardado los cambios. Comprueba la conexión a internet. | ¡Ups! Algo salió mal. | what failed and what helps |
| Warning | This permanently deletes your account. | La cuenta se eliminará definitivamente. Esta acción no se puede deshacer. | Esto eliminará permanentemente tu cuenta. | "esto" as an actor copies the English |
| Form field | Email address | Correo electrónico | Dirección de email | [G2] prefers the Spanish word |
| Form help | At least 8 characters | 8 caracteres como mínimo | Al menos 8 carácteres | the plural is caracteres, without accent |
| Question | Delete 3 photos? | ¿Eliminar 3 fotos? | Eliminar 3 fotos? | the opening mark |
| Notification | Your order has shipped | Tu pedido está en camino | Tu orden ha sido enviada | in Spain an order of goods is a pedido |

## Spelling and punctuation
- `¿ … ?` and `¡ … !`, opening and closing. [L] Commas and full stops stand outside brackets and quotation marks. [G]
- Capitals only for the first word and names, never for each word [G, G2]; languages, nationalities [G2], months and weekdays in small letters [L]. Capitals keep their accents. [G]
- Quotation marks « » in print, “ ” on many screens; one form for the project. [J]
- `solo`, `este` without accent; `más`, `sí`, `tú` with it where the meaning asks. [L]
- `y` becomes `e` before an i sound, `o` becomes `u` before an o sound: watch a variable after them. [L]

## Numbers, units, time
- `1.234.567,5`, four digits without a point: `1234,5`. `80 %`, `21,5 °C`, `21,5 kg`, `1250,00 €`, with a no-break space. [C]
- `21/12/2026`, `21 de diciembre de 2026`, `14:30`. [C; four digits of the year in the short date J]
- Plural has `one`, `many`, `other`; `many` is for millions (`1 millón de archivos`). [C]

## Wording
- Spain: `ordenador`, `móvil`, `vale`, `coger`. Latin America: `computadora`, `celular`, and `coger` is vulgar in several countries. [L]
- Latin America is no copy of this pack. es-MX writes `1,234,567.5`, `80%`, `$1,250.00`, `2:30 p.m.`; other countries again differ. [C]
- Spanish word before a loanword that is not needed. [G2] `internet` in small letters; `wifi`. [L]

## Signs of a translated text
| Sign | Sounds translated | Written here |
|---|---|---|
| ser with participle for a passive | El archivo ha sido guardado. | Se ha guardado el archivo. |
| con éxito, exitosamente | La aplicación se ha actualizado con éxito. | La aplicación se ha actualizado. |
| por favor in every request | Por favor, introduce tu contraseña. | Introduce tu contraseña. |
| "your" before every noun | Protege tu teléfono con tu huella | Protege el teléfono con la huella |
| a gerund as a title [G] | Cambiando la contraseña | Cambiar la contraseña |
| a false friend | Aplicar para una cuenta | Solicitar una cuenta |
| capitals in each word | Ajustes De La Cuenta | Ajustes de la cuenta |
| "this" as subject | Esto borrará tus fotos. | Se borrarán tus fotos. |

`tu` is right where the thing could belong to somebody else. Basis: [J] except where marked. A sign is a place to look, no fault by itself.

## Points easily missed when translating into Spanish
- Articles, adjectives and participles agree. Before a variable write a noun: `Se eliminará el archivo {name}`. [L]
- Avoid forms that show the gender of the reader: `Te damos la bienvenida`, not `Bienvenido`. [J]
- About a quarter longer than English. [J]

## Ask a native speaker
tú or usted; one Spanish for all countries or several; tone of errors.

## What the scripts apply for this locale
`qa_check.py`: numbers, plural branches. `l10n_language.py look`: missing `¿` `¡`, weekdays and months with a capital, words of the other side of the ocean, `con éxito`, no space before %; `drift`: tú and usted.
