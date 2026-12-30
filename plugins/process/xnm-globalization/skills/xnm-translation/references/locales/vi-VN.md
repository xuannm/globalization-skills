# vi-VN locale pack (Vietnam)

Meaning of the marks [C] [S] [G] [L] [J] and which status is possible: `_template.md`. Confirmed by a person: none. The project's approved glossary or writing guidelines win over every line here.
**[C]** CLDR 48, formatted by ICU 78. **[S]** Quyết định 1989/QĐ-BGDĐT (2018), spelling in school books, read in a legal database. **[S2]** Nghị định 30/2020/NĐ-CP, appendix on capitals in official documents, read in a legal database. Both bind schools and authorities, not products. **[G]** Mozilla style guide Vietnamese, https://mozilla-l10n.github.io/styleguides/vi/. All read December 2026.

## Form of address and sentence form
- Address the user as **bạn**, once, or leave the pronoun out where the sentence stays clear. Another form (`quý khách`, `anh/chị`) only when the project's guidelines ask for it, and then everywhere. [J]
- Requests: `Vui lòng …`. Not `Làm ơn …` or `Xin hãy …`. [G] Not in every line: a short instruction needs none. [J]
- Buttons and commands: verb first, short [G], no pronoun: `Lưu`, `Hủy`, `Xóa tài khoản`. [G for Hủy, L]
- States: `đã`, `đang`, `chưa` or `không` as the meaning asks: `Đã tắt`, `Đang tải`, `Chưa kết nối`. Verbs do not change form, so without such a word a state reads as a command: `Tắt` is a button, `Đã tắt` is a state. [L]
- One source string used for both a button and a state (for example "Off") needs two versions. If there is only one String ID, record `HOLD` and suggest splitting the ID.
- Active voice. An English passive becomes an active sentence, or one without a subject: `Đã lưu các thay đổi`, not `Các thay đổi đã được lưu bởi hệ thống`. [G]
- `bị` marks something bad for the user, `được` something good or neutral: `Tài khoản đã bị khóa`, `Đơn hàng đã được giao`. [L]

## By kind of text
| Kind | Source | Good | Weak | Why |
|---|---|---|---|---|
| Button | Save changes | Lưu thay đổi | Lưu những sự thay đổi | no plural mark and no "sự" where nothing asks for them |
| State | Off | Đã tắt | Tắt | reads as a command |
| Progress | Downloading… | Đang tải xuống… | Tải xuống… | the same |
| Error | Couldn't save. Check your connection. | Chưa lưu được thay đổi. Kiểm tra kết nối mạng rồi thử lại. | Ối! Một cái gì đó đã sai. | says what failed and what helps |
| Warning | This permanently deletes your account. | Tài khoản sẽ bị xóa vĩnh viễn và không thể khôi phục. | Điều này sẽ xóa tài khoản của bạn một cách vĩnh viễn. | "điều này" as an actor and "một cách" copy the English |
| Form help | At least 8 characters | Ít nhất 8 ký tự | Mật khẩu của bạn phải là ít nhất 8 ký tự dài | the help stands under its field already |
| Question | Delete 3 photos? | Xóa 3 ảnh? | Bạn có chắc chắn rằng bạn muốn xóa 3 các ảnh? | short; no "các" after a number |
| Notification | Your order has shipped | Đơn hàng đang trên đường giao đến bạn | Đơn hàng của bạn đã được vận chuyển bởi chúng tôi | "được … bởi" is not said so |

## Spelling and punctuation
- All marks are kept, also in capitals. A string without them is wrong and often ambiguous. [L]
- One form of Unicode for the whole project (NFC), so that search and comparison work. [L]
- Place of the tone mark and i or y: school books write the mark on the main vowel and i after the first consonant: `hoà`, `thuỷ`, `kĩ`, `lí do`. [S] Many products write `hòa`, `thủy`, `kỹ`, `lý do`. [J] Both are understood; mixed they are a fault. Without guidelines: `hòa`, `kỹ`, as in the examples here. [J]
- Sentence case. Only the first word and proper names take a capital: `Thiết lập hệ thống`. [G; the same principle in S2]
- Punctuation stands directly after the word, then one space. No space before `? ! : ;`. [G]
- The ellipsis is the single character `…`. [G]
- Quotation marks `“ ”`. [L; used so in G]
- No final full stop on labels, buttons and titles; one on full sentences in body text. [J]

