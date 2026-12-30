# id-ID locale pack (Indonesia)

Meaning of the marks [C] [S] [G] [L] [J] and which status is possible: `_template.md`. Confirmed by a person: none.
**[C]** CLDR 48, formatted by ICU 78. **[G]** Mozilla style guide Indonesian, https://mozilla-l10n.github.io/styleguides/id/ (read December 2026). It points to the official spelling guide (PUEBI), which was not read here: such lines are [L].

## Form of address and sentence form
- **Anda**, always with a capital, for one person and for several. [G] `kamu` only for a brand that wants it, then everywhere. [J] Not `kau`, `engkau`. [G]
- Formal, simple, no slang and no dialect. [G]
- Buttons: verb without prefix: `Simpan`, `Hapus`, `Batalkan`. In sentences the full form: `Anda dapat menyimpan perubahan`. [L]
- States: `di-` form, `ter-` form or adjective: `Disimpan`, `Tersambung`, `Nonaktif`. [L; the choice J]

## By kind of text
| Kind | Source | Good | Weak | Why |
|---|---|---|---|---|
| Button | Create | Buat | Ciptakan | everyday word [G] |
| Button | Save changes | Simpan perubahan | Menyimpan perubahan | the stem is the command |
| State | Connected | Tersambung | Sambungkan | -kan is the command |
| Progress | Downloading… | Mengunduh… | Sedang di unduh… | di- is attached to its verb |
| Error | Couldn't save. Check your connection. | Perubahan tidak dapat disimpan. Periksa koneksi internet Anda. | Ups! Sesuatu telah salah. | what failed and what helps |
| Warning | This permanently deletes your account. | Akun akan dihapus secara permanen dan tidak dapat dipulihkan. | Ini akan menghapus akun Anda selamanya. | "ini" as an actor copies the English |
| Form help | At least 8 characters | Minimal 8 karakter | Setidaknya 8 huruf-huruf | no doubling after a number |
| Question | Delete 3 photos? | Hapus 3 foto? | Apakah Anda yakin ingin menghapus 3 foto-foto? | short; no doubling |
| Notification | Your order has shipped | Pesanan Anda sudah dikirim | Pesanan Anda telah berhasil dikirim | "berhasil" adds nothing |

## Spelling and punctuation
- The prefix `di-` is attached to a verb, the preposition `di` stands apart before a place: `dihapus`, `di perangkat`, `di sini`. The most frequent spelling fault. [L]
- `Anda` with a capital [G]; days, months and languages take a capital too: `Senin`, `Desember`, `bahasa Indonesia` (the name). [L]
- Doubling with a hyphen: `file-file`, `masing-masing`. [L] Western marks without a space before them; quotation marks “ ”. [L]
- Capital for the first word only, or for each word in titles: one way for the project. [J]

## Numbers, units, time
- `1.234.567,5`, `80%`, `21,5°C`, `21,5 kg`, `50 km/j`. [C] `km/h` is also understood. [J]
- `Rp 1.250` with a no-break space, without decimals. [C]
- `21/12/2026`, `21 Desember 2026`, time with a point: `14.30`. [C; four digits of the year in the short date J]
- Plural only `other`. [C]

## Wording
- Indonesian word where it is alive: `unduh`, `unggah`, `tautan`, `surel` or `email` (one of them), `kata sandi` or `password`. [J; `email` and `password` occur in products everywhere]
- Idioms: find an Indonesian one, or write the plain meaning. [G]
- Malaysian is another language in words and forms of address. Never reuse. [L]

## Signs of a translated text
| Sign | Sounds translated | Written here |
|---|---|---|
| adalah for every "is" | Kata sandi adalah salah | Kata sandi salah |
| a doubled noun for every plural | Pilih foto-foto untuk dihapus | Pilih foto yang akan dihapus |
| Anda in each clause | Jika Anda keluar, Anda harus masuk lagi. | Jika keluar, Anda harus masuk lagi. |
| "this will" | Ini akan menghapus akun Anda. | Akun Anda akan dihapus. |
| telah berhasil, berhasil di- | Aplikasi telah berhasil diperbarui | Aplikasi sudah diperbarui |
| silakan in each line | Silakan masukkan kata sandi | Masukkan kata sandi |
| "by" where it is known | Pesanan Anda telah dikirim oleh kami | Pesanan Anda telah dikirim |

`adalah` is right between two nouns in a definition. `oleh` is right where who did it is the news. Basis: [J] except where marked. A sign is a place to look, no fault by itself.

## Points easily missed when translating into Indonesian
- No tense: `sudah` (done), `sedang` (now), `akan` (to come), `belum` (not yet) carry it. `belum` and `tidak` differ: not yet, not. [L]
- `tidak` denies verbs and adjectives, `bukan` nouns. [L]
- `kita` includes the reader, `kami` does not: a company says `kami`. [L]
- The passive with `di-` is natural here where English has the active. [J]
- Some words are long and need room: `pemberitahuan`, `mempertimbangkan`. [J]

## Ask a native speaker
Anda or kamu; loanword or Indonesian word for central terms; title case.

## What the scripts apply for this locale
`qa_check.py`: numbers, plural branches. `l10n_language.py look`: `anda` in small letters, a doubled noun after a number, `di` split from common verbs, `disini`; `drift`: Anda and kamu.
