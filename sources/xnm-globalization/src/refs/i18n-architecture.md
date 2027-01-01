# Architecture: decisions that are dear to change later

Basis of a line: a name in brackets is a source of the list at the end, all read 2026-12-30. [R] was run for this page, with the version named. [P] is practice: a good start, to be weighed against the project. What the project has decided goes before all of them.

**Contents:** Decide these first · Keys · A message is a whole sentence · MessageFormat 1 or 2 · Which language · When a text is missing · Loading · Addresses and search engines · Beyond the screen · Adding a language: what has to be a line in a file, not work in the code

## Decide these first
| Decision | Start from | Decide otherwise when |
|---|---|---|
| Where the text lives | resource files beside the code, one for each language and area | non-developers change texts daily: a translation system that writes the same files by pull request [P] |
| Format of a message | what the platform reads by itself: String Catalog, `strings.xml`, ARB, Qt TS; on the web ICU MessageFormat 1 or i18next | see "MessageFormat 1 or 2" |
| Key | a name for place and role, not the English text | small product in one language pair, or a platform whose tool extracts the source text (Apple, Qt) |
| Language | a setting of its own, apart from country, currency, time zone and units | never |
| Address of a page | a path for each language, `/de/preise` | one country, one language: own domain [Google-sites] |
| When a text is missing | the chain of the language, then the source language, and a report | risk 1 text: do not show the feature, or block the release |

## Keys
- `area.screen.element.role`: `checkout.payment.pay_button.label`. The role says how it is translated: label, title, body, error, hint, a11y. [P]
- **One key, one place in meaning.** "Open" on a button and "Open" as a state are two keys. Two identical texts with the same role in one area may share one. [P]
- Never build a key from pieces: `t('status.' + code)` hides the text from every tool that looks for unused and missing keys. Write a table from code to key, with a branch for unknown codes. [P]
- A new meaning is a new key. Only a correction keeps the key. Variables added, keys renamed, split or moved, another form or library: `i18n-change.md`. [P]
- Each key carries a note: where it stands, who acts, what a variable holds with an example, the greatest length with its reason. Without it a translator guesses. FormatJS, ARB, Android, Apple and Qt all have a place for it.
- Remove a key one release after its last use: installed apps still ask for it. Which keys the code asks for: `i18n_check.py keys`. [P]

## A message is a whole sentence
- Variables have names (`{userName}`), or numbers where the platform only knows numbers (`%1$s`). They may change places.
- Plural and choice stand **inside** the message and enclose the whole sentence, not one word in it: the verb and adjective change too.
- Plural by category (`one`, `few`, `many`, `other`), never `n == 1`. `one` is not the number 1: in French it holds 0 and 1.5, in Russian 21. Put the number into every form; for a text of its own at 0 or 1 use `=0`, `=1`. [CLDR]
- Forms by language: 1 in Japanese, Vietnamese, Thai; 2 in English, German; 3 in Romanian; 4 in Polish, Russian, Czech; 6 in Arabic, Welsh. French, Spanish, Italian and Portuguese have a further `many` for round millions. [R: Node 22, CLDR 48]
- **The form is chosen by the number as it is shown, not as it is stored.** In English `1.0` takes `other`: "1.0 stars", and 1.04 shown as "1" takes `one`. Hand the same options for digits to both (`new Intl.PluralRules(l, {minimumFractionDigits: 1})`), or round first. Ranges ("1–2 days") have a rule of their own: `selectRange`; Dutch takes `one` for 0–1, English `other`. [R]
- Order words (1st, 2nd) are another set: `selectordinal`.
- Markup in a text is a named tag (`<link>terms</link>`) that the code fills. No HTML from a translation goes to the page unchecked: it is input from outside.
- The value of a variable is a number, a date or a name. A translated word as a variable (`Delete {objectType}`) breaks gender, case and article: one message for each object, or a choice inside.
- **Names of branches are code.** `select, male {…}` translated to `männlich {…}` shows `other` to everybody, without an error. [R] `other` in a choice about people is the wording for everybody else and for "not known".
- **A name or title in a sentence** may need an ending (Finnish, Polish, Turkish) or a particle that depends on its last sound (Korean). Code seldom adds it rightly. Write so that it stays as it is: a noun before it that takes the ending ("the file {name}"), or a label ("File: {name}"). [P]
- Two things that decide: the choice outside, plural inside, whole sentences in each. Count the readings in the language with most forms: gender × two numbers in Arabic is 3 × 6 × 6. Above about a dozen, make two sentences or two keys. [P]