## Numbers, units, time
- Decimal comma, thousands separated by a point: `1.234.567,5`. [C]
- No space before `%` and `°C`: `80%`, `21,5°C`. A no-break space between number and other units: `50 km/h`, `21,5 kg`. [C]
- Currency after the amount with a no-break space: `1.250.000 ₫`. [C] `đ` is also usual in shops. [J]
- 24-hour clock: `14:30`. [C]
- Date, day first: `21/12/26` short, `21 tháng 12, 2026` long. [C] Many products write `21/12/2026`; one form for the project. [J]
- Metric units. Never convert units or values on your own.

## Wording
- Everyday words. Short, without sounding curt. [G]
- Do not mark the plural by habit: "Settings" is `Cài đặt`, not `Các cài đặt`. [G] `các` or `những` only when several known items are meant, never after a number. [L]
- A counted noun needs its classifier or unit: `3 tệp`, `2 thiết bị`, `5 tin nhắn`. No `s`, no brackets such as `tệp(s)`. [L]
- Terms to choose once and record in Terms: Settings `Cài đặt` or `Thiết lập` [G has Thiết lập]; Download `Tải xuống` or `Tải về` [G has Tải về]; Upload `Tải lên`; File `Tệp`; Folder `Thư mục`; Sign in `Đăng nhập`; Password `Mật khẩu`; Cart `Giỏ hàng`; Home screen `Màn hình chính` [G]. [J for what is usual now]
- Foreign technical words are written in their original form, not respelled. [S] Usual ones stay: `Wi-Fi`, `Bluetooth`, `email`, `OK`. [G for OK, J]

## Signs of a translated text
| Sign | Sounds translated | Written here |
|---|---|---|
| một cách before an adjective | Tệp được lưu một cách tự động | Tệp được lưu tự động |
| sự, việc where a verb stands alone | Việc xóa ảnh không thể thực hiện | Không xóa được ảnh |
| các for every plural | Chọn các ảnh để xóa các ảnh đó | Chọn ảnh cần xóa |
| của bạn after every noun | Nhập mật khẩu của bạn cho tài khoản của bạn | Nhập mật khẩu tài khoản |
| điều này, nó for "this" and "it" | Điều này sẽ dừng việc tải xuống | Quá trình tải xuống sẽ dừng |
| được … bởi [G] | Ảnh đã được xóa bởi quản trị viên | Quản trị viên đã xóa ảnh |
| the whole English question | Bạn có chắc chắn rằng bạn muốn đăng xuất không? | Đăng xuất? |
| "successfully" | Ứng dụng đã được cập nhật một cách thành công | Đã cập nhật ứng dụng |
| the condition at the end | Kiểm tra kết nối nếu không lưu được | Nếu không lưu được, hãy kiểm tra kết nối |

`các` is right where all of a known group are meant. `được` is right for what is good for the reader: `được miễn phí`. `thành công` is usual after a payment or a registration. Basis: [J] except where marked. A sign is a place to look, no fault by itself.

## Points easily missed when translating from English
- `tải` alone does not say whether something is downloaded or uploaded. Write `Tải xuống` or `Tải lên`. [L]
- "Up to", "from", "at least" are easily lost: `tối đa`, `từ`, `ít nhất`. [L]
- Time words carry the tense: `đã` (done), `đang` (in progress), `sẽ` (to come). `đã` and `đang` for the same action do not stand together. [L]
- The adjective follows the noun: `tài khoản mới`, not `mới tài khoản`. [L]
- A variable needs no agreement, but its place in the sentence changes: check `{count}`, `{date}` and `{name}` in the full sentence.
- Plurals per CLDR: only `other`. An ICU plural has one branch; `=0` and `=1` may be added for wording. An ordinal has `one` (for the first: `thứ nhất`) and `other`. [C]
- A name field is one field; people are addressed by the given name, which stands last. [L]
- A line must not break inside a word of two syllables in a button or title when the design can prevent it. [J]
- Marks above and below the letters need line height. Check `Ế`, `Ộ`, `Ữ`, `ỹ` in the product font. [L]

## Ask a native speaker
bạn or another form for this brand; `hòa`, `kỹ` or the school spelling; `Cài đặt` or `Thiết lập`; tone of errors and warnings.

## What the scripts apply for this locale
`scripts/qa_check.py` checks variables, tags, numbers by the Vietnamese format, units, length, terminology and the ICU plural branch, and warns about a decimal point, text without marks, a target equal to the source, a space before `? ! : ;` and title case in a sentence of three or more words. `l10n_language.py look` finds `được … bởi`, `một cách`, `bạn` twice, `các` after a number, `tệp(s)`. Place of the tone mark, title case of two words and wording are read by the reviewer, or recorded as `NOT_CHECKED`.
