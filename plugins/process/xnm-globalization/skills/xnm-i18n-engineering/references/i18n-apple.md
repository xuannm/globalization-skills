# iOS, iPadOS, macOS: repairs with code

From the pages of Apple listed at the end, read 2026-12-30. **Not run:** it needs Xcode. Build before believing it.

## Text and sentence (I18-01, I18-02)
```swift
// SwiftUI: a literal is looked up by itself, a String is not
Text("Your cart")                                       // looked up
let title = "Your cart"; Text(title)                    // NOT looked up: type String
Text(verbatim: "Acme Cloud")                            // on purpose: stays as it is

// hand over text to your own views as LocalizedStringResource, not as String
struct CardView: View { let title: LocalizedStringResource; var body: some View { Text(title) } }

// elsewhere
label.text = String(localized: "Your cart", comment: "Title of the cart screen")
String(localized: "CART_TITLE", defaultValue: "Your cart", comment: "Title of the cart screen")   // key apart from text

// before: "Hello " + name + "!"
String(localized: "Hello \(name)!", comment: "Greeting on the start screen. The value is a first name")
```
- In a package or framework: `bundle: #bundle`, otherwise the text is looked up in the app and not found.
- String Catalog (`.xcstrings`): filled at every build from the code. Keys written by hand can give symbols (`Text(.Discover.title)`): a wrong key then does not compile. Older projects switch on "Generate String Catalog Symbols".
- The same English word in two roles needs two keys, or one translation serves both.
- `Info.plist` texts (why the camera is needed), app name, widgets, shortcuts, notifications and Watch have tables of their own.

## Plural (I18-03)
`Text("\(count) items")`, then "Vary by Plural" in the catalog: Xcode lists the forms that each language needs. The whole sentence stands in the form. Two numbers in one sentence need substitutions in the catalog. "Vary by Device" for tap and click.

## Formats (I18-04)
```swift
date.formatted(date: .abbreviated, time: .omitted)
date.formatted(.dateTime.day().month(.wide))                    // which parts; the language sets the order
amount.formatted(.currency(code: "EUR"))                        // amount: Decimal, never Double
Measurement(value: 110, unit: UnitSpeed.kilometersPerHour).formatted()     // converts by region: 68 mph in the USA
names.formatted(.list(type: .and))
```
- `Measurement` converts to the unit of the region. Where the unit is a fact (a limit, a dose), say so: `.measurement(width: .abbreviated, usage: .asProvided)`.
- Old `DateFormatter`: `setLocalizedDateFormatFromTemplate("MMMMd")` after setting the locale, no `dateFormat` for people. For machines `ISO8601DateFormatter`, or a fixed pattern **with** `Locale(identifier: "en_US_POSIX")` and a time zone: otherwise a phone with a 12-hour clock or another calendar breaks the exchange.
- `String(format: "%.2f", x)` has no language: for people use `formatted`.

## Direction (I18-06)
`leading` and `trailing`, never `left` and `right` (`leadingAnchor`, `.padding(.leading)`, `.multilineTextAlignment(.leading)`, `NSTextAlignment.natural`). Symbols of SF Symbols that show direction mirror by themselves; own pictures with `.flipsForRightToLeftLayoutDirection(true)`. Own drawing and gestures read `layoutDirection` from the environment.

## Order and comparison (I18-11)
`names.sorted { $0.localizedStandardCompare($1) == .orderedAscending }` as in the Finder; search with `localizedStandardContains`. Swift counts `count` in graphemes; `utf16.count` is what other systems count.

## Language of the app
The system offers the language of each app in its settings as soon as the project lists more than one localization. No picker of your own that writes `AppleLanguages`: open the settings of the app instead. [P]

## Try and check
Scheme, Run, Options, App Language: pseudolanguages for double length, accents, bounded and right to left; "Show non-localized strings" writes them in capitals. In previews `.environment(\.locale, Locale(identifier: "ar"))` and `.environment(\.layoutDirection, .rightToLeft)`.
```sh
xcodebuild -exportLocalizations -project App.xcodeproj -localizationPath build/loc -exportLanguage de -includeScreenshots
```
The build setting "Use Compiler to Extract Swift Strings" has to be on, or the export is not complete.

## Sources
https://developer.apple.com/documentation/xcode/localizing-and-varying-text-with-a-string-catalog · https://developer.apple.com/documentation/xcode/preparing-your-apps-text-for-translation · https://developer.apple.com/documentation/xcode/using-generated-localizable-symbols-in-your-code · https://developer.apple.com/documentation/xcode/preparing-dates-numbers-with-formatters · https://developer.apple.com/documentation/foundation/dateformatter · https://developer.apple.com/documentation/xcode/exporting-localizations