## MessageFormat 1 or 2
State on 2026-12-30: the syntax of MessageFormat 2 is final since CLDR 47 (March 2025) and stands under a promise of stability; single functions are still marked draft. [MF2] ICU4J has it as draft API, ICU4C as technology preview (ICU 78). [ICU78] `Intl.MessageFormat` is at stage 1 of TC39: no browser has it. [TC39] The npm package `messageformat` 4 runs it. [R]

- **New product today:** the format of the platform, or MessageFormat 1 on the web. Tools, translators and checks know it. [P]
- **MessageFormat 2** pays when messages combine several choices or one source feeds many platforms, and when the translation system in use reads and writes it. Ask the supplier for a file with plural in and out, before deciding. [P]
- To keep the way open: all calls go through one function of the project (`t(key, values)`), no message is put together in code, values are typed.

```text
MF1  {count, plural, =0 {Your cart is empty.} one {# item in your cart.} other {# items in your cart.}}

MF2  .input {$count :number}
     .match $count
     0   {{Your cart is empty.}}
     one {{{$count} item in your cart.}}
     *   {{{$count} items in your cart.}}
```
Both give the same three texts. [R: intl-messageformat 13.1, messageformat 4.1] In MF1 an apostrophe before a brace, or before a tag in FormatJS, starts quoted text: `Don't open '{'x'}'`. French and Italian fall into it: `d'{name}` prints `d{name}`, without an error; write `d’{name}`. Flutter takes it as a letter unless `use-escaping` is on. [R: FormatJS, ICU4J; Flutter from its documentation] Java's own `java.text.MessageFormat` swallows every single one: `It's {0}` prints `Its {0}`; write `It''s`. [R: Java 21]

## Which language
Order: what the address says, what the person chose and saved, the list of the system or browser, the default. The country of the IP address says nothing about language. [P]

- Use tags of BCP 47: `pt-BR`, `zh-Hant`, `sr-Latn`. Script where a language has two, region only where texts differ.
- **Plain cutting of the tag is not enough.** RFC 4647 "lookup" takes parts off the end: `zh-TW`, `zh`, default. [RFC4647] Somebody from Taiwan gets English although `zh-Hant` is there. Match with CLDR data instead: `@formatjs/intl-localematcher` and ICU `LocaleMatcher` give `zh-Hant` for `zh-TW`, `pt-PT` for `pt-AO`, `es-419` for `es-MX`. [R] With Babel `negotiate_locale(['zh_TW'], ['zh_Hant'])` finds nothing: map such pairs by hand. [R: Babel 2.19]
- **The same matchers also choose a neighbour:** with only English and Spanish on offer, `ca` and `eu` get Spanish; `br` gets French, `pt-PT` gets `pt-BR`. `uk` does not get Russian. [R: FormatJS, ICU4J 78] That is a guess about people, made by a table. If the language found is another than the one asked for, go on to the next one the person named; if there is none, decide it for each pair with the market, and show the choice of language at once.
- Android 7 and later never falls back across scripts, and reads a folder `values-zh` as Simplified: use `values-b+zh+Hans` and `values-b+zh+Hant`. [Android-res]
- The choice of the person is saved in the account, and in a cookie or on the device before sign-in. It holds for mail, push and support too.
- Changing the language keeps page, input and scroll position.

## When a text is missing
1. A chain for each language, written down: `pt-AO`, `pt-PT`, `pt`, source language. Never from one script to another. Never through a language chosen only because it is near (`uk` to `ru`): ask the market. [P]
2. **An empty text is a missing text.** i18next shows it as empty unless `returnEmptyString: false`. [R: i18next 27]
3. A key never reaches the screen. In development it is loud, in the product the source text stands there and a report is sent: key, language, version, no user data.
4. **The reserve text is formatted by its own language.** English put into the Japanese file, or merged into it at build or load, is read with Japanese rules: "1 files". Let the library fall back (FormatJS `defaultMessage`, i18next `fallbackLng`: "1 file"), or keep the language beside the text. [R: FormatJS, ICU4J, i18next]
5. Text that came by fallback stands in another language than the page: mark it (`lang="en"`), or a screen reader reads it with the wrong voice.
6. **Java:** `ResourceBundle.getBundle` asks for the language of the **server** before the base file. French wanted, server German: German appears. Use `ResourceBundle.Control.getNoFallbackControl(...)`. [R: Java 21]

## Loading
- Only the current language, split by area of the product; the rest on demand. All languages in one bundle costs every user. [P]
- On the server the page is rendered in the right language at once. Text that changes after loading is a fault for people and search engines.
- Server and browser must format alike: same language, **same time zone**, same generation of CLDR data; otherwise the two renderings differ. Give the time zone explicitly.
- Texts delivered apart from the app need: a version, a check of the message format before they go live, the shipped file as reserve, a way back. A placeholder more than the app knows is a crash on some platforms.
- A cache key holds the language. If one address answers in several languages, send `Vary: Accept-Language`; better, one address for each.

## Addresses and search engines
- Each language has its own address; not a cookie, not a guess from the browser. The crawler mostly comes from the USA and sends no `Accept-Language`. [Google-sites]
- No automatic forwarding by guessed language. Offer the other version with a visible link. [Google-sites] For `/` alone, a page with a choice or `x-default`.
- `hreflang`: every version names **all** versions **and itself**, with full addresses, and all name each other, or the links are ignored. Language in two letters, optional script or country: `de`, `de-AT`, `zh-Hant`. Not `en-UK`, `EU`, a country alone, or `es-419`. HTML, HTTP header or sitemap: one is enough. [Google-hreflang]
- `canonical` stays inside the language.
- `<html lang>` and `dir` for people and screen readers; search engines read the visible text. [Google-hreflang]
- Do not publish a language in which only menu and footer are translated. [Google-sites]
- Built pages: `python scripts/i18n_check.py pages dist/ --base https://example.com`.

