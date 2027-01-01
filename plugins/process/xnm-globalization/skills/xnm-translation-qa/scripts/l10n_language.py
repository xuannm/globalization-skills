#!/usr/bin/env python3
"""Guidance for writing in a language, put together from layers, and what a script can look for in it. Standard library only.

  python l10n_language.py show vi-VN [--project Project-Config.xlsx] [--role button]       what holds, from which layer, and what the project overrides
  python l10n_language.py look translations.csv [--strings strings.csv] [--project P] [--out look.csv]     signs that a text breaks a rule or sounds translated
  python l10n_language.py add ko-KR th-TH --out Languages.csv                               rows for the sheet Languages of the project, to be corrected there

Layers, the later one wins: all languages, language, script, region, market, brand, product, project, context. A language, its script, its region and a
market are four things: zh-Hant-HK takes from zh, zh-Hant, the script and the project. A rule the project has locked is not overridden by a narrower
layer: that is reported. A language without a layer of its own still gets the general one and is marked GENERIC: no draft waits for a profile.
RULE: a breach is a fault. ADVICE: a reason to look, never a fault by itself. Basis: STANDARD, GUIDE, ASSISTANT (nobody has confirmed it), PROJECT.
"""
import collections, csv, json, pathlib, re, sys, unicodedata

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import qa_check as qa

SCRIPT = {"ar": "Arab", "fa": "Arab", "ur": "Arab", "he": "Hebr", "th": "Thai", "ja": "Jpan", "hi": "Deva", "mr": "Deva", "ne": "Deva", "ru": "Cyrl", "uk": "Cyrl", "bg": "Cyrl"}
HANT = {"TW", "HK", "MO"}
SCOPES = ("generic", "organization", "brand", "industry", "product", "project", "market", "locale", "context")


def store():
    for p in (HERE.parent / "references/languages.json", HERE.parent / "refs/languages.json", HERE / "languages.json"):
        if p.is_file():
            return json.loads(p.read_text(encoding="utf-8"))
    raise OSError("languages.json is not beside this script")


def parts(locale):
    p = locale.replace("_", "-").split("-")
    lang = p[0].lower()
    script = next((x.title() for x in p[1:] if len(x) == 4 and x.isalpha()), "")
    region = next((x.upper() for x in p[1:] if len(x) == 2 and x.isalpha() or len(x) == 3 and x.isdigit()), "")
    if lang == "zh" and not script:
        script = "Hant" if region in HANT else "Hans"
    return lang, script or SCRIPT.get(lang, ""), region


def chain(locale):
    """Names of the layers of a locale, widest first."""
    lang, script, region = parts(locale)
    out = ["*", lang] + ["script:" + script] * bool(script) + ["%s-%s" % (lang, script)] * bool(script) + ["%s-%s" % (lang, region)] * bool(region)
    return out


def resolve(locale, project="", market="", context=""):
    """({topic: entry}, notes, maturity). Each entry: topic, level, basis, text, layer."""
    layers, held, notes, own = store()["layers"], collections.OrderedDict(), [], False
    for name in chain(locale):
        for r in layers.get(name, []):
            held[r["topic"]] = dict(r, layer="all languages" if name == "*" else name)
        own = own or name != "*" and name in layers
    state = "GUIDED" if own else "GENERIC"
    if project:
        import project_book as pb
        rows = [r for r in pb.get(pb.Project(project), "locales", locale, market)[0] if pb.status(r) != "PROPOSED"]
        rows.sort(key=lambda r: SCOPES.index(r["_scope"]) if r["_scope"] in SCOPES else 5)
        locked = {}
        for r in rows:
            said = [(pb.plain(r["Rule"]), r.get("Value") or r.get("Note", ""))] if r.get("Rule") else []
            said += [("address", r["Formality"])] if r.get("Formality") else []
            for topic, value in said:
                if not value:
                    continue
                if topic in locked and locked[topic][0] != value:
                    notes.append("%s: %s is locked (%s); \"%s\" from a narrower place does not override it: ask" % (topic, locked[topic][0], locked[topic][1], value))
                    continue
                held[topic] = {"topic": topic, "level": "RULE" if pb.status(r) == "APPROVED" else "ADVICE", "basis": "PROJECT", "text": value, "layer": "%s (%s)" % (r["_scope"], pb.status(r) or "status not stated"), "over": held.get(topic, {}).get("text", "")}
                if pb.yes(r.get("Locked", "") or (r.get("_extra") or {}).get("Locked", "")):
                    locked[topic] = (value, r["_at"])
                state = "PROJECT"
    return held, notes, state


def lines(locale, project="", level=""):
    """The guidance as sentences for a translator or a reader of the target language."""
    held, notes, state = resolve(locale, project)
    return ["%s: %s%s" % (t, r["text"], "" if r["level"] == "RULE" else " (advice)") for t, r in held.items() if not level or r["level"] == level]


