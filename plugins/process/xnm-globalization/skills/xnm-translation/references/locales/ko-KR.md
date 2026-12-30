# ko-KR locale pack (Korea)

Meaning of the marks [C] [S] [G] [L] [J] and which status is possible: `_template.md`. Confirmed by a person: none.
**[C]** CLDR 48, formatted by ICU 78. **[S]** 한글 맞춤법 with its appendix on punctuation, https://korean.go.kr/kornorms/regltn/regltnView.do. **[S2]** W3C, Requirements for Hangul Text Layout, https://www.w3.org/TR/klreq/. **[G]** Mozilla style guide Korean, https://mozilla-l10n.github.io/styleguides/ko/. **[G2]** Toss, consumer UX guide, https://developers-apps-in-toss.toss.im/landing-page/landing-page-en/design/consumer-ux-guide. All read December 2026.

## Form of address and sentence form
- No `당신`. Leave the subject out. [G for avoiding literal pronouns, L]
- One speech level for sentences: `합니다` style or `해요` style. [L] Both are in use in products: the first in formal software, the second for example in the guide [G2]. The project decides; without an answer 합니다 with requests in `〜하세요`, and say so. [J]
- Requests: `확인하세요`, not `확인하십시오`. [G]
- Buttons: noun, `저장`, `삭제`, `로그인`; native verbs as noun with -기: `열기`, `닫기`, `공유하기`. [G]
- A sentence with a full stop stays a sentence, a source without one becomes a noun phrase: `Update failed.` is `업데이트에 실패했습니다.`, `Update failed` is `업데이트 실패`. [G]
- States: noun with `됨`, `중`, or the adjective noun: `연결됨`, `꺼짐`, `사용 중`. The button is `끄기`, the state `꺼짐`: two texts, `HOLD` if there is one ID. [J]

## By kind of text
| Kind | Source | Good | Weak | Why |
|---|---|---|---|---|
| Button | Save changes | 변경 사항 저장 | 변경 사항을 저장하십시오 | a button is no request |
| State | Off | 꺼짐 | 끄기 | -기 is the command |
| Progress | Downloading… | 다운로드 중… | 다운로딩… | the English -ing form is not taken over |
| Error | Couldn't save. Check your connection. | 저장하지 못했습니다. 인터넷 연결을 확인하세요. | 저장이 실패되었습니다. | 실패하다 is no verb that can be made passive |
| Warning | This permanently deletes your account. | 계정을 삭제하면 복구할 수 없습니다. | 이것은 당신의 계정을 영구적으로 삭제할 것입니다. | condition first; no "this", no 당신, no English future |
| Form help | At least 8 characters | 8자 이상 입력하세요 | 최소 8 캐릭터가 필요합니다 | 자 counts characters; 이상 keeps the edge |
| Question | Delete 3 photos? | 사진 3장을 삭제할까요? | 3 사진들을 삭제하는 것을 원하십니까? | counter 장, no 들, no question about wishes |
| Notification | Your order has shipped | 주문하신 상품이 발송되었습니다 | 당신의 주문이 배송되었습니다 | 배송되다 is read as delivered; politeness sits in 주문하신 |

## Spelling and punctuation
- Words are separated by spaces; a particle is attached to its word, also after Latin letters and digits: `PDF를`, `3을`. [S, S2]
- Dependent nouns stand apart: `할 수 있습니다`, `알 수 없는 오류`, `삭제한 것`. [S]
- Counters stand apart after a word, and may be attached after a digit: `사진 3장`, `3개`. [S]
- Western `.` `,` `?` `!`, quotation marks “ ” and inside them ‘ ’. [S] No full stop on titles, labels and buttons. [S for titles]
- A colon is attached to the word before it, a space follows; none in a clock time. [S] Ellipsis: six dots, three are allowed; on screen `…`. [S]
- `~` for ranges without spaces: `9시~18시`. [S] CLDR formats a range with spaces: ` ~ `. [C] One form in the project.
- Line breaks: between words or between syllables, chosen once. For titles and buttons between words is easier to read (`word-break: keep-all`). [S2 for the choice, J for the advice] No break inside a number or between number and unit. [S2]

## Numbers, units, time
- `1,234,567.5`, `80%`, `21.5°C`, `21.5kg`, `50km/h`: no space before the unit. Large numbers `1235만`. [C]
- `₩1,250` [C] or `1,250원` [L]. No decimals. One form in the project.
- `2026. 12. 21.` with the last full stop, `2026년 12월 21일`, `오후 2:30`. [C, S]
- A limit keeps its edge: `이상` and `이하` include the number, `초과` and `미만` do not. [L]
- List: `A, B 및 C`. [C] In friendly texts `A, B, C`. [J]

## Wording
- Short, active, positive: say what can be done. Few 시 of respect; no chains of Sino-Korean nouns. [G2]
- A dialog that is only closed has `닫기`, not `취소`: 취소 suggests that something is undone. [G2]
- Loanwords as products use them: `로그인`, `다운로드`, `파일`. Follow the glossary for the rest. [J]

## Signs of a translated text
| Sign | Sounds translated | Written here |
|---|---|---|
| 당신의 | 당신의 비밀번호를 입력하세요 | 비밀번호를 입력하세요 |
| 에 의해 for "by" | 파일이 관리자에 의해 삭제되었습니다. | 관리자가 파일을 삭제했습니다. |
| a passive made twice | 설정이 변경되어졌습니다. | 설정이 변경되었습니다. |
| 들 on every plural | 사진들을 선택하세요 | 사진을 선택하세요 |
| "have" | 3개의 새 메시지를 가지고 있습니다. | 새 메시지가 3개 있습니다. |
| "do you want to" | 로그아웃하는 것을 원하십니까? | 로그아웃할까요? |
| 성공적으로 | 성공적으로 저장되었습니다. | 저장했습니다. |
| "it" and "this" | 이것은 다운로드를 중지합니다. | 다운로드가 중지됩니다. |

`들` is right for people and where the many are meant one by one. `에 의해` stays in law and science. Basis: [J] except where marked. A sign is a place to look, no fault by itself.

## Points easily missed when translating into Korean
- The particle depends on the last letter: 을/를, 이/가, 은/는, 과/와, (으)로. After a variable put a noun that is known: `{name} 항목을 삭제할까요?` [G]; `을(를)` only where nothing else is possible. [L]
- Counters: `개` things, `명` people, `장` photos and sheets, `건` messages and cases, `대` devices, `번` times. [L]
- Plural only `other`. [C]
- The verb and its negation come last: look at the end when a text is cut. [L]
- One name field; the family name comes first and has mostly one syllable. [L]

## Ask a native speaker
합니다 or 해요 for this brand; how much 시; loanword or Korean word for central terms.

## What the scripts apply for this locale
`qa_check.py`: numbers, plural branches. `l10n_language.py look`: `당신`, `에 의해`, `되어지`, a particle right after a variable, `할수 있` without its space; `drift`: 합니다 and 해요. Other spacing is read: there is no safe pattern for it.
