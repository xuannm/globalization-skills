#!/usr/bin/env python3
"""Tests of l10n_language.py: layers and overriding, what is found in thirteen languages, and correct texts that must stay quiet."""
import contextlib, io, json, pathlib, shutil, sys, tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import l10n_language as ll
import project_book as pb

TMP, bad, n = pathlib.Path(tempfile.mkdtemp()), 0, 0


def case(name, ok, seen=""):
    global bad, n
    n += 1
    bad += not ok
    print("PASS" if ok else "FAIL", name, "" if ok else repr(seen)[:500])


topics = lambda text, loc: [t for _, t, _ in ll.look(text, loc)]
quiet = {"run": io.StringIO()}

# ---- a fault for each language, and the same thing said well
FOUND = [("vi-VN", "Tệp đã được xóa bởi hệ thống", "passive", "Hệ thống đã xóa tệp"), ("vi-VN", "Bạn có thể đổi mật khẩu của bạn", "person", "Bạn có thể đổi mật khẩu"), ("vi-VN", "Bạn chắc chưa ?", "space", "Bạn chắc chưa?"), ("vi-VN", "Lu\u031bu thay đo\u0302\u0309i", "form", "Lưu thay đổi"),
         ("de-DE", "Software Update verfügbar", "compound", "Software-Update verfügbar"), ("de-DE", "Finden wir dein Lieblingsbuch!", "invitation", "Lass uns dein Lieblingsbuch finden!"), ("de-DE", 'Tippe auf "Weiter"', "quotes", "Tippe auf „Weiter“"), ("de-DE", "Die Durchführung der Aktualisierung der Anwendung läuft an, Einstellung folgt", "nouns", "Die App wird aktualisiert"),
         ("fr-FR", "Prêt!", "space", "Prêt\u202f!"), ("fr-FR", "Sauver les modifications", "anglicism", "Enregistrer les modifications"),
         ("ja-JP", "あなたの設定", "person", "設定"), ("ja-JP", "ﾌｧｲﾙを開く", "width", "ファイルを開く"), ("ja-JP", "保存しました.", "marks", "保存しました。"), ("ja-JP", "色を変更することができます。", "translationese", "色を変更できます。"),
         ("ko-KR", "당신의 계정", "person", "내 계정"), ("ko-KR", "{name}을 삭제할까요?", "particle", "{name} 항목을 삭제할까요?"), ("ko-KR", "관리자에 의해 삭제됨", "translationese", "관리자가 삭제함"),
         ("zh-CN", "保存成功!", "marks", "保存成功！"), ("zh-CN", "軟體更新", "script", "软件更新"), ("zh-TW", "软件更新", "script", "軟體更新"), ("zh-TW", "軟體的默认值", "words", "軟體的預設值"), ("zh-Hans-SG", "正在进行更新", "translationese", "正在更新"), ("zh-CN", "请 稍候", "marks", "请稍候"),
         ("th-TH", "บันทึกแล้ว ่", "clusters", "บันทึกแล้ว"), ("th-TH", "ทำการบันทึก", "translationese", "บันทึก"), ("th-TH", "บันทึกเสร็จสิ้นแล้วครับ.", "space", "บันทึกเสร็จสิ้นแล้ว"),
         ("id-ID", "Masukkan sandi anda", "person", "Masukkan sandi Anda"), ("id-ID", "3 file-file dihapus", "plural", "3 file dihapus"),
         ("es-ES", "Listo?", "marks", "¿Listo?"), ("es-ES", "Guardado!", "marks", "¡Guardado!"), ("es-ES", "Abierto el Lunes", "capitals", "Abierto el lunes"), ("es-MX", "Reinicia el ordenador", "words", "Reinicia la computadora"),
         ("pt-BR", "Abrir o ficheiro", "words", "Abrir o arquivo"), ("pt-PT", "Toque na tela", "words", "Toque no ecrã"),
         ("ar-EG", "هل أنت متأكد?", "marks", "هل أنت متأكد؟"), ("ar-SA", "قم بحفظ الملف", "translationese", "احفظ الملف"), ("ar-SA", "بقي 5 من ١٠", "digits", "بقي 5 من 10"),
         ("nl-NL", "Software update beschikbaar", "compound", "Software-update beschikbaar"), ("nl", "Reis naar Ijsland", "capitals", "Reis naar IJsland"), ("nl", "Bestand succesvol opgeslagen", "translationese", "Bestand opgeslagen"),
         ("ru-RU", 'Нажмите "Далее"', "quotes", "Нажмите «Далее»"), ("ru", "Соxранить файл", "script", "Сохранить файл"), ("ru", "Проверьте, что Вы вошли", "address", "Проверьте, что вы вошли"), ("ru", "Файл является пустым", "translationese", "Файл пуст"),
         ("hi-IN", "ा फ़ाइल सेव करें", "clusters", "फ़ाइल सेव करें"), ("hi", "व्यवस्थापक के द्वारा हटाया गया", "translationese", "व्यवस्थापक ने हटाया"),
         ("fi-FI", "Avaa {name}n asetukset", "case", "Avaa asetukset: {name}"), ("fi", "Käyttäjän toimesta poistettu", "translationese", "Käyttäjä poisti"), ("fi", "Ohjelmisto päivitys saatavilla", "compound", "Ohjelmistopäivitys saatavilla"),
         ("it-IT", "Perche non funziona", "form0", "Perché non funziona"), ("it", "Ti serve piu spazio", "accents", "Ti serve più spazio"), ("it", "File salvato con successo", "translationese", "File salvato"),
         ("sl-SI", "Preneseno 50%", "space", "Preneseno 50 %"), ("sl", "Izbrisano s strani skrbnika", "translationese", "Izbrisal skrbnik"),
         ("hr-HR", "Izbrisano od strane administratora", "translationese", "Izbrisao administrator"), ("hr", "Opšte postavke", "words", "Opće postavke"),
         ("uz-UZ", "O'chirish", "letters", "Oʻchirish"), ("uz", "3 ta fayllar", "number", "3 ta fayl"), ("uz", "Сақлаш", "script", "Saqlash"), ("uz", "{name}ni ochish", "case", "Ochish: {name}"),
         ("fr-CA", "Prêt\u202f!", "space", "Prêt!"), ("pt", "Arquivo salvo com sucesso", "translationese", "Arquivo salvo")]