# ---- what a script can look for. Each gives (topic, words) for one text; nothing here is certain, except what is marked RULE in the layer.
HANS = "设软网络录视频认显关闭开错误请检查连断电动车门间处选择项删除确实现继续启动语简体单双书画图标准备统测试验证码账户号发送接听说读写进过还运达级别优质护钥锁输样条应该当无从来对话时见观"
HANT_ = "設軟網絡錄視頻認顯關閉開錯誤請檢查連斷電動車門間處選擇項刪除確實現繼續啟動語簡體單雙書畫圖標準備統測試驗證碼賬戶號發送接聽說讀寫進過還運達級別優質護鑰鎖輸樣條應該當無從來對話時見觀"
S_ONLY, T_ONLY = {a for a, b in zip(HANS, HANT_) if a != b}, {b for a, b in zip(HANS, HANT_) if a != b}
W = lambda pattern, flags=re.I: re.compile(pattern, flags)
LOOK = {
    "en": [("plural", W(r"(?<![\d.,:/-])(?<!version )(?<!step )(?<!level )(?<!day )1 (?:files|items|photos|messages|days|minutes|hours|devices|users|people|accounts|orders)\b|(?<![\d.,])(?:[2-9]|[1-9]\d+) (?:file|item|photo|message|minute|device|user|account)(?=$|[.!?]| (?:deleted|selected|left|remaining|added|saved|found|failed|copied|moved)\b)|\b[a-z]+\(s\)", re.I), "number and noun do not agree"), ("translationese", W(r"\bsuccessfully\b|\bkindly\b"), "\"successfully\" or \"kindly\"")],
    "vi": [("plural", W(r"(?<![\w.,])\d+ (?:các|những)\b(?! phút)|\w\(s\)", 0), "a plural mark after a number, or (s)"), ("passive", W(r"\bđược\b[^.!?]{1,40}\bbởi\b"), "\"được ... bởi\""), ("person", W(r"\b(?:của )?bạn\b[^.!?]*\bcủa bạn\b"), "\"bạn\" twice in one sentence"), ("translationese", W(r"\bmột cách\b"), "\"một cách\""), ("translationese", W(r"\bchắc chắn rằng bạn\b"), "\"chắc chắn rằng bạn\""), ("space", W(r" [?!:;](?=\s|$)"), "a space before the mark")],
    "de": [("compound", W(r"\b(?:Software|Benutzer|Konto|System|Passwort|Online|Daten|Service) (?:Update|Name|Einstellungen|Fehler|Center|Konto|Shop|Sicherung)\b", 0), "a compound in two words"), ("invitation", W(r"^(?:Finden|Starten|Machen|Beginnen|Schauen|Gehen) wir\b[^?]*[.!]?$"), "\"... wir\" as an invitation"), ("nouns", W(r"(?:\w+ung(?:en)?\b[^.!?]*){3}"), "three nouns with -ung"), ("quotes", W(r"[\"”][^\"”“„]+[\"”]"), "other quotation marks than „ “"),
           ("email", W(r"\b[Ee]mails?\b(?![@.])|\bEmail(?=-)", 0), "Email without its hyphen"), ("space", W(r"\d%(?!-|ig)"), "no space before %"), ("translationese", W(r"\berfolgreich (?:gespeichert|gelöscht|aktualisiert|geändert|hinzugefügt|gesendet|erstellt|entfernt|installiert)\b|\bmacht Sinn\b|\bWillkommen zu\b"), "\"erfolgreich\", \"macht Sinn\" or \"Willkommen zu\"")],
    "fr": [("translationese", W(r"\bavec succès\b"), "\"avec succès\""), ("anglicism", W(r"\bsauver (?:les|vos|le|la)\b|\bdigital(?:e|es|aux)?\b|\bsupporter (?:le|la|les) (?:format|fichier|langue)"), "a word taken from English"), ("space", W(r"[^\s\u00a0\u202f?!][;!?]"), "no space before the mark")],
    "fr-CA": [("space", W(r"[\s\u00a0\u202f][;!?](?=\s|$)"), "a space before ; ! or ?, which Canada does not use")],
    "ja": [("person", W("あなた"), "あなた"), ("width", W("[\uff61-\uff9f]"), "half-width katakana"), ("width", W("[０-９Ａ-Ｚａ-ｚ]", 0), "full-width letters or digits"), ("marks", W("[ぁ-んァ-ヶ一-龠][,.!?](?:\\s|$)"), "a Western mark after Japanese"), ("translationese", W("することができます"), "することができます: できます is often enough"), ("kana", W("出来(?:る|ます|ません|ない|た)|下さい|(?:する|した|の)(?:時は|事が|為に)"), "a helping word in kanji")],
    "ko": [("person", W("당신"), "당신"), ("particle", W(r"\}(?:은|는|이|가|을|를|과|와|로|으로)(?=\s|$)"), "a particle that depends on the variable before it"), ("translationese", W("에 의해"), "에 의해"), ("translationese", W("성공적으로"), "성공적으로"), ("translationese", W("되어(?:지|진|집|졌)"), "되어지다, a passive made twice"), ("dependent", W("[할될볼갈올쓸열알킬낼줄을]수 ?(?:있|없)"), "수 without the space before it")],
    "zh": [("marks", W("[一-龠][,!?;:](?:\\s|$|[一-龠])"), "a Western mark after Chinese"), ("marks", W("[一-龠] +[一-龠]"), "a space between characters"), ("translationese", W("进行(?:了)?[一-龠]{2}|進行(?:了)?[一-龠]{2}"), "进行 before a verb"), ("translationese", W("[当當][^，。]{1,20}的[时時]候"), "当……的时候 for \"when\""), ("ellipsis", W(r"[一-龠](?:\.{3}|。{2,})"), "three full stops as an ellipsis"), ("quotes", W("[一-龠]\"|\"[一-龠]"), "straight quotation marks")],
    "th": [("clusters", W("(?:^|\\s)[\u0e31\u0e34-\u0e3a\u0e47-\u0e4e]|[\u0e48-\u0e4b]{2}"), "a mark without its consonant, or twice"), ("space", W("[\u0e00-\u0e7f]{2}\\.$"), "a full stop at the end"), ("translationese", W("ทำการ"), "ทำการ before a verb"), ("person", W("มัน"), "มัน for a thing")],
    "id": [("person", W(r"\banda\b", 0), "anda without a capital"), ("plural", W(r"\b\d+ (\w+)-\1\b"), "a doubled noun after a number"), ("di", W(r"\bdi (?:hapus|simpan|unduh|unggah|kirim|batalkan|perbarui|tambahkan|pasang|aktifkan|nonaktifkan|ubah|pilih|buat)\b|\bdi(?:sini|sana|situ|mana)\b"), "di split from its verb, or joined to a place"), ("translationese", W(r"\bberhasil di\w+"), "\"berhasil\" before the verb")],
    "es": [("marks", W(r"^[^¿]*\?"), "no ¿ before the question"), ("marks", W(r"^[^¡]*!"), "no ¡ before the exclamation"), ("capitals", W(r"(?<=\w )(?:Lunes|Martes|Miércoles|Jueves|Viernes|Sábado|Domingo|Enero|Febrero|Marzo|Abril|Mayo|Junio|Julio|Agosto|Septiembre|Octubre|Noviembre|Diciembre)\b", 0), "a weekday or month with a capital"), ("translationese", W(r"\bcon éxito\b|\bexitosamente\b"), "\"con éxito\" or \"exitosamente\"")],
    "es-ES": [("space", W(r"\d%"), "no space before %")],
    "nl": [("compound", W("\\b(?:e-?mail (?:adres|adressen|bericht|berichten)|(?:software|systeem|beveiligings) updates?|(?:account|privacy|systeem|cookie|meldings|netwerk|taal) instellingen|gebruikers (?:naam|namen|account|accounts)|internet verbinding(?:en)?|wi-?fi (?:netwerk|netwerken|wachtwoord)|privacy (?:verklaring|beleid)|profiel foto(?:['’]s)?|batterij niveau|telefoon nummers?|bestands (?:naam|namen|grootte)|(?:systeem|netwerk|server) fout(?:en)?)\\b"), "a compound in two words"), ("email", W('(?<![@./\\w-])email(?:s|adres|adressen|bericht|berichten)?(?![\\w@./-])'), "email without its hyphen"), ("apostrophe", W('\\b(?:foto|video|auto|pagina|agenda|menu|camera|thema|taxi|radio|studio|demo|memo|firma|risico|kilo|programma)s\\b'), "a plural that needs 's"), ("apostrophe", W("\\b(?:app|account|update|download|link|file|cookie|browser|film|game|tablet|server|website|widget|computer|e-mail|sticker)['’]s\\b"), "a plural with an apostrophe it does not take"), ("capitals", W('\\bIj(?=[a-z])', 0), "IJ is one letter at the start"), ("capitals", W('\\b\\d{1,2} (?:Januari|Februari|Maart|April|Mei|Juni|Juli|Augustus|September|Oktober|November|December) \\d{4}\\b', 0), "a month with a capital"), ("capitals", W('\\bin het (?:nederlands|engels|duits|frans|spaans|italiaans|turks|arabisch|chinees)\\b', 0), "a language without its capital"), ("verbs", W('\\bge-?[uü]pdate\\b|\\bge-?[uü]pdated\\b|\\bgeupdatete?\\b|\\bge-?[uü]pgradet\\b|\\bgeupgraded\\b|\\bgedownloaded\\b'), "the participle of an English verb"), ("dt", W('\\b(?:wordt|vindt|houdt|hebt|krijgt|wilt|kunt|zult) jij\\b'), "-t before jij"), ("falsefriends", W('\\b(?:minimaal|maximaal|minstens|hoogstens|ten ?minste|nog) \\d+ karakters\\b'), "karakters for tekens"), ("falsefriends", W('\\bmaakt geen zin\\b'), "\"maakt geen zin\""), ("translationese", W('\\bsuccesvol (?:opgeslagen|verwijderd|bijgewerkt|gewijzigd|toegevoegd|verzonden|verstuurd|aangemaakt|geïnstalleerd|ingelogd|aangemeld|gekoppeld|gedownload|geüpload|geüpdatet)\\b'), "\"succesvol\" before the participle")],
    "ru": [("quotes", W(r"(?<!\d)[\"\u201c\u201d][^\"\u201c\u201d\u201e]+[\"\u201c\u201d]"), "other quotation marks than \u00ab \u00bb"), ("script", W(r"(?<!\w)(?=\w*[а-яё])(?=\w*[a-z])\w+(?!\w)"), "Latin and Russian letters in one word"), ("address", W(r"(?<=[а-яё,] )(?:Вы|Вас|Вам|Ваш\w*)(?!\w)", 0), "\u0412\u044b with a capital inside of a sentence"), ("translationese", W(r"(?<!\w)явля[ею]тся(?!\w)"), "\u044f\u0432\u043b\u044f\u0435\u0442\u0441\u044f"), ("dash", W('[а-яё»)] - (?=[а-яё«])'), "a hyphen used as a dash"), ("comma", W('(?<!\\w)(?:убедитесь|проверьте|помните|уверены|означает|учтите) что(?!\\w)|^пожалуйста [а-яё]+(?:те|тесь)(?!\\w)'), "a comma is missing"), ("agreement", W('(?<![\\d.,:/-])(?:\\d*[02-9])?1[ \\u00a0](?:файлов|сообщений|элементов|минут|дней|часов|устройств|писем|пользователей|заказов|фотографий)(?=$|[.,!?)])|[а-яё]\\((?:ов|ев|ей|ы|и)\\)'), "number and noun do not agree, or an ending in brackets"), ("gender", W('(?<!фай)(?:л|лся)\\((?:а|ла|ась)\\)|шёл\\(шла\\)'), "two genders with brackets"), ("capitals", W('\\d[ \\u00a0](?:Января|Февраля|Марта|Апреля|Мая|Июня|Июля|Августа|Сентября|Октября|Ноября|Декабря)[ \\u00a0]\\d{4}|(?<!\\w)(?:Настройки|Удалить|Сохранить|Изменить|Добавить|Отправить|Создать) (?:Аккаунта?|Изменения|Пароль|Файлы?|Сообщение|Папку|Фото|Профиля?)(?!\\w)', 0), "a capital in the middle"), ("translationese", W('(?<!\\w)успешно (?:(?:сохран|удал|обновл|добавл|отправл|загруж|установл|измен)(?:[её]н|ен[аоы])|создан[аоы]?)(?!\\w| \\d)'), "\"успешно\" before the participle"), ("translationese", W('(?<!\\w)данн(?:ый|ая|ое|ого|ой|ую|ому|ом|ым) (?:файл|приложени|функци|действи|устройств|страниц|раздел|настройк|сервис)\\w*'), "\"данный\" for \"этот\"")],
    "hi": [("clusters", W("(?:^|\\s)[\u093a-\u094f]"), "a mark without its consonant"), ("clusters", W("[a-z][\u0904-\u0939]|[\u0904-\u094f][a-z]"), "Latin letters inside of a Hindi word"), ("translationese", W("के द्वारा"), "\u0915\u0947 \u0926\u094d\u0935\u093e\u0930\u093e"), ("marks", W('[\\u0900-\\u097f]\\|(?=\\s|$)', 0), "| typed for ।"), ("formats", W('(?<![\\d,.])(?:\\d{1,3},\\d{3},\\d{3}|\\d{3},\\d{3})(?![\\d,])', 0), "groups of three digits instead of lakh"), ("digits", W('[0-9].*[\\u0966-\\u096f]|[\\u0966-\\u096f].*[0-9]', 0), "two sets of digits"), ("case", W('(?:^|\\s)(?:आप|उस|इस) (?:को|ने|का|के|की(?! ?बोर्ड))(?=$|[\\s।.,!?])', 0), "a pronoun split from its postposition"), ("nukta", W('(?:^|\\s)(?:फ़िर(?:(?=$|[\\s।.,!?])| )|फ़ल(?=$|[\\s।.,!?])|(?:अ)?सफ़ल)', 0), "a nukta where the word has none"), ("loan", W('(?:फ़ाइल्स|फाइल्स|फ़ोटोज|फोटोज|मैसेजेस|मैसेजेज|पासवर्ड्स|अकाउंट्स|ईमेल्स|डिवाइसेस|डिवाइसेज|नोटिफ़िकेशन्स|नोटिफिकेशन्स)', 0), "an English plural s on a loanword"), ("address", W('(?:^|\\s)(?:करो|चुनो|डालो|खोलो|दबाओ|भेजो|हटाओ|सहेजो|देखो|बदलो|लिखो)(?=$|[\\s।.,!?])', 0), "a familiar command"), ("slash", W('([\\u0900-\\u097f]+)(?:(?:ता|ते)/-?(?:\\1)?ती|(?:हा|हे)/-?(?:\\1)?ही|(?:गा|गे)/-?(?:\\1)?गी|(?:या|ए)/-?(?:\\1)?ई)(?=$|[\\s।.,!?])', 0), "two genders with a slash"), ("translationese", W('सफलतापूर्वक', 0), "सफलतापूर्वक")],
    "fi": [("case", W(r"(?:\}|%s|%\d\$s)(?::?(?:n|ssa|ssä|sta|stä|lla|llä|lle|lta|ltä|ksi))\b"), "an ending on a variable"), ("compound", W(r"\b(?:ohjelmisto|käyttäjä|järjestelmä|verkko) (?:päivitys|tunnus|virhe|kauppa|asetukset)\b"), "a compound in two words"), ("translationese", W(r"\btoimesta\b"), "\"toimesta\"")],
    "it": [("accents", W(r"\b(?:perche|piu|puo|cioe|gia|cosi|citta)(?:'|\u2019)?(?!\w)|(?<!\w)[Ee]['\u2019](?=\s)", 0), "an accent is missing"), ("translationese", W(r"\bcon successo\b"), "\"con successo\""), ("translationese", W(r"\bsi prega di\b"), "\"si prega di\""), ("translationese", W(r"\bsi è sicuri di\b"), "\"si è sicuri di\""), ("plural", W(r"\b(?:files|cookies|plugins|browsers|servers|passwords)\b"), "a loan word with a plural s")],
    "sl": [("space", W(r"\d%"), "no space before %"), ("translationese", W(r"\bs strani\b"), "\"s strani\"")],
    "hr": [("translationese", W(r"\bod strane\b"), "\"od strane\""), ("words", W(r"\b(?:hiljad\w*|opšt\w*|fajl\w*)\b"), "a word of a neighbouring language")],
    "uz": [("letters", W(r"[og]['`\u2018\u2019](?=\w|\b|\s|$)"), "o\u02bb or g\u02bb written with another sign"), ("number", W(r"\b\d+ (?:ta )?[^\W\d_]+lar(?!\w)"), "a plural after a number"), ("case", W(r"\}(?:ni|ga|da|dan|ning)(?!\w)"), "an ending on a variable"), ("translationese", W(r"\btomonidan\b"), "\"tomonidan\"")],
    "pt": [("translationese", W(r"\bcom sucesso\b"), "\"com sucesso\"")],
    "pt-BR": [("gerund", W('\\b(?:vou|vai|vamos|vão|irei|irá|iremos|irão) estar (?:enviando|entrando|ligando|verificando|encaminhando|retornando|confirmando|solicitando|cancelando|adicionando|removendo)\\b'), "\"vamos estar\" with a gerund for one act"), ("gerund", W('\\best(?:á|ão|ou|amos) a (?:carregar|transferir|baixar|guardar|salvar|enviar|processar|atualizar|instalar|sincronizar|verificar|descarregar)\\b'), "\"está a\" with an infinitive, as in Portugal"), ("crase", W('\\bà (?:partir|seguir|salvar|excluir|enviar|pagar|receber|fazer|baixar|editar)\\b'), "à before a verb"), ("spelling", W('\\b(?:idéias?|vôos?|enjôos?|assembléias?|platéias?|voçês?|carácteres|caractéres|(?:fre|se|conse)qü[eê]n\\w+|tranqüil\\w+|lingü[ií]\\w+)\\b'), "an old or wrong accent"), ("capitals", W('\\b\\d{1,2}º? de (?:Janeiro|Fevereiro|Março|Abril|Maio|Junho|Julho|Agosto|Setembro|Outubro|Novembro|Dezembro) de \\d{4}\\b', 0), "a month with a capital"), ("gender", W('^Bem-vind[oa]s?\\b(?! ?[(/])', 0), "\"Bem-vindo\" shows the gender of the reader"), ("falsefriends", W('\\b(?:aplicar|aplique|aplicou|aplicando)(?:-se)? para uma? (?:vaga|bolsa|emprego|empréstimo|cartão|visto)\\b'), "\"aplicar para\" for \"apply for\"")],
    "pl": [("quotes", W('(?<!\\d)[\\"\\u201c][^\\"\\u201c\\u201d\\u201e]+[\\"\\u201d]|\\u201e[^\\u201d\\u201c\\u201e]+[\\u201c\\"]'), "other quotation marks than „ ”"), ("number", W('(?<![\\d.,:/-])(?<!\\d[ \\u00a0])1[ \\u00a0](?:plików|elementów|minut|dni|godzin|użytkowników|zdjęć|urządzeń|folderów)(?=$|[.,!?)])|(?<![\\d.,:/-])(?:\\d*1[2-4]|\\d*[015-9])[ \\u00a0](?:pliki|elementy|foldery)(?=$|[.,!?)]| zostały(?!\\w))|(?<![\\d.,:/-])(?:\\d*1[2-4]|\\d*[05-9])[ \\u00a0](?:zdjęcia|urządzenia)(?=$|[.,!?)])|[a-ząćęłńóśźż]\\((?:i|y|ów|ami)\\)'), "number and noun do not agree, or an ending in brackets"), ("gender", W('(?<!\\w)jesteś (?:już |teraz )?(?:zalogowan[ya]|wylogowan[ya]|pewien|pewny|pewna|gotow[ya]|zapisan[ya]|połączon[ya])(?!\\w)|(?<!\\w)[a-ząćęłńóśźż]{2,}(?:łeś|łaś|łbyś|łabyś)(?!\\w)|(?:ł|[nt]y)\\(a\\)|(?:łeś|[nt]y)/-?a[śs]?(?!\\w)'), "the form shows the gender of the reader"), ("nie", W('(?<!\\w)nie (?:zapisan|przeczytan|odczytan|wysłan|używan|podpisan|zakończon|potwierdzon|obsługiwan|przypisan|opłacon)(?:y|a|e|ego|ej|ym|ych|ymi|ą)(?!\\w)'), "nie apart from a participle"), ("comma", W('(?<!\\w)(?:upewnij się|sprawdź|pamiętaj|oznacza|uważaj|wygląda na to) że(?!\\w)'), "no comma before że"), ("letters", W('(?<![\\w/@.-])(?:usun|zdjecie|zdjecia|haslo|hasla|sie|wiecej|blad|polaczenie|wyslij|zmien|jezyk|plikow|wiadomosc|uzytkownik\\w*)(?![\\w/@-]|\\.\\w)'), "Polish letters are missing"), ("capitals", W('\\d[ \\u00a0](?:Stycznia|Lutego|Marca|Kwietnia|Maja|Czerwca|Lipca|Sierpnia|Września|Października|Listopada|Grudnia)[ \\u00a0]\\d{4}|(?<!\\w)(?:Ustawienia|Zmień|Usuń|Zapisz|Dodaj|Wyślij) (?:Konta|Konto|Hasło|Zmiany|Plik|Wiadomość|Folder|Zdjęcie)(?!\\w)', 0), "a capital in the middle"), ("translationese", W('(?<!\\w)pomyślnie (?:zapisan|usunięt|zaktualizowan|dodan|wysłan|zmienion|utworzon|pobran|zainstalowan)[yaeo](?!\\w| \\d)|(?<!\\w)(?:zapisan|usunięt|zaktualizowan|dodan|wysłan|zmienion|utworzon|pobran|zainstalowan)[yaeo] pomyślnie(?!\\w)'), "\"pomyślnie\" in a message"), ("translationese", W('(?<!\\w)permanentnie (?:usu|zablok)\\w+'), "\"permanentnie\" for \"trwale\"")],
    "tr": [("letters", W('\\bI(?:ptal|ndir(?!ect)|leri|let|zin|sim|mza|çerik|stek|şlem|ncele)|\\b(?:IPTAL|INDIR|ILERI|IZIN|GIRIŞ|GIRIS|BITIR|SILINDI|DEĞIŞTIR|YENILE)\\b|i\\u0307', 0), "I for İ, or an i with a second dot"), ("case", W("(?:^\\s|\\s\\s)['’](?:[ny]?[ıiuüae]|[ıiuü]n|n[ıiuü]n|[dt][ae]n?|y?l[ae]|l[ae]r)(?=$|[\\s.,;:!?])"), "an ending on a variable"), ("number", W('(?:^|[.!?] |(?<!\\w)[a-zçğıöşü]+ |\\b(?:Bu|Son|Toplam|Seçili|Minimum|Maksimum) )(?!(?:19|20)\\d\\d )\\d+ (?:dosya|klasör|fotoğraf|resim|video|öge|öğe|mesaj|ileti|bildirim|gün|saat|dakika|saniye|kullanıcı|cihaz|kişi|hesap|sipariş|ürün|karakter|sayfa|uygulama)l[ae]r(?!\\w)', 0), "a plural after a number"), ("formats", W('\\d%(?!\\d)|\\d %(?=$|[.,;!?])', 0), "% behind the number"), ("formats", W('\\d₺(?!\\d)|\\d ₺(?=$|[.,;!?]| [a-zçğıöşü])', 0), "₺ behind the amount"), ("apostrophe", W("(?:Kurumu|Bakanlığı|Müdürlüğü|Başkanlığı|Üniversitesi|Belediyesi)['’](?=[a-zçğıöşü])", 0), "an apostrophe after an institution"), ("apart", W('(?:[aeıioöuü]r|[dt][ıiuü]|[ae]c[ae]k|\\bemin)m[ıiuü]s[ıiuü]n[ıiuü]z(?!\\w)|\\w{2}s[ıiuü]nm[ıiuü](?!\\w)|\\bherşey|\\bhoşgeldin'), "mi, her şey or hoş geldiniz in one word"), ("translationese", W('\\bbaşarıyla(?: \\w+){0,2} \\w*[ln](?:d[ıiuü]|m[ıiuü]şt[ıiuü]r)(?!\\w)'), "\"başarıyla\" in a message")],
    "ar": [("marks", W("[\u0621-\u064a]\\s?[,;?]"), ", ; or ? instead of ، ؛ ؟"), ("space", W("[\u0621-\u064a]\\s+[\u060c\u061b\u061f]"), "a space before the mark"), ("letters", W("[\u06cc\u06a9\u06c1\u06be]"), "a Persian or Urdu letter that looks like an Arabic one"),
           ("translationese", W("(?:^|\\s)(?:قم|قومي) ب"), "قم بـ before a verb"), ("translationese", W("(?:^|\\s)تمت? [^.\u060c\u061b\u061f]{1,40} من قبل(?=\\s)"), "تم ... من قبل"), ("translationese", W("[\u0621-\u0652] بنجاح(?=$|[\\s.!])"), "بنجاح"), ("translationese", W("الخاصة? ب(?:ك|كم)(?![\u0621-\u064a])"), "الخاص بك for a possessive"), ("shaping", W("\u0640{2}"), "stretched letters")],
    "fa": [("marks", W("[\u0621-\u064a\u0671-\u06d3]\\s?[,;?]"), ", ; or ? instead of ، ؛ ؟"), ("letters", W("[\u064a\u0649\u0643]"), "Arabic ي, ى or ك instead of ی or ک"), ("digits", W("[\u0660-\u0669]"), "Arabic digits instead of ۰ to ۹"),
           ("halfspace", W("(?:^|\\s)ن?می (?=[\u0621-\u064a\u0671-\u06d3])|[\u0621-\u064a\u0671-\u06d3] (?:ها|های|هایی|ترین)(?=$|[\\s.\u060c\u061b\u061f!])"), "a full space inside of a word: the half space (U+200C) is missing"), ("halfspace", W("(?:^|\\s)ن?می(?:خواه|شو|توان|کن|باش)"), "می joined to its verb: the half space (U+200C) is missing"),
           ("translationese", W("(?:^|\\s)توسط(?=\\s)"), "توسط"), ("translationese", W("می\u200c?باشد"), "می‌باشد"), ("translationese", W("با موفقیت"), "با موفقیت"), ("shaping", W("\u0640{2}"), "stretched letters")],
    "ur": [("marks", W("[\u0621-\u064a\u0671-\u06d3]\\s?[,;?]|[\u0621-\u064a\u0671-\u06d3]\\.(?=\\s|$)"), ". , ; or ? instead of ۔ ، ؛ ؟"), ("letters", W("[\u064a\u0649\u0643\u0647]"), "Arabic ي, ى, ك or ه instead of ی, ک or ہ"), ("digits", W("[\u0660-\u0669]"), "digits of the Arabic set"),
           ("address", W("(?:^|\\s)کرو(?=$|[\\s۔!])"), "کرو, the familiar command"), ("translationese", W("کامیابی سے"), "کامیابی سے"), ("shaping", W("\u0640{2}"), "stretched letters")],
    "he": [("gender", W("[א-ת]/(?:י|ת|ה|ים|ות|נה)(?![א-ת])"), "two genders with a slash"), ("gender", W("(?<![א-ת])ש?אתה(?![א-ת])"), "אתה: the reader is taken for a man"), ("niqqud", W("(?:[\u05b0-\u05bd\u05bf\u05c1\u05c2\u05c7][^\u05b0-\u05bd]{0,3}){4}"), "vowel signs in running text"),
           ("prefix", W("(?<![א-ת\"״׳'])[בלמהוכש](?=[a-z])"), "a prefix right before Latin letters"), ("agreement", W("(?<![\\d.,:/-])1 [א-ת]{2,}(?:ים|ות)(?![א-ת])"), "a plural after 1"), ("translationese", W("על[ \u05be-]ידי"), "על ידי"), ("translationese", W("[א-ת] בהצלחה"), "בהצלחה")],
}
WORDS = {"zh-Hans": "軟體|資訊|預設|登入|網路|登陆|缺省|信箱", "zh-Hant": "软件|信息|默认|视频|登陸", "zh-TW": "軟件|默認|視頻|屏幕|打印|網絡", "en-GB": r"\b(?:color|favorite|center|canceled|canceling|gray|zip code)s?\b", "en-US": r"\b(?:colour|favourite|centre|behaviour|catalogue|postcode)s?\b", "pt-BR": r"\b(?:ecrãs?|ficheiros?|utilizador(?:es|as?)?|telemóve(?:l|is)|palavras?-passe)\b", "pt-PT": r"\btela\b|\barquivos?\b|\busuári[oa]s?\b|\bcelular\b", "es-ES": r"\bcomputadora\b|\bcelular\b", "es-MX": r"\bordenador\b|\bmóvil\b|\bvosotros\b"}
# forms of address and speech levels: more than one of them across the texts is a drift
ADDRESS = {"de": {"du": r"\b(?:du|dich|dir|dein\w*)\b", "Sie": r"(?<!^)(?<![.!?] )\b(?:Sie|Ihnen|Ihr\w*)\b"}, "fr": {"tu": r"\b(?:tu|toi|ton|ta|tes)\b", "vous": r"\b(?:vous|votre|vos)\b"}, "es": {"tú": r"\b(?:tú|tu|tus|contigo)\b", "usted": r"\b(?:usted|ustedes|su cuenta)\b"}, "vi": {"bạn": r"\bbạn\b", "quý khách": r"\bquý khách\b"}, "id": {"Anda": r"\bAnda\b", "kamu": r"\bkamu\b"}, "zh": {"你": "你", "您": "您"},
           "ja": {"です/ます": "(?:です|ます|ません|ました)(?:。|$)", "だ/である": "(?:である|だ|だった)(?:。|$)"}, "ko": {"합니다": r"(?:니다|십시오)[.!?]?$", "해요": r"(?:해요|세요|어요|아요|예요|이에요)[.!?]?$"}, "nl": {"je": '\\b(?:je|jij|jou|jouw)\\b', "u": '\\b(?:u|uw|uzelf)\\b'}, "ru": {"вы": '(?<!\\w)(?:вы|вас|вам|вами|ваш\\w*|нажмите|введите|выберите|проверьте|попробуйте|подтвердите|убедитесь)(?!\\w)', "ты": '(?<!\\w)(?:ты|тебя|тебе|тобой|тво[йяёеи]\\w*|нажми|введи|выбери|проверь|попробуй|подтверди|убедись)(?!\\w)'}, "hi": {"आप": '(?:^|\\s)आप(?:क[ाेी]|को|से|ने|में|पर)?(?=$|[\\s।.,!?])', "तुम": '(?:^|\\s)(?:तुम(?:को|से|ने|में|पर)?|तुम्हें|तुम्हार[ाेी])(?=$|[\\s।.,!?])'}, "fi": {"sinä": r"\b(?:sinä|sinun|sinua|sinulle)\b", "te": r"\b(?:te|teidän|teitä|teille)\b"}, "it": {"tu": r"\b(?:tu|tuo|tua|tuoi|tue|ti)\b", "Lei": r"(?<!^)(?<![.!?] )\b(?:Lei|Suo|Sua|Suoi|Sue|Le)\b"}, "sl": {"vi": r"\b(?:vi|vas|vam|vaš\w*)\b", "ti": r"\b(?:tvoj\w*|tebi|tebe)\b"}, "hr": {"vi": r"\b(?:vi|vas|vam|vaš\w*)\b", "ti": r"\b(?:tvoj\w*|tebi|tebe)\b"}, "uz": {"siz": r"\b(?:siz|sizning|sizga)\b", "sen": r"\b(?:sen|sening|senga)\b"}, "pt": {"você": '\\b(?:você|vocês)\\b', "tu": '\\b(?:tu|ti|contigo|teus?|tuas?)\\b', "o senhor": '\\b(?:o senhor|a senhora|o\\(a\\) senhor\\(a\\))(?!\\w)'},
           "pl": {"ty": '(?<!\\w)(?:tw(?:ój|oj\\w*|ych|ym|ymi|ego|emu)|ciebie|tobie|tobą|masz|chcesz|możesz|jesteś)(?!\\w)', "Pan/Pani": '(?<!\\w)(?:Pan|Pana|Panu|Panem|Pani|Panią|Państwa (?:konto|dane|hasło|zamówienie|adres))(?!\\w)'},
           "tr": {"siz": '\\b(?:siz|sizi|size|sizin|sizde|sizden)\\b|\\w[ıiuü]n[ıiuü]z(?:[ıiuüae]|[ıiuü]n|[dt][ae]n?|l[ae])?\\b', "sen": '\\b(?:sen|seni|sana|senin|sende|senden)\\b|\\w[ıiuü]yorsun\\b|\\w[ae]bilirsin\\b|\\bm[ıiuü]s[ıiuü]n\\b'},
           "ar": {}, "fa": {"شما": "(?:^|\\s)شما(?=$|[\\s.،؟])", "تو": "(?:^|\\s)تو(?=$|[\\s.،؟])"}, "ur": {"آپ": "(?:^|\\s)آپ(?=$|[\\s۔،؟])", "تم": "(?:^|\\s)(?:تم|تمہیں|تمہار[اےی])(?=$|[\\s۔،؟])"}, "he": {"שלך": "(?<![א-ת])(?:שלך|לך)(?![א-ת])", "שלכם": "(?<![א-ת])(?:שלכם|לכם)(?![א-ת])"}, "th": {"โปรด": "โปรด", "กรุณา": "กรุณา"}, "en": {"-ise, -our": r"\b\w+(?:ise|ised|ising|isation)\b|\bcolour|\bcentre\b", "-ize, -or": r"\b\w+(?:ize|ized|izing|ization)\b|\bcolor\b|\bcenter\b"}}
