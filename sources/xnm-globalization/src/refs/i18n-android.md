# Android: repairs with code

From the pages of Android listed at the end, read 2026-12-30. **Not run:** there was no Android SDK where this page was written. Compile before believing it.

## Text, sentence, plural (I18-01, I18-02, I18-03)
```kotlin
// before
Text("You have " + n + (if (n == 1) " song" else " songs"))

// after, Compose. The first n chooses the form, the second fills %d
Text(pluralStringResource(R.plurals.songs_found, n, n))
// after, views
textView.text = resources.getQuantityString(R.plurals.songs_found, n, n)
```
```xml
<!-- res/values/strings.xml -->
<!-- Header of the result list. %d is the number of songs -->
<plurals name="songs_found">
    <item quantity="one">%d song found</item>
    <item quantity="other">%d songs found</item>
</plurals>
<string name="welcome">Hello, %1$s! You have %2$d new messages.</string>
<string name="brand" translatable="false">Acme Cloud</string>
```
- `%d` stands in `one` too: in some languages `one` is also 21. `zero` is never asked for in English; an empty list gets a text of its own.
- Two variables or more: numbered, `%1$s`, so that they can change places.
- Apostrophe and quotation mark are written `\'` and `\"`.
- Choice and plural in one message: `android.icu.text.MessageFormat` from API 24.
- A ViewModel hands over the resource and its values, not the finished text: otherwise the old language stays after a change.
- Texts in layouts, `contentDescription`, notifications, channels, shortcuts, widgets and the manifest (`android:label`) count too.

## Formats (I18-04, I18-05)
```kotlin
val locale = context.resources.configuration.locales[0]                                        // the language of the app, not of the device
DateTimeFormatter.ofLocalizedDate(FormatStyle.MEDIUM).withLocale(locale).format(date)
DateTimeFormatter.ofPattern(DateFormat.getBestDateTimePattern(locale, "dMMMM"), locale)       // android.text.format.DateFormat
NumberFormat.getCurrencyInstance(locale).apply { currency = Currency.getInstance("EUR") }.format(amount)
String.format(Locale.ROOT, "%.2f", value)                                                     // for machines: files, SQL, network
```
`String.format("%d", n)` without a language prints other digits in some Arabic and Persian settings: right for people, a fault in SQL or a file. Lint reports `DefaultLocale`. Capitals: `uppercase(locale)` for people; `uppercase()` in Kotlin is neutral and right for keys.

## Direction (I18-06)
`android:supportsRtl="true"` in the manifest; `Start` and `End` instead of `Left` and `Right` everywhere (margin, padding, gravity, constraints). Compose uses start and end already; `Modifier.absolutePadding` and `Arrangement.Absolute` do not mirror. `android:autoMirrored="true"` on a simple drawable that shows direction. A value inside a sentence: `BidiFormatter.getInstance().unicodeWrap(value)`, never for text that a machine reads.

## Languages of the app
```kotlin
// build.gradle.kts
android {
    androidResources {
        generateLocaleConfig = true                          // API 33 and later show the list in the system settings
        localeFilters += listOf("en", "de", "b+zh+Hant")     // drops languages that only libraries bring; since AGP 8.8 instead of resourceConfigurations
    }
    buildTypes { getByName("debug") { isPseudoLocalesEnabled = true } }
}
```
```properties
# res/resources.properties: the language of res/values
unqualifiedResLocale=en-US
```
```kotlin
AppCompatDelegate.setApplicationLocales(LocaleListCompat.forLanguageTags("zh-Hant"))           // AndroidX AppCompat 1.6 and later, main thread
```
- With Compose the activity has to be an `AppCompatActivity` for this call. Below API 33 the choice is kept by the service entry `autoStoreLocales` in the manifest.
- A language that is only half translated shows in the system list as soon as its folder is there. `generateLocaleConfig` only when all are ready.
- Folders: `values-b+zh+Hans`, `values-b+zh+Hant`, not `values-zh`. Serbian in Latin letters does not fall back to `values-sr`. `res/values` holds **every** text: a missing default text is a crash.
- App Bundle: the store delivers only the languages of the device. A picker inside the app then needs `bundle { language { enableSplit = false } }` or a download of the language on demand. [P]

## Try and check
`en-XA` shows fixed text (without accents), pieces (several brackets) and room; `ar-XB` shows direction. Lint: `HardcodedText`, `SetTextI18n`, `MissingTranslation`, `ExtraTranslation`, `MissingQuantity`, `ImpliedQuantity`, `StringFormatMatches`, `RtlHardcoded`, `DefaultLocale`, `PluralsCandidate`. The first two as `error`, with a baseline of lint for old code.

## Sources
https://developer.android.com/guide/topics/resources/string-resource · https://developer.android.com/guide/topics/resources/app-languages · https://developer.android.com/guide/topics/resources/multilingual-support · https://developer.android.com/guide/topics/resources/pseudolocales · https://developer.android.com/training/basics/supporting-devices/languages · https://developer.android.com/build/releases/gradle-plugin-api-updates
