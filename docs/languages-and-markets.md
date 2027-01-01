# New languages, new markets

## A language
"Add Thai and Indonesian." The languages are added, and translation can begin. Beside it a profile grows:

```mermaid
flowchart TD
  A["Language named"] --> S["Standard facts: signs, dates,<br/>plurals, direction"]
  A --> O["Open points: address, politeness,<br/>words that stay in English"]
  S --> G["GENERATED"]
  O --> P["Proposals with reasons: PROVISIONAL"]
  G --> P
  P --> I["Checked by another session: AI_REVIEWED"]
  I --> V["Tried in the product, looked at by<br/>somebody who knows it: VALIDATED"]
  V --> J["Accepted by the project: PROJECT_APPROVED"]
```

A translation does not have to wait for the end of this way. It says on which state it rests. The standard facts come from CLDR if the Python package `babel` is there; without it they are left open and not guessed.

**Vietnamese:** "Thêm tiếng Thái và tiếng Indonesia, còn thiếu gì thì liệt kê ra."
**Vietnamese:** "App mình bán ở Đức được chưa, còn vướng gì?"

## A language in detail
Twenty-four locales have a pack of their own: address, wording for each kind of text with good and weak examples, marks, numbers, signs of a translated text. Each line says what it rests on.

**Right to left:** Arabic, Hebrew, Persian and Urdu. Arabic is written alike in all countries, but digits, months and money differ: the pack is for Saudi Arabia, and a table says what changes for the Emirates, Egypt and Morocco.

**Does it sound translated?** Each pack has a table of the usual signs: the sentence as a translation says it, and as somebody writes it there. It also says where the same words are right. Such a sign is a suggestion, not an error.

| Mark | Rests on | Ask a native speaker? |
| --- | --- | --- |
| C | CLDR | no |
| S | a published standard or official spelling | no |
| G | a published style guide; your project may choose otherwise | no |
| L | grammar or dictionary knowledge, no page read | only in a dispute |
| J | judgement: tone, naturalness | yes |

You do not have to wait for a native speaker. Ordinary texts can reach `AI_CHECKED`; warnings, money and legal texts stay at `CHECKED` until somebody who knows the language has read them.

**Vietnamese:** "Dịch sang tiếng Nhật, chỗ nào cần người Nhật xác nhận thì ghi ra."
**Vietnamese:** "Bản tiếng Ả Rập này đọc có giống văn dịch không, sửa lại giúp và cho mình xem trước sau."

## Readers
`xnm-reader-test` writes a script in the language of the readers: read, retell, act. It reads the notes afterwards and says whether the translation, the source, a term or the layout is at fault. Finding and paying people is up to you.

One reader who misreads a warning, a price or another text of Risk 1 blocks it for this language, also if it was approved before. The result says who has it now. It is free again when the words were changed, checked, and read rightly by as many new readers.

**Vietnamese:** "Soạn câu hỏi để 5 người Thái đọc thử mấy cảnh báo này."

## One text, wrong in many languages
Then the cause is mostly shared: an unclear source, a missing role, a term, too little room. `xnm-translation-qa` lists such texts and says where one repair helps all languages.

**Vietnamese:** "Câu này sai ở 5 thứ tiếng, lỗi nằm ở đâu?"

## A market
Language and market are two things. The markets are yours: the library presets none and recommends none.

```mermaid
flowchart LR
  S["Shipped: 257 countries and areas,<br/>13 groups to start from"] --> H["What holds in a market"]
  M["Your table: markets, groups,<br/>rules, proofs"] -- "goes before" --> H
  U["Update of the plugin"] --> S
  U -. "never touches" .-> M
```

`python scripts/l10n_market.py start "European Union, IN, Quebec=CA" --out Markets.csv` makes the table, also as `.xlsx`. The assistant does it when you say which markets you sell in. Then add only what differs:

| Market | Enabled | Rule | Value | Does |
| --- | --- | --- | --- | --- |
| IN | yes | | | India is in |
| European Union | yes | | | all its countries are in |
| MT | no | | | except this one |
| North | yes | Includes | SE, NO, DK | a group of your own |
| Southeast Asia | yes | Includes | VN, TH, MY | a ready group, cut to what you need |
| Quebec | yes | Based on | CA | a market that is no country |
| * | | Clock | 24 hours | a rule for all |
| DE | | Opening hours | Mo to Fr | a rule nobody but you knows |
| * | | Topic: field | not needed | a topic of the launch list you do not need; the reason goes into Note |
| * | | Topic: partner training | open | a topic of your own |

