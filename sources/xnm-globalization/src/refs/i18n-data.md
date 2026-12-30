# Data: time, order, search, letters, names, money

Basis of a line as in `i18n-architecture.md`: a source in brackets, all read 2026-12-30; [R] run for this page with Node 22 (CLDR 48), PostgreSQL 16 or the tool named; [P] practice.

The rule behind all of it: **store the value, format at the edge.** A formatted text is never stored, compared, sorted, parsed or sent to another system.

## Time
Ask first what kind of time it is. Most faults come from storing one kind as another. [W3C-time]

| Kind | Example | Store | Show |
|---|---|---|---|
| Something happened | paid, signed in, sensor value | instant in UTC | in the zone of the reader |
| Something will happen at a place | appointment, departure, shop opens | local date and time **and** the zone name (`Europe/Berlin`); the instant beside it only as a computed index | in the zone of the place, named if the reader is elsewhere |
| A day, no moment | birthday, holiday, invoice date | date alone | unchanged everywhere |
| A length | 90 minutes, 3 days | number and unit | unit format |

- An offset (`+02:00`) is no zone: it does not know when the clock changes. [W3C-time]
- **Future appointments in UTC alone go wrong** when a country changes its rules: nine o'clock becomes eight or ten. Keep local time and zone, compute the instant again after an update of the zone data. [W3C-time]
- **A day has not always 24 hours.** 28 March 2026, 9:00 in Berlin plus 24 hours is 10:00, plus one day is 9:00. [R] The same in PostgreSQL: `+ interval '1 day'` follows the zone **of the session**; in a session on UTC the same line gives 10:00 Berlin time. [R]
- **A date alone read as an instant loses a day.** `new Date("2026-03-01")` is midnight UTC: in New York it shows 28 February. [R] Keep it a date (`Temporal.PlainDate`, `LocalDate`, `DATE`) or format with `timeZone: "UTC"`.
- An hour that does not exist (2:30 in the night when clocks go forward) and one that exists twice need a decision; libraries take one silently.
- `Temporal` in browsers: Chrome 144, Edge 144, Firefox 139; not in a released Safari in November 2026. [Temporal] Load a polyfill until then.
- First day of the week, weekend, 12 or 24 hours and the calendar come from the market. Where the CLDR has no weekend of its own for a country, a library answers Saturday and Sunday, which is wrong for Bangladesh, the Maldives and others: `l10n_market.py show BD` names the corrected value and its source. `th-TH` formats with Buddhist years, `fa-IR` with the Persian calendar, unless told otherwise: ask the market, and set `calendar` where a contract needs the Gregorian one. [R]

## Order and search
- Sorting by code puts `Z` before `a` and `ä` after `z`. The order belongs to the language: `ä` stands beside `a` in German and after `z` in Swedish; in Vietnamese an a with breve or circumflex and a d with bar are letters of their own. [R] Sort with a collator of the reader's language; `numeric` puts "File 2" before "File 10".
- Sort where the pages are cut. Sorting page 1 in the browser after the database cut by another order loses and repeats entries.
- **Search** forgives more than sorting: case, accents, width of letters. People type `sao paulo` and `muller`. But a match without accents joins different words; show exact matches first. [P]
- In code, comparing two texts for people: normalise to NFC, then a collator. `é` is one code point or two, and the two are not equal. [R]
- A collator for search is not enough for "contains": keep a folded search column, or a search engine with an analyser for each language. Thai, Chinese and Japanese have no spaces: words need `Intl.Segmenter`, ICU or the analyser.

```sql
-- PostgreSQL 16, run
CREATE COLLATION de_num (provider = icu, locale = 'de-u-kn');
SELECT name FROM place ORDER BY name COLLATE de_num;            -- anna, Ärzte, File 2, File 10, São Paulo, Zoe

CREATE COLLATION search_base (provider = icu, locale = 'und-u-ks-level1', deterministic = false);
SELECT 'São Paulo' = 'sao paulo' COLLATE search_base;               -- true
```
A collation that is not deterministic is refused by `LIKE` in version 16; use it for equality. [R] After an update of the operating system or ICU the order can change under an index: rebuild the indexes, then `ALTER COLLATION … REFRESH VERSION`. [PG]

## Letters and length
| "👨‍👩‍👧‍👦" is | |
|---|---|
| 1 | sign for a person (grapheme) |
| 7 | code points: Python `len`, PostgreSQL `length` |
| 11 | UTF-16 units: JavaScript, Java, Kotlin, C#, Dart `.length` |
| 25 | bytes in UTF-8 |

