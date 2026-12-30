# Web: repairs with code

Run on 2026-12-30 with Node 22 (CLDR 48), react-intl 13, i18next 27, FormatJS CLI 7. Sources at the end. The library of the project stays; these are the patterns, not a reason to change it.

**Contents:** Text and sentence (I18-01, I18-02) · Plural (I18-03) · Numbers, dates, money, lists (I18-04) · Which language, on the server · Page and direction (I18-06, I18-14) · Order, cutting, days (I18-11, I18-12, I18-13) · Room · In the pipeline · Sources

## Text and sentence (I18-01, I18-02)
```tsx
// before
<button aria-label="Close cart">×</button>
<p>{"By paying you accept our "}<a href="/terms">terms</a>.</p>

// after, react-intl
<button aria-label={intl.formatMessage({ id: "cart.close", defaultMessage: "Close cart", description: "Name of the X button of the cart panel" })}>×</button>
<FormattedMessage id="cart.terms" defaultMessage="By paying you accept our <link>terms</link>." description="Under the pay button"
  values={{ link: (c) => <a href="/terms">{c}</a> }} />
```
In i18next the same is `<Trans>` or a message with a named tag. Also part of the text: `title`, `alt`, `aria-*`, `placeholder`, `document.title`, messages of form checks, text in SVG and in CSS `content`.

## Plural (I18-03)
```tsx
// before
const label = n === 1 ? "1 item" : n + " items";

// after, ICU
<FormattedMessage id="cart.items" values={{ count }} description="Line under the cart title"
  defaultMessage="{count, plural, =0 {Your cart is empty} one {# item} other {# items}}" />
```
```jsonc
// after, i18next: one key for each form. Polish needs four, Japanese one
{ "items_one": "{{count, number}} produkt", "items_few": "{{count, number}} produkty", "items_many": "{{count, number}} produktów", "items_other": "{{count, number}} produktu" }
```
- The variable has to be called `count` in i18next. `items_zero` is taken for 0 in every language if it is there. [i18next]
- **i18next does not format numbers by itself:** `{{count}}` prints `1.5` and `1234.5` in German, `{{count, number}}` prints `1.234,5`. ICU `#` formats. [R]
- `i18n_check.py texts en.json pl.json` names the forms that are missing. `formatjs verify --structural-equality` did not complain about a Polish message without `many`. [R]

## Numbers, dates, money, lists (I18-04)
```js
// before
`$${price.toFixed(2)}`;  format(date, "MM/DD/YYYY");  names.join(", ");

// after
new Intl.NumberFormat(locale, { style: "currency", currency }).format(price);
new Intl.DateTimeFormat(locale, { dateStyle: "medium", timeZone }).format(date);
new Intl.DateTimeFormat(locale, { dateStyle: "medium" }).formatRange(from, to);
new Intl.ListFormat(locale).format(names);
new Intl.RelativeTimeFormat(locale, { numeric: "auto" }).format(-1, "day");     // yesterday
new Intl.NumberFormat(locale, { style: "unit", unit: "kilometer-per-hour" }).format(50);
```
- Keep the formatters; making one is slow. One place in the project gives them out for language and time zone.
- Never read a formatted text back, and do not compare it letter by letter in tests: spaces and signs change with CLDR. Compare parts (`formatToParts`) or normalise spaces. [P]
- `1234,50 €` in Polish has no group sign with four digits. That is right, not a fault. [R]

## Which language, on the server
```js
import { match } from "@formatjs/intl-localematcher";

export const LOCALES = ["en", "de", "pt-BR", "zh-Hans", "zh-Hant", "ar"];
export const DEFAULT = "en";
const known = (x) => (LOCALES.includes(x) ? x : undefined);

export function parseAccept(header = "") {
  return header.split(",")
    .map((part) => {
      const [tag, ...rest] = part.trim().split(";");
      const q = rest.map((x) => x.trim()).find((x) => x.startsWith("q="));
      return { tag, q: q ? Number(q.slice(2)) : 1 };
    })
    .filter((x) => x.tag && x.tag !== "*" && x.q > 0)
    .sort((a, b) => b.q - a.q)
    .flatMap(({ tag }) => { try { return Intl.getCanonicalLocales(tag); } catch { return []; } });
}
// address, then the saved choice, then the browser, then the default
export const chooseLocale = ({ url, saved, accept }) => known(url) ?? known(saved) ?? match(parseAccept(accept), LOCALES, DEFAULT);
```
`zh-TW,zh;q=0.9,en;q=0.8` gives `zh-Hant`; a broken header gives the default. [R] Everything that comes in is compared with the list before it reaches a path or an import. Use the result to **offer** a language on a page with an address of its own, not to forward from it: `i18n-architecture.md`.

## Page and direction (I18-06, I18-14)
```tsx
<html lang={locale} dir={dirOf(locale)}>
```
```js
export const dirOf = (tag) => { const l = new Intl.Locale(tag); return (l.getTextInfo?.() ?? l.textInfo)?.direction ?? "ltr"; };
```
Where neither exists the direction stands in the list of languages of the project.

| Before | After |
|---|---|
| `margin-left`, `padding-right` | `margin-inline-start`, `padding-inline-end` |
| `left: 0` | `inset-inline-start: 0` |
| `text-align: left`, `float: right` | `text-align: start`, `float: inline-end` |
| `border-top-left-radius` | `border-start-start-radius` |
| Tailwind `ml-4 pr-2 left-0 text-left rounded-l` | `ms-4 pe-2 start-0 text-start rounded-s` |
| `translateX(100%)` for a drawer | `translateX(calc(100% * var(--dir)))` with `--dir: 1` and `[dir="rtl"] { --dir: -1 }` |
| arrow that shows "next" | mirrored by `[dir="rtl"] .icon-next { transform: scaleX(-1) }`; which ones: `xnm-global-ui` |

- Text from people: `<bdi>{userName}</bdi>`. In a message the value goes into the tag, not the whole sentence.
- Arrow keys in tabs, menus and sliders follow the direction seen. Canvas, charts and maps have to be told.

## Order, cutting, days (I18-11, I18-12, I18-13)
`list.sort(new Intl.Collator(locale, { numeric: true }).compare)` · `text-overflow: ellipsis` or `line-clamp` instead of `slice` · days with `Temporal` or a library that knows zones. Reasons and code: `i18n-data.md`.

## Room
No fixed width or height on what holds text; `min-width`, wrap, `hyphens: auto` with the right `lang`. Line height as a number, not in pixels. `word-break: keep-all` for Korean if lines break inside words; test Thai and Japanese lines. [P]

## In the pipeline
```sh
npx formatjs extract "src/**/*.tsx" --out-file lang/en.json          # texts from the code
npx formatjs verify "lang/*.json" --source-locale en --missing-keys --structural-equality
npx formatjs compile lang/en.json --ast --pseudo-locale en-XA --out-file build/lang/en-XA.json
```
All languages have to use the same shape of file: `verify` reported `cart.close.description` as a missing key where the source kept descriptions and the target did not. [R] In the editor: `eslint-plugin-formatjs` with `no-literal-string-in-jsx`, or `eslint-plugin-i18next` with `no-literal-string`. For i18next, types for keys come from `CustomTypeOptions`.

## Sources
https://formatjs.github.io/docs/tooling/cli · [i18next] https://www.i18next.com/translation-function/plurals · https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Intl · https://developer.mozilla.org/en-US/docs/Web/CSS/CSS_Logical_Properties · https://www.w3.org/International/articles/inline-bidi-markup/
