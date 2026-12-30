# Server, mail and interfaces: repairs with code

Run on 2026-12-30 with Java 21 and ICU4J 79, Python 3 and Babel 2.19. **Not covered with code here:** .NET, Go, PHP, Ruby; the rules hold, the names of the functions have to be looked up in their own documentation. Node: `i18n-web.md`. Database: `i18n-data.md`.

## The four faults of a server
| Fault | Effect | Repair |
|---|---|---|
| Uses the language of the machine | right on the laptop, wrong in the container | hand the language into every call; test with the machine set to `tr-TR` and `de-DE` |
| Keeps the language in a global variable | under load one person gets the text of another | language belongs to the request: parameter or request context |
| Sends finished sentences to the app | the app cannot translate, nor change the wording | send a code and values |
| Has no user at hand (night job, mail) | everything in English, in UTC | store language, zone and country with the order |

## Errors of an interface
```jsonc
// before
{ "error": "Only 3 items left in stock" }
// after: RFC 9457 with fields of your own. "title" is for developers
{ "type": "https://example.com/errors/stock-too-low", "title": "Stock too low", "status": 409, "code": "STOCK_TOO_LOW", "params": { "available": 3 } }
```
The client holds the text `error.stock_too_low` with a plural, **and a text for codes that it does not know yet**: installed apps are older than the server. If the server has to send the sentence, it reads `Accept-Language` and answers with `Content-Language`. Values travel neutral: ISO 8601, `1234.5`, amount with currency.

## Java
```java
// before
String.format("%.2f €", total);  code.toUpperCase();  n + " item" + (n == 1 ? "" : "s");
```
```java
import com.ibm.icu.text.MessageFormat;                       // ICU4J, not java.text
import com.ibm.icu.util.LocaleMatcher;
import com.ibm.icu.util.ULocale;

static final LocaleMatcher MATCHER = LocaleMatcher.builder()
    .setSupportedULocales(List.of(ULocale.ENGLISH, new ULocale("pl"), new ULocale("zh-Hant")))
    .setDefaultULocale(ULocale.ENGLISH).build();

static Locale choose(String accept) {
  try { return MATCHER.getBestMatch(accept).toLocale(); } catch (RuntimeException e) { return Locale.ENGLISH; }
}

static String text(Locale locale, String key, Object... values) {
  var bundle = ResourceBundle.getBundle("msg.messages", locale,
      ResourceBundle.Control.getNoFallbackControl(ResourceBundle.Control.FORMAT_PROPERTIES));
  return new MessageFormat(bundle.getString(key), locale).format(values);
}
```
```properties
# msg/messages_pl.properties
cart.items={0, plural, one {# produkt} few {# produkty} many {# produktów} other {# produktu}}
```
On a machine set to German: `zh-TW,zh;q=0.9` chooses `zh-Hant`, a broken header the default; Polish gives `22 produkty`, `1,5 produktu`; French, which has no file, gets the English base file. Without the `Control` it would be the German one. `Control` is not available to code in named modules: there, put the fallback into a provider of your own.

`code.toUpperCase(Locale.ROOT)` for keys. Dates: `DateTimeFormatter.ofLocalizedDate(FormatStyle.MEDIUM).withLocale(locale)`. Spring: `LocaleResolver` for the choice, `MessageSource` for the text with `fallbackToSystemLocale=false`; its own message format is that of `java.text`, with the apostrophe rule in `i18n-architecture.md`.

## Python
```python
# before
f"{total:,.2f} €";  day.strftime("%d/%m/%Y");  locale.setlocale(locale.LC_ALL, "de_DE")     # the last holds for the whole process

# after
from babel.dates import format_date, format_datetime
from babel.numbers import format_currency
format_currency(total, "EUR", locale="de")                                   # 1.234,50 €
format_date(day, "long", locale="pl")                                        # 1 marca 2026
format_datetime(instant, "medium", tzinfo=ZoneInfo("Europe/Berlin"), locale="de")
```
- Plural with gettext: `ngettext("%(n)d item", "%(n)d items", n) % {"n": n}`; the `.po` file carries the rule of the language. In Django the lazy form (`gettext_lazy`) at module level, or the language of the first request stays.
- `negotiate_locale(["zh_TW"], ["en", "zh_Hant"])` finds nothing, also with `aliases`: translate `zh_TW` and `zh_HK` to `zh_Hant` before the call.
- `f"..."` inside `_()` is never found by the extraction: `_("Hello {name}").format(name=name)`.

## Mail, PDF, push, SMS
- Language and zone of the **recipient**, not of the one who pressed the button. A mail to several people is several mails.
- Subject, preview text, sender name, footer, plain text part, file name and text in pictures all belong to it. `lang` and `dir` on `<html>` **and** on the outer table: some mail programs drop the head. [P]
- PDF: the fonts have to hold every script; look at Arabic and Thai yourself, joined letters fail in simple libraries. [P]
- SMS: a letter outside the GSM alphabet turns the whole message into UCS-2, 70 instead of 160 characters. The cost is no reason to drop accents without a decision. [P]

## Tests
Run the tests of the server a second time with `-Duser.language=tr -Duser.country=TR` (Java) or `LC_ALL=tr_TR.UTF-8`, and with `TZ=Pacific/Auckland`. What breaks was reading the machine.

## Sources
https://www.rfc-editor.org/rfc/rfc9457 · https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/ResourceBundle.html · https://unicode-org.github.io/icu/userguide/format_parse/messages/ · https://babel.pocoo.org/en/latest/
