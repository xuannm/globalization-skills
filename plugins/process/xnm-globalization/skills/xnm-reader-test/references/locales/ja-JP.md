# ja-JP locale pack (Japan)

Meaning of the marks [C] [S] [G] [L] [J] and which status is possible: `_template.md`. Confirmed by a person: none.
**[C]** CLDR 48, formatted by ICU 78. **[S]** Agency for Cultural Affairs, 公用文作成の考え方, https://www.bunka.go.jp/seisaku/bunkashingikai/kokugo/hokoku/pdf/93731901_01.pdf. **[S2]** W3C, Requirements for Japanese Text Layout, https://www.w3.org/TR/jlreq/. **[G]** Mozilla style guide Japanese, https://mozilla-l10n.github.io/styleguides/ja/. All read December 2026. [S] is written for authorities: products follow it in spelling, not in tone.

## Form of address and sentence form
- No `あなた`. Leave the subject out, or name the thing: `アカウント`, `お使いの端末`. [G for leaving the subject out, L]
- Sentences in です/ます, one level in the whole product. [G, S for one style in a document]
- Buttons, menu items, titles: noun without する, `保存`, `削除`, or the plain verb where a noun would be unclear: `開く`, `もう一度試す`. One pattern for each kind of element. [G for nouns, J for the choice]
- A check box ends in a verb: `通知を受け取る`. [G]
- States: noun with `済み`, `中`, or オン/オフ: `接続済み`, `接続中`, `オフ`. [J]
- Requests: `〜してください`. In service texts `ご確認ください`. Not `〜しなさい`, and no stacked honorifics (`ご覧になられる`). [L; the level J]
- One source string for a button and a state needs two texts: `接続` (button), `接続済み` (state). `HOLD`, and suggest splitting the ID.

## By kind of text
| Kind | Source | Good | Weak | Why |
|---|---|---|---|---|
| Button | Save changes | 変更を保存 | 変更を保存してください | a button is no request |
| State | Connected | 接続済み | 接続されました | a sentence in place of a label |
| Progress | Downloading… | ダウンロード中… | ダウンロードする… | the plain verb reads as a command |
| Error | Couldn't save. Check your connection. | 保存できませんでした。ネットワーク接続を確認してください。 | おっと！何かが間違っていました。 | says what failed; the joke does not carry over |
| Warning | This permanently deletes your account. | アカウントを削除すると、元に戻せません。 | これはあなたのアカウントを永久に削除します。 | condition first, consequence last; no "this" as an actor |
| Form help | At least 8 characters | 8文字以上で入力してください | 最低8つのキャラクターが必要です | false friend; 以上 keeps the edge |
| Question | Delete 3 photos? | 3枚の写真を削除しますか？ | あなたは3の写真を削除したいですか？ | counter 枚; no question about wishes |
| Notification | Your order has shipped | ご注文の商品を発送しました | あなたの注文は出荷されました | the shop speaks, politely, in the active |

## Spelling and punctuation
- `。` and `、`, full width. No `。` on buttons, labels and titles. [S for the marks, J for labels] `？` and `！` full width. [G]
- Quotation marks `「 」`, inside them `『 』`. [G]
- Katakana full width, Latin letters and digits half width. [G]
- Long sound at the end of loanwords with ー: `コンピューター`, `ユーザー`, `サーバー`. [S, G] Settled exceptions: `ソフトウェア`, `エンジニア`, `セキュリティ`. [G]
- Compound loanwords without space and without `・`: `ファイル名`, `ホームページ`. [G]
- Helping words in hiragana: `できる`, `ください`, `とき`, `こと`, `ため`, not 出来る, 下さい, 時, 事, 為. [S, G]
- Space between Japanese and Latin letters: layout can make it (a quarter em) [S2]; some guides type a half-width space [G]. Choose one for the project.
- A line does not begin with `。、」）`, ー or a small kana, and does not end with an opening mark. [S2]

## Numbers, units, time
- `1,234,567.5`, `80%`, `21.5°C`, `21.5 kg`. Large numbers: `1235万`. [C]
- Money: `￥1,250` [C] or `1,250円` [L]. No decimals in yen. One form in the project.
- `2026/12/21`, `2026年12月21日`, `14:30`. [C] Year first, always. Western years; the Japanese era only when the project asks for it. [J]
- Range with `～`. List: `A、B、C`. [C]
- A limit keeps its edge: `以上` and `以下` include the number, `超える` and `未満` do not. [S] `から` for a start, `より` only for a comparison. [S]

## Wording
- Kanji for the meaning, katakana for words of technology that everybody uses. Do not coin a katakana word where a usual Japanese one exists: `設定`, `検索`, `共有`. [J]
- Names of customers with `様`, in a neutral list `さん` or nothing. Family name first. [L; which one J]
- Set the language of the text to `ja` in the product: the same code point has other shapes in a Chinese font. [L]

## Signs of a translated text
| Sign | Sounds translated | Written here |
|---|---|---|
| することができます [G] | 名前を変更することができます。 | 名前を変更できます。 |
| あなたの | あなたのパスワードを入力してください | パスワードを入力してください |
| three の in a row | アカウントの設定の言語の変更 | アカウント設定で言語を変更 |
| これは, それは for "this" and "it" | これはダウンロードを停止します。 | ダウンロードを停止します。 |
| によって for "by" | ファイルは管理者によって削除されました。 | 管理者がファイルを削除しました。 |
| "successfully" | 正常に保存されました。 | 保存しました。 |
| the condition at the end | 接続を確認してください、保存できない場合は。 | 保存できない場合は、接続を確認してください。 |
| "in order to" | 続けるために、ログインしてください。 | 続けるにはログインしてください。 |

`によって` is right for a cause or a means. `これは` is right where a thing on the screen is pointed at. Basis: [J] except where marked. A sign is a place to look, no fault by itself.

## Points easily missed when translating into Japanese
- A number needs its counter: `件` for entries and messages, `個` for things, `人` or `名`, `枚` for photos and sheets, `台` for devices, `回` for times. With an unknown noun: `{name}：{count}件`. [L]
- Plural only `other`. No plural mark. [C]
- The verb comes last, and the negation in it: look at the end when a text is cut. A condition stands first. [L]
- Word order changes: number the variables and never build a sentence from pieces. [L]
- Forms: family name and given name in this order, and a field for the reading (フリガナ) where the business needs it. [L]
- Shorter in characters than English, but wider and with more height. Reckon in full widths. [J]

## Ask a native speaker
Politeness for this brand (する, してください, ご〜ください, させていただく); noun or verb on buttons; loanword or Japanese word for each central term.

## What the scripts apply for this locale
`qa_check.py`: numbers, plural branches. `l10n_language.py look`: `あなた`, half-width katakana, full-width digits and letters, Western marks after Japanese, `することができます`, helping words in kanji; `drift`: です/ます and だ/である. Counters, politeness and line breaks are read or seen in the picture.
