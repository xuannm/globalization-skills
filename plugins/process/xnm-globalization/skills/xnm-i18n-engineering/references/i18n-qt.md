# Qt and QML: repairs with code

Run on 2026-12-30 with PySide6 (`lupdate`, `lrelease`, QML offscreen); CMake and C++ from the documentation, not compiled. Sources at the end. Whether a text may change while driving, or how a safety text is worded, is not decided here.

## Text, sentence, plural (I18-01 to I18-03)
```qml
// before
Text { text: "File " + i + " of " + n }
Text { text: n + (n == 1 ? " message" : " messages") }
// after
Text { text: qsTr("File %1 of %2").arg(i).arg(n) }
//: Header of the message list. %n is the number of messages
Text { text: qsTr("%n message(s)", "", n) }
```
- C++: `tr("%n message(s)", "", n)`. `//:` is the note for the translator; the second argument tells two equal texts apart: `qsTr("Open", "state of the door")`.
- **The source language needs a translation file too.** Without one the screen shows `5 message(s)`. Make it with `lupdate … -pluralonly -ts app_en.ts` and fill in both forms. [R]
- `.arg()` twice with a value that itself holds `%2` goes wrong; in C++ `.arg(a, b)` replaces both at once. [P]
- A list as data: mark with `QT_TR_NOOP("Helsinki")`, translate with `qsTr()` where it is shown.
- **Keys instead of text:** `//% "Back"` and `qsTrId("nav.back")`. Without a loaded file the screen shows the key `nav.back`; a file made from an unfinished entry showed the source text. [R] `//=` for IDs is out of date since Qt 6.10. One project uses one of the two ways.

## Formats (I18-04)
```qml
text: qsTr("%L1 km").arg(12345.6)                                    // %L1: number in the language. 12 345,6 km in Polish
text: when.toLocaleDateString(Qt.locale(), Locale.ShortFormat)       // not Qt.formatDate(when, "dd.MM.yyyy")
```
C++: `QLocale().toString(date, QLocale::ShortFormat)`, `QLocale().toCurrencyString(v, "€")`; for files and protocols `QLocale::c()`. **Texts and formats are two switches:** a translator installed does not change `QLocale`; with formats in Polish and texts in English the date stays Polish. Set both: `QLocale::setDefault(locale)` before the engine loads.

## Change of language while it runs
```cpp
QLocale::setDefault(locale);
qApp->removeTranslator(&translator);
if (translator.load(locale, u"app"_s, u"_"_s, u":/i18n"_s)) qApp->installTranslator(&translator);
engine.retranslate();
```
`QTranslator::load(QLocale, …)` tries the languages of the system list and cuts the tag at the end. Bindings with `qsTr` are read again; a text assigned once in JavaScript or C++ stays old: bind it. Widgets: `changeEvent` with `QEvent::LanguageChange`. Text of Qt itself (`qtbase_de.qm`) is a second translator.

## Direction (I18-06)
```qml
ApplicationWindow {
    LayoutMirroring.enabled: Qt.application.layoutDirection === Qt.RightToLeft
    LayoutMirroring.childrenInherit: true
}
```
Mirrors anchors, `Row`, `Grid`, `Flow`, `ListView` and explicit alignment; so `anchors.left` is no fault here. **Not** `x`, `Canvas`, shaders or pictures: use anchors, `Image { mirror: … }` for symbols of direction. A part that never turns (gauge, map, player) sets `LayoutMirroring.enabled: false`. Do not set `horizontalAlignment` on text without need: it follows the text by itself.

## Fonts and room
An embedded system has only the fonts that are shipped: test every script, marks above and below, and the size of the files. `elide` hides what matters: `wrapMode`, `fontSizeMode: Text.Fit` with a smallest size, or a shorter approved text. Texts of several lengths in one `.ts` entry (`lengthvariants`) are left alone by `l10n_files.py`: say so to the translator.

## Build
```cmake
find_package(Qt6 REQUIRED COMPONENTS Core Quick LinguistTools)
qt_standard_project_setup(I18N_TRANSLATED_LANGUAGES de pl ar)
qt_add_translations(app)
```
Then in the pipeline: `lupdate` leaves no change in the `.ts` files, and `lrelease -fail-on-unfinished` for languages that are on (seen in `lrelease` of Qt 6.12; older versions: ask `lrelease -help`). `i18n_check.py code qml/ src/` finds texts without `qsTr` and `tr`.

## Sources
https://doc.qt.io/qt-6/i18n-source-translation.html · https://doc.qt.io/qt-6/localization.html · https://doc.qt.io/qt-6/qtquick-positioning-righttoleft.html
