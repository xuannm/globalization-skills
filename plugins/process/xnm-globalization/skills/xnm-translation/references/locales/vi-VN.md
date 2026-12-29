# vi-VN locale pack (Vietnam)

This pack is **provisional** until a native speaker who knows interface copy confirms it. No translation made with it gets a status above `CHECKED` until then.

Sources: **[C]** CLDR 48, locale `vi`, as formatted by ICU 78. **[M]** Mozilla localization, Vietnamese style guide, https://mozilla-l10n.github.io/styleguides/vi/ (accessed 27 December 2026). **[A]** assumption: common practice in interface copy, no source read; confirm it first. The project's approved glossary or writing guidelines win over every line here.

Confirmation: a line that the author, a native speaker, has read and confirmed ends with **[confirmed]**. Confirmed so far: none.

## Form of address and sentence form
- Address the user as **bạn**, or leave the pronoun out where the sentence stays clear. Choose another form (`quý khách`, `anh/chị`) only when the project's guidelines ask for it, and then everywhere. [A]
- Requests: `Vui lòng …`. Not `Làm ơn …` or `Xin hãy …`. [M]
- Buttons and commands: verb first, short, no pronoun. `Lưu`, `Hủy`, `Xóa tài khoản`. [M for short, A for the rest]
- States: name the state with `đã`, `đang`, `chưa` or `không` as the meaning asks. `Đã tắt`, `Đang tải`, `Chưa kết nối`. Vietnamese verbs do not change form, so without such a word a state reads as a command: `Tắt` is a button, `Đã tắt` is a state. [A]
- One source string used for both a button and a state (for example "Off") needs two Vietnamese versions. If there is only one String ID, record `HOLD` and suggest splitting the ID.
- Active voice. An English passive becomes an active sentence, or a sentence without a subject. `Đã lưu các thay đổi`, not `Các thay đổi đã được lưu bởi hệ thống`. [M]
- `bị` marks something bad for the user, `được` something good or neutral. `Tài khoản đã bị khóa`, `Đơn hàng đã được giao`. [A]

## Spelling and punctuation
- All diacritics are kept, also in capitals. A string without them is wrong and often ambiguous.
- One form of Unicode for the whole project (NFC), so that search and comparison work. [A]
- Tone mark placement (`hoà` or `hòa`) and the spelling with i or y (`kỹ` or `kĩ`): choose one form for the project. Where there are no guidelines, use `hòa`, `kỹ`. [A]
- Sentence case. Only the first word and proper names take a capital: `Thiết lập hệ thống`. [M]
- Punctuation stands directly after the word, then one space. No space before `? ! : ;`. [M]
- The ellipsis is the single character `…`. [M]
- Quotation marks `“ ”`. [A; used so in the examples of M]
- No final full stop on labels, buttons and titles. A final full stop on full sentences in body text. [A]

## Numbers, units, time
- Decimal comma, thousands separated by a point: `1.234.567,5`. [C]
- No space before `%` and `°C`: `80%`, `21,5°C`. A no-break space between number and other units: `50 km/h`, `21,5 kg`. [C]
- Currency after the amount with a no-break space: `1.250.000 ₫`. [C]
- 24-hour clock: `14:30`. [C]
- Date, day first: `21/12/26` short, `21 tháng 12, 2026` long. [C] Many products write `21/12/2026`; choose one form for the project. [A]
- Metric units. Never convert units or values on your own.

## Wording
- Everyday words. Short, without sounding curt. [M]
- Do not mark the plural by habit: "Settings" is `Cài đặt`, not `Các cài đặt`. [M] Use `các` or `những` only when several known items are meant.
- A counted noun needs its classifier or unit: `3 tệp`, `2 thiết bị`, `5 tin nhắn`. No `s`, no brackets such as `tệp(s)`. [A]
- Common terms to choose once and record in Terms: Settings `Cài đặt` or `Thiết lập`; Sign in `Đăng nhập`; Download `Tải xuống`; Upload `Tải lên`; File `Tệp`; Folder `Thư mục`; Password `Mật khẩu`; Cart `Giỏ hàng`; Home screen `Màn hình chính`. [A]
- English words stay where products in Vietnam use them (`Wi-Fi`, `Bluetooth`, `email`, `OK`). [M for OK, A for the rest]

## Points easily missed when translating from English
- `tải` alone does not say whether something is downloaded or uploaded. Write `Tải xuống` or `Tải lên`.
- "Up to", "from", "at least" are easily lost: `tối đa`, `từ`, `ít nhất`.
- Time words carry the meaning of the tense: `đã` (done), `đang` (in progress), `sẽ` (to come). `đã` and `đang` for the same action do not stand together.
- The adjective follows the noun: `tài khoản mới`, not `mới tài khoản`.
- A variable needs no agreement, but its place in the sentence changes: check `{count}`, `{date}` and `{name}` in the full sentence.
- Plurals per CLDR: only `other`. An ICU plural has one branch; `=0` and `=1` may be added for wording. An ordinal has `one` (for the first: `thứ nhất`) and `other`. [C]
- Vietnamese is written with a space between syllables. A line must not break inside a word of two syllables in a button or title when the design can prevent it. [A]
- Marks above and below the letters need line height. Check `Ế`, `Ộ`, `Ữ`, `ỹ` in the product font. [A]

## What the QA script applies for this locale
`scripts/qa_check.py` checks variables, tags, numbers by the Vietnamese format, units, length, terminology and the ICU plural branch, and warns about a decimal point, text without diacritics, a target equal to the source, a space before `? ! : ;` and title case in a sentence of three or more words. It does not check tone mark placement, title case of two words or wording: the reviewer checks them against this pack, and records `NOT_CHECKED` if they were not.