SAME = r"\b(?:rise|wise|otherwise|exercise|advise|surprise|promise|size|prize|raise|noise|precise|advertise)\w*\b"


def look(text, locale, held=None):
    """[(level, topic, what)] for one text."""
    lang, script, region = parts(locale)
    held, out = held if held is not None else resolve(locale)[0], []
    level = lambda t: held.get(t, {}).get("level", "ADVICE")
    if not unicodedata.is_normalized("NFC", text):
        out.append(("RULE", "form", "letters are not in the usual form (NFC)"))
    clean = qa._strip_tokens(text) if lang not in ("ko", "fi", "uz") else text                  # an ending on a variable is looked for in these
    for topic, pattern, what in LOOK.get("%s-%s" % (lang, region), []) + [x for x in LOOK.get(lang, []) if x[0] not in {y[0] for y in LOOK.get("%s-%s" % (lang, region), [])}]:
        if pattern.search(clean):
            out.append((level(topic), topic, what))
    if lang == "zh":
        wrong = {c for c in clean if c in (T_ONLY if script == "Hans" else S_ONLY)}
        if wrong:
            out.append(("RULE", "script", "characters of the other script: " + " ".join(sorted(wrong))))
    for name in ("%s-%s" % (lang, script), "%s-%s" % (lang, region)):
        if name in WORDS and re.search(WORDS[name], clean, re.I):
            out.append(("ADVICE", "words", "a word of another region: " + re.search(WORDS[name], clean, re.I).group(0)))
    if script == "Hant" and re.search("[一-龠][“”]|[“”][一-龠]", clean):
        out.append((level("quotes"), "quotes", "“ ” instead of 「 」"))
    if lang == "uz" and script != "Cyrl" and re.search("[\u0400-\u04ff]", clean) or script == "Cyrl" and lang == "uz" and re.search("[a-z]{3}", clean):
        out.append(("RULE", "script", "letters of the other script"))
    if script == "Arab":
        own = re.sub(r"[A-Za-z][\w.+-]*(?: \d[\d.]*)?", " ", clean)                    # a name, with its version: Bluetooth 5, H2O
        if re.search("[\u0660-\u0669\u06f0-\u06f9]", own) and re.search("[0-9]", own):
            out.append((level("digits"), "digits", "two sets of digits"))
    return out


