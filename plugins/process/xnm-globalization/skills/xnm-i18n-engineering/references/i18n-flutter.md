# Flutter: repairs with code

Run on 2026-12-30 with Flutter 3.50.4; the lines of setup that name `material_ui` are for 3.50 and later. Source: https://docs.flutter.dev/ui/internationalization

## Setup
```yaml
# pubspec.yaml
dependencies:
  flutter_localizations:
    sdk: flutter
  intl: any              # the version comes with the SDK
flutter:
  generate: true
```
```yaml
# l10n.yaml
arb-dir: lib/l10n
template-arb-file: app_en.arb
output-localization-file: app_localizations.dart
nullable-getter: false                                    # no ! after AppLocalizations.of(context)
required-resource-attributes: true                        # no text without its @ entry: the build stops
untranslated-messages-file: build/untranslated.json       # what each language lacks
```
The files are generated into the source folder; the package `flutter_gen` is gone, and `synthetic-package` has to be removed. In `MaterialApp`: `localizationsDelegates: AppLocalizations.localizationsDelegates`, `supportedLocales: AppLocalizations.supportedLocales` (with `material_ui` from Flutter 3.50.2), title through `onGenerateTitle`.

## Text, plural, formats (I18-01 to I18-04)
```dart
// before
Text('You have ' + n.toString() + (n == 1 ? ' item' : ' items'))
Text('€${total.toStringAsFixed(2)}')
// after
Text(l10n.cartItems(n))
Text(l10n.total(total))
```
```json
{
  "@@locale": "en",
  "cartItems": "{count, plural, =0{Your cart is empty} one{{count} item} other{{count} items}}",
  "@cartItems": { "description": "Line under the cart title", "placeholders": { "count": { "type": "num", "format": "decimalPattern" } } },
  "total": "Total: {amount}",
  "@total": { "description": "Sum of the order", "placeholders": { "amount": { "type": "double", "format": "simpleCurrency", "optionalParameters": { "name": "EUR" } } } },
  "due": "Due {date}",
  "@due": { "description": "Payment date", "placeholders": { "date": { "type": "DateTime", "format": "yMMMd" } } }
}
```
```json
{ "@@locale": "pl", "cartItems": "{count, plural, =0{Koszyk jest pusty} one{{count} produkt} few{{count} produkty} many{{count} produktów} other{{count} produktu}}", "total": "Razem: {amount}" }
```
Seen in Polish: `1 produkt`, `2 produkty`, `5 produktów`, `22 produkty`, `1,5 produktu`, `Razem: 1 234,50 €`. The missing `due` came in English words with a Polish date, `Due 1 mar 2026`, **without any warning on the screen**: stop the build when `untranslated.json` is not empty for a language that is on.

- `#` is printed as it stands (`# items`): write `{count}` in each form.
- Braces and apostrophes in a text need `use-escaping: true`.
- `select` compares exactly: `Male` is not `male`.
- Without the format in the ARB a number is printed bare. Formatters used apart need the language: `NumberFormat.decimalPattern(Localizations.localeOf(context).toString())`; `DateFormat('dd/MM/yyyy')` is the fault.

## Direction (I18-06)
`EdgeInsetsDirectional.only(start: 16)`, `AlignmentDirectional.centerStart`, `PositionedDirectional`, `BorderRadiusDirectional`, `TextAlign.start`. With `EdgeInsets.only(left:)` nothing turns. Icons: `matchTextDirection: true` for own pictures; the arrows of the Material icons turn if they are made for it. Seen in a widget test: a box 16 from the left becomes a box 16 from the right.

## Language
- `supportedLocales`: first exact, then the first entry with the same language code, then **the first entry of the list**: put the default first, or it is the first in the alphabet (`preferred-supported-locales` in `l10n.yaml`).
- Chinese with script: `Locale.fromSubtags(languageCode: 'zh', scriptCode: 'Hant')`.
- iOS shows only languages that are in the Xcode project as well (`CFBundleLocalizations`); Android has its own list, see `i18n-android.md`. Permission texts, app name and notifications live on each platform, not in the ARB.

## Test
```dart
test('plural forms of Polish', () async {
  await initializeDateFormatting();                       // package:intl/date_symbol_data_local.dart
  final pl = lookupAppLocalizations(const Locale('pl'));
  expect(pl.cartItems(2), contains('produkty'));
  expect(pl.cartItems(5), contains('produktów'));
});
```
For screens: `pumpWidget` with `locale` and `Directionality`, longest language and largest text (`TextScaler.linear(2)`), and no overflow error. Pseudo language: `python scripts/i18n_check.py pseudo lib/l10n/app_en.arb --out lib/l10n/app_en_XA.arb`, in development only.