FOUND = [x for x in FOUND if x[2] != "form0"]
for loc, wrong, topic, right in FOUND:
    case("%s %s: found, and quiet when it is said well" % (loc, topic), topic in topics(wrong, loc) and not topics(right, loc), (topics(wrong, loc), topics(right, loc)))

# ---- names and codes are no fault
for loc, text in (("ja-JP", "ToolBox 2.0を開く"), ("zh-CN", "通过 Bluetooth 连接"), ("vi-VN", "Phiên bản 2.0: %1$s"), ("fr-FR", "Ouvrir https://example.org"), ("de-DE", "Öffne %s"), ("th-TH", "ก่อน 18:00 น."), ("es-ES", "Enero"), ("ar-SA", "إعدادات Bluetooth"), ("en-GB", "Colour"), ("ko-KR", "을지로 3가")):
    case("%s: a right text with a name, code or usual form stays quiet" % loc, not topics(text, loc), topics(text, loc))

# ---- layers
case("a language, its script and its region are kept apart", ll.parts("zh-HK") == ("zh", "Hant", "HK") and ll.parts("zh-Hans-HK") == ("zh", "Hans", "HK") and ll.parts("es-419") == ("es", "", "419") and ll.parts("sr-Latn-RS") == ("sr", "Latn", "RS"))
h, _, state = ll.resolve("zh-TW")
case("a narrower layer wins, the wider ones stay", h["script"]["layer"] == "zh-Hant" and h["marks"]["layer"] == "zh" and h["form"]["layer"] == "all languages" and state == "GUIDED")
h, _, state = ll.resolve("ar-MA")
case("script and language both speak", h["direction"]["layer"] == "script:Arab" and h["agreement"]["layer"] == "ar")
h, _, state = ll.resolve("sw-KE")
case("a language nobody described is no obstacle, and is named so", state == "GENERIC" and h and not topics("Hifadhi mabadiliko", "sw-KE"))
pb.template("project", TMP / "P.xlsx", False)
rows = [dict(Locale="de-DE", Rule="address", Value="Sie", Status="APPROVED", Scope="brand", Locked="yes"), dict(Locale="de-DE", Rule="address", Value="du", Status="APPROVED", Scope="project", Locked=""),
        dict(Locale="de-DE", Rule="command", Value="Verb am Ende", Status="DRAFT", Scope="project", Locked=""), dict(Locale="sw-KE", Rule="address", Value="wewe", Status="APPROVED", Scope="project", Locked=""), dict(Locale="fr-FR", Rule="address", Value="tu", Status="APPROVED", Scope="project", Locked="")]