[R] Therefore:
- Say which one a limit means. Counter on the screen: graphemes. Column: code points or bytes, with room. The two are checked apart, and the server does not cut in silence.
- Cut by layout (`text-overflow`, `maxLines`). If code must cut, cut between graphemes:
```js
export function clip(text, max, locale) {            // run
  const g = [...new Intl.Segmenter(locale, { granularity: "grapheme" }).segment(text)];
  return g.length <= max ? text : g.slice(0, max - 1).map((s) => s.segment).join("") + "…";
}
```
- UTF-8 from end to end: file, compiler, HTTP header, connection and column. In MySQL `utf8` holds three bytes only: `utf8mb4`. CSV for Excel needs a byte order mark, JSON must not have one.
- Normalise input to NFC once, at the border. Do not normalise passwords, signatures or identifiers of other systems in secret.
- **Capitals:** `"title".toUpperCase()` on a Turkish system gives `TİTLE` in Java and a lookup fails. Code compares with `Locale.ROOT`; text for people uses the language, or no change of case at all. `ß` becomes `SS`: the length changes. [R]
- Digits: `ar-EG` writes ١٢٣. Read input in both forms; for machines format with the neutral language. [R]

## Names, addresses, telephone
- **One field for the full name** unless the parts are needed; a second, "What should we call you?", where people are addressed. [W3C-names]
- If parts are needed: "Given name" and "Family name", not first and last; family name not required; no rule for letters, length, capitals or a single letter. Do not turn names into capitals. [W3C-names]
- Address: fields, order, labels and which are required come from the country (open data: libaddressinput). Not every country has postcodes, and they can hold letters. Store the parts and the country code; format by the country of the **address**, not by the language of the reader. [P]
- Telephone: store in E.164 with `+`, check and format with libphonenumber. Length alone says nothing. [P]

## Money and units
- Amount and currency are one value: `{ "amount": "1050", "currency": "EUR" }` in the smallest unit as a whole number, or a decimal type. Never a binary fraction (Apple's own advice: `Decimal`). [Apple-num]
- The smallest unit is not always a hundredth: JPY and VND have none, KWD has three digits. 1050 is 10.50 EUR, 1050 JPY, 1.050 KWD. [R]
- **The currency never follows from the language.** Somebody reads German and pays in Swiss francs. Language decides the writing: `1.234,50 €`, `€1,234.50`, `EUR 1'234.50`. [R]
- No conversion for display without rate, source, day and rounding rule.
- Units: store SI or the measured unit with its name. Which one is shown is a setting (market as default). `mph` and `km/h` are a question of law in some fields: not decided here.
- Lists ("A, B and C"), ranges ("1–5 March"), "yesterday": `Intl.ListFormat`, `formatRange`, `Intl.RelativeTimeFormat`, and their relatives on each platform. No commas or dashes by hand.

## Both directions
- `dir` belongs to the element with the text, not to the style sheet. A name or title whose direction is not known: `<bdi>` or `dir="auto"`. [W3C-bidi]
- In plain text (push, title of a window, file) wrap the value in U+2068 and U+2069. MessageFormat 2 does it by itself, MessageFormat 1 does not. [R] Android: `BidiFormatter.unicodeWrap`. [Android-rtl]
- Codes, telephone numbers and paths stay from left to right: isolate them as `ltr`.

## Tests worth having
Zone east and west of UTC with a day change · the two days of clock change · 0, 1, 2, 5, 21, 1.5 and a million in a language with four forms · a name with one letter, one of 60, one with `’`, `-`, `ł`, `ß` · family emoji at the limit of a field · the same word in NFC and NFD · Turkish as language of the system · `ar-EG` digits typed into a number field · a currency without decimals.

## Sources
[W3C-time] https://www.w3.org/TR/timezone/ (draft note, 20 November 2026) · [W3C-names] https://www.w3.org/International/questions/qa-personal-names · [W3C-bidi] https://www.w3.org/International/articles/inline-bidi-markup/ · [PG] https://www.postgresql.org/docs/18/sql-altercollation.html · [Temporal] https://caniuse.com/mdn-javascript_builtins_temporal_zoneddatetime · [Apple-num] https://developer.apple.com/documentation/xcode/preparing-dates-numbers-with-formatters · [Android-rtl] https://developer.android.com/training/basics/supporting-devices/languages
