# tr-TR locale pack (Türkiye)

Meaning of the marks [C] [S] [G] [L] [J] and which status is possible: `_template.md`. Confirmed by a person: none.
**[C]** CLDR 48, formatted by ICU 78. **[S]** Türk Dil Kurumu (TDK), the language authority, spelling rules: https://tdk.gov.tr/icerik/yazim-kurallari/ with the pages `kesme-isareti/`, `buyuk-harflerin-kullanildigi-yerler/`, `sayilarin-yazilisi/`, `noktalama-isaretleri-aciklamalar/`, `kisaltmalar/`, `soru-eki-mi-mi-mu-munun-yazilisi/`; the sounds, https://yazim.tdk.gov.tr/content/02-sesler-ve-ses-uyumlari.html; and four answers at https://tdk.gov.tr/icerik/sikca-sorulan-sorular/: `saatlerin-yazimi-nasil-olmalidir-dogru-olan-13-30-mu-yoksa-1330-mudur/`, `c-derece-santigrat-isaretiyle-sayi-arasinda-bosluk-birakilir-mi/`, `yuzde-isaretiyle-sayi-arasinda-bosluk-birakilir-mi-2/`, `yabanci-ozel-adlara-ekler-nasil-getirilir-2/`. **[S2]** Central bank, the lira sign, https://tcmb.gov.tr/wps/wcm/connect/TR/TCMB%2BTR/Main%2BMenu/Banka%2BHakkinda/Sikca%2BSorulan%2BSorular/TL%2BSimgesi. **[S3]** W3C, CSS Text 3, https://www.w3.org/TR/css-text-3/. **[G]** Mozilla style guide Turkish, https://mozilla-l10n.github.io/styleguides/tr/. **[G2]** Proton, guidance for Turkish, https://localize.proton.me/t/guidance-for-turkish/111. **[G3]** Onetime Secret, notes for Turkish, https://docs.onetimesecret.com/tr/translations/export-guide/. All read January 2027.

## Form of address and sentence form
- **siz** with its endings, `sen` nowhere beside it. [G3] `sen` only when the voice of the product asks for it. [J] The endings say it; the word `siz` itself is mostly left out. [L]
- Buttons: the bare verb, object first: `Dosyayı aç`, `Kaydet`. [G, G3] It has the form of `sen` and is still neutral on a button; it does not clash with `siz` in the sentences. [J]
- Instructions in a sentence: `-in`, `-ın`: `Parolanızı girin.` `-iniz` (`giriniz`) is stiffer; one of them. [J]
- States: adjective or finished passive: `Kamera kapalı`, `Bağlandı`. `Kapat` is the command. [L] Messages about what happened: passive past, `Dosya silindi`. [G3]
- The verb stands at the end; "if", "when" and "to do this" go before the main clause: `Devam etmek için bir dosya seçin.` [L]

## By kind of text
| Kind | Source | Good | Weak | Why |
|---|---|---|---|---|
| Button | Save changes | Değişiklikleri kaydet | Değişiklikleri Kaydediniz | bare verb; capital only at the start [G] |
| State | Signed in | Oturum açık | İmzalandı | that is a signed paper |
| Progress | Downloading… | İndiriliyor… | İndirme… | -iyor shows that it runs |
| Error | Couldn't save. Check your connection. | Değişiklikler kaydedilemedi. İnternet bağlantınızı kontrol edin. | Hata! Bir şeyler yanlış gitti. | what failed and what helps |
| Warning | This permanently deletes your account. | Hesabınız kalıcı olarak silinecek. Bu işlem geri alınamaz. | Bu, hesabınızı kalıcı olarak siler. | "bu" as an actor copies the English |
| Form field | Email address | E-posta adresi | Email adresi | the Turkish word is usual |
| Form help | At least 8 characters | En az 8 karakter | Minimum 8 karakterler | singular after a number |
| Question | Delete 3 photos? | 3 fotoğraf silinsin mi? | 3 fotoğrafları sil? | a question needs mi |
| Notification | Your order has shipped | Siparişiniz kargoya verildi | Siparişiniz gemiye yüklendi | "shipped" has nothing to do with a ship |