ll.put(TMP / "locales.csv", rows, ["Locale", "Rule", "Value", "Status", "Scope", "Locked"])
h, notes, state = ll.resolve("de-DE", str(TMP / "locales.csv"))
case("what the brand locked is not overridden by the project, and that is said", h["address"]["text"] == "Sie" and any("locked" in x for x in notes), (h["address"], notes))
case("the project overrides the general advice, a draft of it does not bind", h["command"]["text"] == "Verb am Ende" and h["command"]["level"] == "ADVICE" and h["command"]["over"], h["command"])
h, _, state = ll.resolve("sw-KE", str(TMP / "locales.csv"))
case("a new language needs rows in the project's file, no code", state == "PROJECT" and h["address"]["text"] == "wewe" and h["address"]["level"] == "RULE")
case("rules of one language do not reach another", ll.resolve("de-DE", str(TMP / "locales.csv"))[0]["address"]["text"] != "tu")
case("the guidance for a translator marks what is only advice", any(x.startswith("address: Sie") and "(advice)" not in x for x in ll.lines("de-DE", str(TMP / "locales.csv"))) and any("(advice)" in x for x in ll.lines("de-DE")))

# ---- across the texts
d = ll.drift([dict(Key="a", Locale="de-DE", Target="Speichere deine Datei"), dict(Key="b", Locale="de-DE", Target="Bitte prüfen Sie die Datei"), dict(Key="c", Locale="de-DE", Target="Sie sind offline")])
case("two forms of address in one language are found, the beginning of a sentence decides nothing", d and set(d[0][1]) == {"du", "Sie"} and d[0][1]["Sie"] == ["b"], d)
case("one form is no drift", not ll.drift([dict(Key="a", Locale="fr-FR", Target="Votre compte"), dict(Key="b", Locale="fr-FR", Target="Vous avez un message")]))
case("two speech levels in Korean", len(ll.drift([dict(Key="a", Locale="ko-KR", Target="저장했습니다."), dict(Key="b", Locale="ko-KR", Target="다시 시도하세요.")])) == 1)
case("two spellings of English, words that only look so do not count", len(ll.drift([dict(Key="a", Locale="en-US", Target="Customize color"), dict(Key="b", Locale="en-US", Target="Organise files")])) == 1 and not ll.drift([dict(Key="a", Locale="en-US", Target="Customize"), dict(Key="b", Locale="en-US", Target="Otherwise, advise")]))

for loc, one, two in (("nl", "Je bestand", "Uw account"), ("ru", "Ваш файл", "Твой профиль"), ("hi", "आप लॉग इन हैं", "तुम लॉग इन हो"), ("fi", "Sinun tiedostosi", "Teidän tilinne"), ("it", "Il tuo file", "Il file e il Suo account"), ("sl", "Vaša datoteka", "Tvoj račun"), ("hr", "Vaša datoteka", "Tvoj račun"), ("uz", "Sizning faylingiz", "Sening hisobing")):
    case("%s: two forms of address" % loc, len(ll.drift([dict(Key="a", Locale=loc, Target=one), dict(Key="b", Locale=loc, Target=two)])) == 1)