## Beyond the screen
| Place | What goes wrong |
|---|---|
| Errors of an interface (API) | send a code and values, not a sentence; the client has the text. If a sentence must come from the server, `Accept-Language` in, `Content-Language` out |
| Mail, push, SMS, PDF | made hours later on a server without a user: language, time zone and country are stored with the order, not read from the server |
| Push while the app sleeps | send key and values (`loc-key` on Apple platforms, `body_loc_key` with FCM) or text in the stored language. An older app does not know a new key |
| Logs, metrics, file names, protocols, SQL | never in the language of the user. Name the neutral one: `Locale.ROOT`, `en_US_POSIX`, `C` |
| Content that people or editors write | needs a language field for each entry and its own fallback; it is not in the resource files |

## Adding a language: what has to be a line in a file, not work in the code
List of languages with own name, direction, fallback and state (`off`, `internal`, `on`) in **one** place; everything else reads it: router, picker, `hreflang`, build, checks. Test: a pseudo language can be added in ten minutes without touching a screen. If not, that is the first repair.

## Sources
[CLDR] https://cldr.unicode.org/index/cldr-spec/plural-rules · [MF2] https://www.unicode.org/reports/tr35/tr35-messageFormat.html and https://blog.unicode.org/2025/03/unicode-cldr-47-release-messageformat-2.html · [ICU78] https://unicode-org.github.io/icu/download/78.html · [TC39] https://github.com/tc39/proposal-intl-messageformat · [RFC4647] https://www.rfc-editor.org/rfc/rfc4647 · [Android-res] https://developer.android.com/guide/topics/resources/multilingual-support · [Google-sites] https://developers.google.com/search/docs/specialty/international/managing-multi-regional-sites · [Google-hreflang] https://developers.google.com/search/docs/specialty/international/localized-versions