def drift(rows):
    """Forms of address, speech level or spelling that change within one language: [(locale, {form: [keys]})]. rows: Key, Locale, Target."""
    out, by = [], collections.defaultdict(lambda: collections.defaultdict(list))
    for r in rows:
        lang = parts(r["Locale"])[0]
        for name, pattern in ADDRESS.get(lang, {}).items():
            t = re.sub(SAME, "", r["Target"], flags=re.I) if lang == "en" else r["Target"]
            if re.search(pattern, t.strip(), re.I if lang not in ("de", "id", "it") else 0):
                by[r["Locale"]][name].append(r["Key"])
    return [(loc, dict(forms)) for loc, forms in by.items() if len(forms) > 1]


def pb_locales(text, project=""):
    import project_book as pb
    return pb.locales_of(text, project)


def rows_of(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return [{k: (v or "") for k, v in r.items() if k} for r in csv.DictReader(f)]


def put(path, rows, heads):
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=heads, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def option(argv, name, default=""):
    return argv[argv.index(name) + 1] if name in argv and argv.index(name) + 1 < len(argv) else default


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    try:
        if argv[:1] == ["show"] and len(argv) > 1:
            held, notes, state = resolve(pb_locales(argv[1])[0], option(argv, "--project"))
            for t, r in held.items():
                print("%-14s %-6s %-9s %-16s %s%s" % (t, r["level"], r["basis"], r["layer"], r["text"], " (instead of: %s)" % r["over"] if r.get("over") else ""))
            print("\n".join("LOCKED " + n for n in notes))
            print("%s: %s" % (state, {"GENERIC": "there is no layer for this language here, only what holds for all. Drafts are possible; say that nobody has described the language", "GUIDED": "general guidance, confirmed by no speaker of the language here", "PROJECT": "the project has said something of its own"}[state]))
            return 0
        if argv[:1] == ["look"] and len(argv) > 1:
            rows, held, out = rows_of(argv[1]), {}, []
            full = [r for r in rows if r.get("Target", "").strip()]
            if not full:
                raise ValueError("%s has no translations (column Target), so nothing was looked at" % argv[1])
            for r in full:
                loc = r["Locale"] = pb_locales(r["Locale"])[0]
                held.setdefault(loc, resolve(loc, option(argv, "--project"))[0])
                out += [{"Key": r["Key"], "Locale": loc, "Level": l, "Topic": t, "What": w, "Target": r["Target"]} for l, t, w in look(r["Target"], loc, held[loc])]
            for loc, forms in drift(full):
                few = min(forms, key=lambda f: len(forms[f]))
                out += [{"Key": k, "Locale": loc, "Level": "ADVICE", "Topic": "drift", "What": "%s here, %s in %d other texts" % (few, " and ".join(f for f in forms if f != few), sum(len(v) for f, v in forms.items() if f != few)), "Target": next(r["Target"] for r in rows if r["Key"] == k and r["Locale"] == loc)} for k in forms[few]]
            if option(argv, "--out"):
                put(option(argv, "--out"), out, ["Key", "Locale", "Level", "Topic", "What", "Target"])
            for x in out[:40]:
                print("%s %s %s %s: %s" % (x["Level"], x["Locale"], x["Key"], x["Topic"], x["What"]))
            print("%d texts%s, %d breaches of a rule, %d to look at. A script sees patterns, it does not read" % (len(full), ", %d more are empty and were not looked at" % (len(rows) - len(full)) if len(rows) > len(full) else "", sum(x["Level"] == "RULE" for x in out), sum(x["Level"] != "RULE" for x in out)))
            return 1 if any(x["Level"] == "RULE" for x in out) else 0
        if argv[:1] == ["add"] and option(argv, "--out"):
            out = []
            for loc in pb_locales(",".join(a for i, a in enumerate(argv[1:], 1) if not a.startswith("--") and argv[i - 1] != "--out")):
                held, _, state = resolve(loc)
                try:
                    import l10n_locale as ll
                    out += [dict(Locale=loc, Rule=r.get("Rule", ""), Value=r.get("Value", ""), Status=r.get("Status", ""), Evidence=r.get("Evidence", ""), Note=r.get("Note", "")) for r in ll.profile(loc)]
                except (ImportError, ValueError, KeyError, TypeError):
                    pass
                out += [{"Locale": loc, "Rule": t, "Value": r["text"], "Status": "PROPOSED", "Evidence": r["basis"], "Note": "general guidance, %s" % r["layer"]} for t, r in held.items()]
                print("%s: %s, %d lines" % (loc, state, len(held)))
            put(option(argv, "--out"), out, ["Locale", "Rule", "Value", "Status", "Evidence", "Note"])
            print("written: %s. Everything in it is PROPOSED until somebody who speaks the language has read it" % option(argv, "--out"))
            return 0
        print(__doc__)
        return 2
    except (OSError, ValueError, KeyError) as err:
        print("stopped: %s" % err)
        return 2


if __name__ == "__main__":
    sys.exit(main())