## Spelling and punctuation
- **Two letters i**: `i` has the capital `İ`, `ı` has the capital `I`. `iptal` → `İPTAL`, `ışık` → `IŞIK`. `Iptal` and `INDIR` are faults. [L] Code must know the language: `lang="tr"` for CSS [S3], `toLocaleUpperCase("tr")`; file names, keys and tags are changed without the Turkish rule, or `FILE` becomes `fıle`. [L]
- **Apostrophe** between a name, a number or an abbreviation and its case ending: `İzmir’de`, `21 Aralık’a kadar`, `8’inci`, `km’ye`. None after names of institutions and firms (`Sağlık Bakanlığına`), nor before the plural and endings that make a new word (`İzmirli`). [S] Products often keep it after a brand: `Chrome’u aç`. Decide once. [J] The form ’ [G].
- The ending follows the sound: for a foreign name as it is pronounced, `Google’da`; for capitals the last letter as it is read, `USB’ye`; for small abbreviations the full word, `km’ye`. [S for the rule]
- Capitals: only the first word of a command, an option, a button. [G, G2] Window titles: each word [G] or only the first [G2]; decide. In such titles `ve`, `ile`, `veya`, `mi` stay small. [S] Languages and nations take a capital; months and weekdays only in a full date: `21 Aralık 2026 Pazartesi`, but `her pazartesi`. [S]
- The question word stands apart and follows the vowel before it: `Silinsin mi?`, `Kapatılsın mı?`, `Emin misiniz?` [S] Apart too: `her şey`, `hoş geldiniz`, and `de`, `da` for "also" (`Ayarlar da` "the settings too", `Ayarlarda` "in the settings"). [L]
- No comma before or after `ve`, `veya`. [S] `&` becomes `ve`. [G, G2] No space before a mark [S], no full stop on buttons and titles [G2].
- `â` only where the meaning asks: `kâr` profit, `kar` snow. [L]

## Numbers, units, time
- `1.234.567,5`, four digits with a point too: `1.234,5`. [C, S]
- **Percent before the number, no space**: `%80`. [C, S] With an ending `%80’i`. Before a variable the sign is text: `%{count}`; in printf it is `%%%d`. [L]
- `21,5 kg` [C, S]. Degrees: CLDR `21,5°C` [C], TDK a space, `21,5 °C` [S]; one form.
- `₺1.250,00` [C]: the sign to the left, no space [S2]. In shops also `1.250,00 TL`. [J]
- `21.12.2026`, `21 Aralık 2026`. [C]
- **Clock**: `14:30` [C]. TDK wants a point, `14.30` [S]. Screens mostly follow CLDR: let the formatter write it, use the point where official spelling is asked for. [J]

| Branch | Numbers | Text for "files" | Note |
|---|---|---|---|
| one | 1 | {count} dosya | the same text as other |
| other | 0, 2 to 1000 | {count} dosya | singular after every number |

[C for the branches, G2 and L for the singular] The same after `birkaç` and `kaç`: `birkaç dosya`. Without a number the plural is right: `Dosyalar silindi`. The verb stays singular: `3 dosya silindi`. Case endings go on the noun: `3 dosyayı sil`. [L]

## Wording
- Turkish word where people know it: `parola` or `şifre`, `bilgisayar`, `indir`, `yükle`; one word for one thing. `yükle` is used for upload, load and install: say which. [J]
- Feature names written with capitals in English are small in Turkish; product names stay as they are. [G]
- No English plural s on a loanword. [G2]

## Signs of a translated text
| Sign | Sounds translated | Written here |
|---|---|---|
| başarıyla in every message | Dosya başarıyla yüklendi. | Dosya yüklendi. |
| lütfen in every request | Lütfen adınızı girin. | Adınızı girin. |
| tarafından for "by" | Dosya yönetici tarafından silindi. | Dosyayı yönetici sildi. |
| sahip olmak for "have" | 3 yeni mesaja sahipsiniz. | 3 yeni mesajınız var. |
| "this" as subject | Bu, tüm fotoğraflarınızı siler. | Tüm fotoğraflarınız silinir. |
| "your" before every noun [G2] | Telefonunuzu parmak izinizle koruyun | Telefonu parmak iziyle koruyun |
| a verb made into a noun | Silme işlemini gerçekleştir | Sil |
| capitals in each word [G] | Yeni Klasör Oluştur | Yeni klasör oluştur |

`lütfen` is right where the user is asked for a favour or must wait; `tarafından` where the doer is the news. Basis: [J] except where marked. A sign is a place to look, no fault by itself.

## Points easily missed when translating into Turkish
- **Endings on a variable** change with its last vowel and consonant: `Ankara’da`, `İzmir’de`, `Sinop’ta`. [S] Put a noun after the variable and give it the ending: `{name} dosyasını sil`, `{date} tarihine kadar`, not `{name}’i sil`. [G, G2] The same for numbers: `3’e`, `6’ya`. [L]
- **Chains of nouns**: the last one takes the ending, `hesap ayarları`, `kullanıcı adı`, not `hesap ayarlar`. More than three nouns: split. [L, J]
- No gender, no article. `bir` only for "one" or "a certain": `Dosya seçin` and `Bir dosya seçin` are both right. [L]
- Texts put together from pieces break, because object and verb change places: whole sentences only. [L]
- Few but long words: look at narrow buttons and tabs. [J]

## Ask a native speaker
siz or sen for this voice; capitals in window titles; the apostrophe after brand and firm names; `parola` or `şifre`; `14:30` or `14.30`.

## What the scripts apply for this locale
`qa_check.py`: numbers, plural branches. `l10n_language.py look`: `Iptal` for `İptal`, an ending on a variable, a plural noun after a number, % behind the number, ₺ behind the amount, the apostrophe after an institution, `mi` joined to its word, `başarıyla`; `drift`: siz and sen. Vowel harmony, noun chains and the order of the sentence are read by a person or an assistant.