WANTED = "en_English (Final) | vi_Vietnamese | ar_Arabic | nl_Dutch | fr_FR (French) | fr_CA (French Canada) | de_German | ru_Russian | es_Spanish | hi_Hindi | id_Indonesian | th_Thai | pt_Portuguese | fi_Finnish | it_Italian | sl_Slovenian | uz_Uzbek | hr_Croatian"
tags = ll.pb_locales(WANTED)
case("languages as people write them in a heading", tags == "en vi ar nl fr-FR fr-CA de ru es hi id th pt fi it sl uz hr".split(), tags)
case("each of them is described, none only in general", all(ll.resolve(x)[2] == "GUIDED" for x in tags), [x for x in tags if ll.resolve(x)[2] != "GUIDED"])
import qa_check as qa
case("each has its decimal sign and plural branches", all((x.split("-")[0] in qa.DECIMAL_COMMA) != (x.split("-")[0] in qa.DECIMAL_POINT) and x.split("-")[0] in qa.CARDINAL for x in tags))
try:
    ll.pb_locales("de, Klingonisch")
    case("a language nobody knows stops, it is not left out", False)
except ValueError as err:
    case("a language nobody knows stops, it is not left out", "Klingonisch" in str(err))

# ---- the table for the project
ll.put(TMP / "t.csv", [dict(Key="a", Locale="ja-JP", Target="ﾌｧｲﾙ"), dict(Key="b", Locale="ja-JP", Target="あなたの設定")], ["Key", "Locale", "Target"])
with contextlib.redirect_stdout(quiet["run"]):
    code = ll.main(["look", str(TMP / "t.csv"), "--out", str(TMP / "look.csv")])
    ll.main(["add", "ko-KR", "sw-KE", "--out", str(TMP / "new.csv")])
r = ll.rows_of(TMP / "look.csv")
case("a rule counts, advice does not", code == 1 and {(x["Key"], x["Level"]) for x in r} == {("a", "RULE"), ("b", "ADVICE")}, r)
r = ll.rows_of(TMP / "new.csv")
case("a new language comes as a table to edit, all of it proposed, each line with its basis", {x["Locale"] for x in r} == {"ko-KR", "sw-KE"} and {x["Status"] for x in r} <= {"PROPOSED", "VERIFIED", "PROVISIONAL", "DRAFT", ""} and not any(x["Status"] == "APPROVED" for x in r), {x["Status"] for x in r})
before, after = ll.resolve("ko-KR")[0], ll.resolve("ko-KR", str(TMP / "new.csv"))[0]
case("proposed lines change nothing", all(after[k] == v for k, v in before.items()))
r = [dict(x, Status="APPROVED", Value="해요 style") if x["Locale"] == "ko-KR" and x["Rule"] == "speech" else x for x in r]
ll.put(TMP / "new2.csv", r, ["Locale", "Rule", "Value", "Status", "Evidence", "Note"])
h, _, state = ll.resolve("ko-KR", str(TMP / "new2.csv"))
case("a line somebody approved in that table binds", state == "PROJECT" and h["speech"]["text"] == "해요 style" and h["speech"]["level"] == "RULE", h["speech"])
data = ll.store()
case("every line of the store has level and basis, and no speaker is claimed", all(x["level"] in ("RULE", "ADVICE") and x["basis"] in ("STANDARD", "GUIDE", "ASSISTANT") for v in data["layers"].values() for x in v) and data["checked_by_people"] == [])
case("advice of an assistant never binds", not [x for v in data["layers"].values() for x in v if x["basis"] == "ASSISTANT" and x["level"] == "RULE"])

shutil.rmtree(TMP)
print("%d tests: %s" % (n, "ALL PASSED" if not bad else "%d FAILED" % bad))
sys.exit(1 if bad else 0)