The nearer line wins: all, group, country, your own market. `show` says for each line where it comes from and what it replaced, `check` finds names nobody knows and contradictions, `compare` shows only what differs, `ready` lists what is left before each market opens. "Done" needs a proof, and names, content, privacy, access and rules of the field need a person. What the law asks for is a question to those responsible, with the official source if one was read; for most markets the library ships none and says so.

The limits of app stores work the same way: the known numbers carry source and day, and a file of yours goes before them (`store_check.py --limits`).

**Vietnamese:** "Mình bán ở Đức, Ấn Độ và Việt Nam, lập bảng thị trường giúp mình."
**Vietnamese:** "Nhóm Bắc Âu của mình chỉ gồm Thụy Điển và Na Uy, sửa lại giúp."

## What people there expect
`xnm-market-culture` asks topic by topic: formality, signs of trust, amount of information, symbols, people in pictures, ways to pay. Models such as those of Hofstede and Hall give questions, never answers. Each statement names its basis, what speaks against it, and a test.

Each statement is sorted, and the kind says how far it may go:

| Kind | Is | May lead to |
| --- | --- | --- |
| Fact | law, a service that does not work there, a count | a change |
| Convention | usual there, nobody has to | a test, or something offered in addition |
| Assumption | could be true, not shown | a test |
| Stereotype | says what people are | nothing: written anew, or dropped |

What holds becomes a decision about steps (UX), look (UI), words (content) or what the product does by itself (behaviour), with evidence and an owner. Parts are judged one by one, without a total score. What may insult or shut somebody out waits for a person of the market.

A finding holds for the people it was made with. If it would help people elsewhere too, it is repaired for everybody; only what is left becomes a variant for a market. The skill also plans how to find out what is open (visits, diaries, interviews, tests, posts), says when two markets may be compared at all, and how to see whether a change worked. It plans; the talks are held by people.

**Vietnamese:** "Người dùng ở Nhật nhìn vào đâu để tin một cửa hàng online?"
**Vietnamese:** "App này có hợp với người dùng Indonesia không, chỗ nào cần sửa và dựa vào đâu?"
**Vietnamese:** "Mấy nhận định này về khách Đức, cái nào là dữ kiện, cái nào là định kiến?"
**Vietnamese:** "Cần nghiên cứu gì ở Brazil trước khi đổi trang thanh toán, làm theo cách nào?"
**Vietnamese:** "Viết lại câu slogan này cho thị trường Thái, giữ ý chứ không dịch từng chữ."

## What of the design changes
`xnm-global-ui` goes through layout, flow, pictures, content, payment and sign-in. The design stays the same unless there is a reason: law, something that does not work there, or a measurement. What is only usual there is tested first. The result is a table, and a one-page brief for each market that differs: change, keep, test, ask.

**Vietnamese:** "Trang thanh toán này sang Đức và Nhật cần đổi gì, giữ gì?"
**Vietnamese:** "Làm brief thiết kế một trang cho thị trường Nhật."

## The code
Some things no translation can repair: a text fixed in the code, a sentence put together from pieces, a plural made with an "s", a date in one form for all. A script finds signs of them, a pseudo language makes them visible in the running product.

**Vietnamese:** "Quét code xem chỗ nào viết cứng chữ, chỗ nào ghép câu."

| Shown by | Shows |
| --- | --- |
| script on the code | signs, a person or an assistant reads the lines |
| script on the text files | missing keys, broken letters, variables |
| pseudo language in the product | fixed texts, cut texts |
| the product with real texts | fit, order from right to left, fonts |

The repair is a job of its own: `xnm-i18n-engineering` changes the code for web, Android, Apple, Flutter, Qt and server, and sets up a check that stops new faults while old ones are reduced step by step.

Skills: `xnm-market-profile`, `xnm-market-culture`, `xnm-market-launch`, `xnm-global-ui`, `xnm-reader-test`, `xnm-i18n-readiness`, `xnm-i18n-engineering`, `xnm-localization-project`, `xnm-visual-qa`.

---

© 2026 xuannm. Globalization Skills. License CC BY-ND 4.0. Origin ID: udt-d82cbdd0c0c5
