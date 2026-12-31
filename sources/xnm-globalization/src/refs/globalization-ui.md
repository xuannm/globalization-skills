# Screens for many languages and markets

Each line has its basis: [W] W3C, Text size in translation, https://www.w3.org/International/articles/article-text-size.en.html, with figures of IBM. [A] Apple Human Interface Guidelines, Right to left, https://developer.apple.com/design/human-interface-guidelines/right-to-left. Both read 2026-12-29. [U] Unicode CLDR 48. [S] assumption from practice: useful to ask, to be shown on the screen in hand. A design system or platform of the project goes before all of them.

## Room for text
| English text, characters | Length of the translation into European languages, against 100 % [W] |
|---|---|
| up to 10 | 200 to 300 % |
| 11 to 20 | 180 to 200 % |
| 21 to 30 | 160 to 180 % |
| 31 to 50 | 140 to 160 % |
| 51 to 70 | 151 to 170 % |
| over 70 | 130 % |

- These are averages to plan with, no limit for a translator and no proof that a text fits. The step at 51 to 70 stands so in the source. [W]
- The shorter the text, the more room it needs in proportion: buttons, tabs and labels first. [W]
- Let boxes grow and text flow again; no narrow box of fixed width; do not shorten words only to make them fit. [W]
- Chinese and Korean signs count as two Latin letters in width, Japanese also takes more room for the same number of signs. Fewer signs do not mean less room. [W]
- Other languages than those of the table: measure with a sample, do not take the figure over. [S]
- What gives way first is decided once for each component: wrap, second line, smaller part beside it, scroll, or cut with a way to see it all. A warning, a legal text, a price, a consequence and a unit are never cut. [S]

## Right to left
| Mirrors | Stays |
|---|---|
| order of columns, back and next, sliders, progress and what shows reading direction [A] | digits inside a number [A] |
| symbols that show movement or text in reading direction [A] | logos, tick marks, clocks, things of the real world [A] |
| place of pictures whose order says something [A] | photos; the picture itself is never turned [A] |
| order of numbers that show progress, such as stars or steps [A] | controls that mean a real direction, such as left and right of a thing [A] |

- Short text follows the direction of the interface; a paragraph of three lines or more the direction of its own language; one list keeps one direction. [A]
- Arabic and Hebrew look small beside Latin capitals: about 2 points larger was enough there. Try it with the font of the project. [A]
- Arabic is written with Western or Eastern digits, by country. Take it from the market and ask the team; one screen does not mix them. [A] [U]
- Mixed lines (a product name, a telephone number, a unit in an Arabic sentence) are tried with real text. [S]
- Name the mirrored state as a property of the component, not as a second drawing. [S]

## Script and font
- Check that the font has every letter of every language; a missing one becomes a box or another font. [S]
- Thai, Arabic and many other scripts are taller and need more space between lines than Latin. [W] Vietnamese and Hindi have marks above and below: try stacked marks, not only plain letters. [S]
- Capitals for emphasis do not exist in Arabic, Hebrew, Thai, Hindi, Chinese, Japanese and Korean; spacing between letters breaks joined scripts. Use weight, size or colour with enough contrast. [S]
- Thai, Chinese and Japanese have no spaces between words: where a line breaks is the task of the system; look at it. [S]

## Formats and forms
- Dates, times, numbers, units, money and names of days come from the system with language and market. In the design they are examples, marked as such. [S]
- Language and market are two settings: somebody reads English in Saudi Arabia, or French in Canada. [S]
- First day of the week, weekend and clock differ by market: `l10n_market.py compare`. [U]
- One field for the full name if the parts are not needed; no rule for length, letters or two words. Address, postcode and telephone take the form of the chosen country. [S]
- Sorting and search follow the language; people also type without accents. [S]

## Choice of language
Each language in its own name and script (Deutsch, العربية, ไทย). No flag, since a flag stands for a country. The way there is found by its symbol and place, not by reading. After the change people stay where they were, and nothing they typed is lost. [S]

## Pictures, colours and symbols
Text in a picture, hands, animals, maps and borders, people and clothes, religious signs, plugs and streets are places to ask, not to judge. The answer comes from somebody of the market or from a source with date. [S]

## Try before translating
Longest pseudo text · the same from right to left · largest text size · smallest display · a name of 40 letters and one of 2 · a long unit and a large number · an empty state · mixed directions. State what was tried and what was not.
