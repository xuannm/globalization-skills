# th-TH locale pack (Thailand)

Meaning of the marks [C] [S] [G] [L] [J] and which status is possible: `_template.md`. Confirmed by a person: none.
**[C]** CLDR 48, formatted by ICU 78. **[G]** Mozilla style guide Thai, https://mozilla-l10n.github.io/styleguides/th/ (read December 2026). No text of the Royal Society was read: such lines are [L].

## Form of address and sentence form
- `คุณ` once, or leave it out. [J] No ครับ or ค่ะ in an interface unless the voice wants it. [J]
- Neutral tone, words that everybody understands. [G]
- Buttons: verb, or verb with object: `บันทึก`, `ลบรูปภาพ`. [L]
- States: `แล้ว` for done, `กำลัง` for running, `อยู่` for lasting, `ยังไม่` for not yet: `บันทึกแล้ว`, `กำลังเชื่อมต่อ`, `ปิดอยู่`. Verbs do not change form, so without such a word a state reads as a command. [L]
- One source string for a button and a state needs two texts: `HOLD`, and suggest splitting the ID.

## By kind of text
| Kind | Source | Good | Weak | Why |
|---|---|---|---|---|
| Button | OK | ตกลง | โอเค | the usual word [G] |
| Button | Save changes | บันทึกการเปลี่ยนแปลง | ทำการบันทึกการเปลี่ยนแปลง | ทำการ adds nothing |
| State | Off | ปิดอยู่ | ปิด | reads as a command |
| Progress | Downloading… | กำลังดาวน์โหลด… | การดาวน์โหลด… | การ makes a noun |
| Error | Couldn't save. Check your connection. | บันทึกไม่สำเร็จ โปรดตรวจสอบการเชื่อมต่ออินเทอร์เน็ต | อุ๊ปส์! มีบางอย่างผิดพลาด. | what failed and what helps; no full stop |
| Warning | This permanently deletes your account. | บัญชีจะถูกลบอย่างถาวรและกู้คืนไม่ได้ | มันจะลบบัญชีของคุณตลอดไป | มัน for "it" is unusual [G] |
| Form help | At least 8 characters | อย่างน้อย 8 อักขระ | อย่างน้อยที่สุด 8 ตัวละคร | ตัวละคร is a figure in a play |
| Question | Delete 3 photos? | ลบรูปภาพ 3 รูปใช่ไหม | ลบ 3 รูปภาพทั้งหลาย? | noun, number, classifier |
| Notification | Your order has shipped | จัดส่งคำสั่งซื้อแล้ว | คำสั่งซื้อของคุณถูกส่งโดยเรา | no passive for a good thing |

## Spelling and punctuation
- No space between words, a space between clauses and around numbers and Latin letters. [L; around numbers J]
- No full stop at the end of a sentence. [G] A question with `ไหม` or `หรือไม่` needs no `?`; the mark is allowed, without a space before it. [L, G]
- Colon attached, one space after it. No commas between Thai words where a space does it. [G]
- `ๆ` with a space before and after; no space before it is also allowed by the guide, not both ways in one product. [G, simplified]
- Vowel and tone marks stay with their consonant. Two marks above each other need line height: `ที่`, `ปุ่ม`, `น้ำ`. [L]

## Numbers, units, time
- `1,234,567.5`, `80%`, `21.5°C`, `21.5 กก.`, `฿1,250.00`. Digits 0 to 9, not Thai digits. [C, G]
- **Year**: CLDR formats Thai dates in the Buddhist era: `21 ธันวาคม 2569` for 2026 [C]. The guide writes `21 ธันวาคม 2026` [G]. Both are correct; mixed they are a fault. The project decides, and says พ.ศ. or ค.ศ. where it could be misread.
- `14:30` [C] or `14.30 น.` [G]; one form.
- Plural only `other`. [C]

## Wording
- Translate where the Thai word is known; otherwise write the usual loanword in Thai letters (`เซิร์ฟเวอร์`, `ไฟล์`); product names stay in Latin letters. In this order. [G]
- `โปรด` or `กรุณา`, one of them, and only where something is asked. [J]

## Signs of a translated text
| Sign | Sounds translated | Written here |
|---|---|---|
| ทำการ before a verb | ทำการลบไฟล์ | ลบไฟล์ |
| มีการ before a verb | มีการเปลี่ยนแปลงรหัสผ่านแล้ว | เปลี่ยนรหัสผ่านแล้ว |
| ถูก for every passive | รูปภาพถูกบันทึกแล้ว | บันทึกรูปภาพแล้ว |
| มัน for a thing [G] | มันจะหยุดการดาวน์โหลด | การดาวน์โหลดจะหยุดลง |
| ของคุณ after every noun | ใส่รหัสผ่านของคุณในบัญชีของคุณ | ใส่รหัสผ่านของบัญชี |
| the order of an English question [G] | อะไรคือรหัสยืนยัน | รหัสยืนยันคืออะไร |
| an s on a Latin word [G] | ลบ URLs | ลบ URL |
| "successfully" | บันทึกไฟล์อย่างประสบความสำเร็จ | บันทึกไฟล์แล้ว |

`ถูก` is right for what is bad for the reader: `บัญชีถูกระงับ`. Basis: [J] except where marked. A sign is a place to look, no fault by itself.

## Points easily missed when translating into Thai
- A counted noun needs its classifier behind the number: `รูปภาพ 3 รูป`, `อุปกรณ์ 2 เครื่อง`, `ข้อความ 5 ข้อความ`, `ไฟล์ 4 ไฟล์`. [L]
- Lines break between words, and there are no spaces to find them: the platform needs a dictionary. Look at the picture; mark breaks in titles by hand where the platform allows it. [L]
- The font must have Thai letters at the size used; loopless fonts are harder to read in small sizes for some readers. [J]

## Ask a native speaker
Politeness; Buddhist or common era; loanword or Thai word for central terms; line breaks in titles.

## What the scripts apply for this locale
`qa_check.py`: numbers, plural branches. `l10n_language.py look`: marks without their consonant, a full stop at the end, `ทำการ`, `มัน`; `drift`: โปรด and กรุณา. Word breaks are seen only in the picture.
