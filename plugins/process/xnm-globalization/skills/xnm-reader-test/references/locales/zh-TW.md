# zh-TW locale pack (Taiwan, Traditional)

Not a conversion of zh-CN: words, quotation marks and some formats differ. Translate from the source. Meaning of the marks [C] [S] [G] [L] [J] and which status is possible: `_template.md`. Confirmed by a person: none.
**[C]** CLDR 48, formatted by ICU 78. **[S]** Ministry of Education, 重訂標點符號手冊, https://language.moe.gov.tw/001/Upload/FILES/SITE_CONTENT/M0001/HAU/Revised_Handbook_of_Punctuation.pdf. **[S2]** W3C, https://www.w3.org/TR/clreq/. **[G]** Mozilla style guide zh-TW, https://mozilla-l10n.github.io/styleguides/zh-TW/. All read December 2026.

## Form of address and sentence form
- **您** in products, and only once in a sentence: `若您忘記密碼`, not `若您忘記您的密碼`. [G] A young brand may choose 你, then everywhere. [J]
- Buttons: verb, or verb with object: `儲存`, `刪除相片`. States: `已`, `正在` or `中`, `未`: `已關閉`, `安裝中`, `未連線`. [G for 安裝中, L]
- One source string for a button and a state needs two texts: `HOLD`, and suggest splitting the ID.

## By kind of text
| Kind | Source | Good | Weak | Why |
|---|---|---|---|---|
| Button | Save changes | 儲存變更 | 保存更改 | words of the mainland |
| State | Off | 已關閉 | 關閉 | reads as a command |
| Progress | Downloading… | 下載中… | 正在進行下載 | 進行 before a verb adds nothing |
| Error | Couldn't save. Check your connection. | 無法儲存，請檢查網路連線。 | 哎呀，有些東西出錯了！ | says what failed and what helps |
| Warning | This permanently deletes your account. | 帳號刪除後就無法復原。 | 這將會永久地刪除您的賬戶。 | condition first; 賬戶 is not usual in Taiwan |
| Form help | At least 8 characters | 至少 8 個字元 | 最少8字符 | measure word; 字符 is of the mainland |
| Question | Delete 3 photos? | 要刪除 3 張相片嗎？ | 您確定您想要刪除 3 相片嗎？ | measure word 張; 您 once at most |
| Notification | Your order has shipped | 您的訂單已出貨 | 您的訂單已經被運送了 | no 被 where nothing bad happens |

## Spelling and punctuation
- Traditional characters only; a script conversion leaves faults: 后 is 後 (after) or 后 (queen), 发 is 發 or 髮, 里 is 裡 or 里. [L]
- Full width `，。？！：；` and `、`. [S] Quotation marks 「 」, inside them 『 』. [S]
- Dash `──` and ellipsis `……` take two characters [S]; labels carry one `…` [G].
- Books 《 》, articles 〈 〉. [S]
- A space between Chinese and half-width letters or digits, none beside full-width marks. [G] In layout this is a matter of style. [S2] One way for the project.
- Marks stand in the middle of their square in Taiwan and Hong Kong, at the lower left on the mainland: use a font for the region and set the language to `zh-Hant-TW`. [S2, L]

## Numbers, units, time
- `1,234,567.5`, `80%`, `$1,250.00`, large numbers `1235萬`. Units in characters: `21.5 公斤`, `50 公里/小時`. [C] `kg` and `km/h` are understood too. [J]
- Money may need `NT$` where other dollars occur. [L]
- `2026/12/21`, `2026年12月21日`, `下午2:30`. [C] Years of the Republic (民國) only when the project asks for them. [L]
- Range with `至`. [C]

## Wording
| English | Taiwan | not (mainland) |
|---|---|---|
| software, program | 軟體, 程式 | 軟件, 程序 |
| network, connection | 網路, 連線 | 網絡, 連接 |
| information, message | 資訊, 訊息 | 信息, 消息 |
| default | 預設 | 默認 |
| video | 影片 | 視頻 |
| screen | 螢幕 | 屏幕 |
| sign in, account | 登入, 帳號 or 帳戶 | 登錄, 賬號 |
| save, delete, settings | 儲存, 刪除, 設定 | 保存, 刪除, 設置 |
| print, file | 列印, 檔案 | 打印, 文件 |

[G for 網路, L for the rest]

- Hong Kong is a locale of its own: 軟件, 網絡, 登入, 短片 or 影片, `HK$1,250.00`, `21/12/2026` with the day first, `A、B及C`. [C for formats, L for words]

## Signs of a translated text
| Sign | Sounds translated | Written here |
|---|---|---|
| 被 for every passive | 檔案已被儲存 | 檔案已儲存 |
| 進行 before a verb | 對相片進行刪除 | 刪除相片 |
| three 的 in a row | 您的帳號的密碼的變更 | 變更帳號密碼 |
| 當……的時候 for "when" | 當下載完成的時候，您會收到通知。 | 下載完成後，您會收到通知。 |
| 您 twice in one sentence [G] | 您可以變更您的密碼 | 您可以變更密碼 |
| 它, 這 for "it" and "this" | 這將停止下載。 | 下載將會停止。 |
| a word a conversion let through [L] | 軟件默認設置 | 軟體預設設定 |

`被` is right for what is bad for the reader: `帳號被鎖定`. Basis: [J] except where marked. A sign is a place to look, no fault by itself.

## Points easily missed when translating into Chinese
Measure words, order, plural `other`, width and height: as in `zh-CN.md`. No plural is marked: "Tabs" is `分頁`. [G]

## Ask a native speaker
您 or 你 for this brand; 相片 or 照片, 帳號 or 帳戶; whether one text can serve Hong Kong (usually not).

## What the scripts apply for this locale
As for zh-CN; in addition Simplified characters, “ ” in place of 「 」, and common words of the mainland.
