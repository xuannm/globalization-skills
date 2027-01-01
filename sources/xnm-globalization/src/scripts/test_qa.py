#!/usr/bin/env python3
"""Test the QA script with planted errors.  Run: python test_qa.py  -> must print ALL PASSED."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import qa_check as qa  # noqa: E402

N = "\u202f"
GLOSS = [{"Term_EN": "active filter", "Term_FR": "filtre actif|filtre en service",
          "Forbidden_FR": "filtre activateur"}]

# (description, EN, FR, Max_Chars, expected FAIL code or None)
CASES = [
    ("correct", "Turn off", "Désactiver", "", None),
    ("correct with variable", "Wind speed: {speed} km/h", "Vitesse du vent" + N + ": {speed}" + N + "km/h", "", None),
    ("correct decimal", "Pressure 2.5 bar", "Pression 2,5" + N + "bar", "", None),
    ("correct thousands", "Distance 1,000 km", "Distance 1 000" + N + "km", "", None),
    ("correct time", "Backup ends at 14:30", "Fin de la sauvegarde à 14:30", "", None),
    ("correct term", "Active filter is off", "Filtre actif désactivé", "", None),
    ("variable lost", "Battery at {level}%", "Batterie à 80" + N + "%", "", "placeholder"),
    ("wrong number", "Turn after 50 km", "Tournez dans 500" + N + "km", "", "number"),
    ("wrong unit", "Speed 50 km/h", "Vitesse 50" + N + "km", "", "unit"),
    ("too long", "Settings", "Paramètres du véhicule", "10", "length"),
    ("wrong term", "Active filter", "Filtre d'activité", "", "glossary"),
    ("forbidden term", "Active filter", "Filtre actif (filtre activateur)", "", "forbidden"),
    ("missing nbsp", "Warning: file open", "Attention: fichier ouvert", "", "typo"),
    ("missing nbsp ?", "Delete profile?", "Supprimer le profil?", "", "typo"),
    ("unit glued to number", "Limit 80 km/h", "Limite 80km/h", "", "typo"),
    ("line break lost", "Line 1\nLine 2", "Ligne 1 Ligne 2", "", "linebreak"),
    ("tag lost", "<b>Stop</b> now", "Arrêtez maintenant", "", "tag"),
    ("empty", "OK", "", "", "empty"),
    ("printf long lost", "%ld files", "fichiers", "", "placeholder"),
    ("printf unsigned lost", "%u items", "éléments", "", "placeholder"),
    ("printf padded kept", "Code %05d", "Code %05d", "", None),
    ("printf width kept", "%5.1f km", "%5.1f" + N + "km", "", None),
    ("percentage is not a variable", "20% discount", "20" + N + "% de réduction", "", None),
]


def main():
    bad = 0
    for name, en, fr, mx, expect in CASES:
        issues = qa.check_row({"EN": en, "Max_Chars": mx}, fr, GLOSS, "fr-FR")
        codes = {c for s, c, _ in issues if s == "FAIL"}
        ok = (not codes) if expect is None else (expect in codes)
        bad += not ok
        print("%-4s %-24s expected=%-12s got=%s" % ("OK" if ok else "FAIL", name, expect, sorted(codes)))
    # after the automatic fix, a re-check must show no typo error
    for raw in ["Attention: fichier ouvert!", "Vitesse 80km/h ?", "Mode «Eco» actif; 20 %", "Voir https://example.fr/aide"]:
        fixed = qa.fix_typo(raw, locale="fr-FR")
        codes = {c for s, c, _ in qa.check_row({"EN": raw}, fixed, (), "fr-FR") if s == "FAIL" and c == "typo"}
        ok = not codes
        bad += not ok
        print("%-4s fix_typo %r -> %r" % ("OK" if ok else "FAIL", raw, fixed))
    icu_en = "{count, plural, one {# file open} other {# files open}}"
    extra = [
        ("ICU correct", icu_en, "{count, plural, one {# porte ouverte} other {# portes ouvertes}}", "fr-FR", None),
        ("ICU missing other", icu_en, "{count, plural, one {# porte ouverte}}", "fr-FR", "icu"),
        ("ICU variable changed", icu_en, "{n, plural, one {# porte} other {# portes}}", "fr-FR", "icu"),
        ("ICU names of branches translated", "{g, select, male {He left} other {They left}}", "{g, select, m\u00e4nnlich {Er ging} other {Sie gingen}}", "de-DE", "icu"),
        ("ICU choice not needed", "{g, select, male {He left} other {They left}}", "{g, select, other {\u0110\u00e3 r\u1eddi \u0111i}}", "vi-VN", None),
        ("ICU variable lost in one branch", "{n, plural, one {{who} has # file} other {{who} has # files}}", "{n, plural, one {{who} hat # Datei} other {# Dateien}}", "de-DE", "icu"),
        ("ICU number lost in many", "{n, plural, one {# file} other {# files}}", "{n, plural, one {# plik} few {# pliki} many {plik\u00f3w} other {# pliku}}", "pl-PL", "icu"),
        ("ICU one file without number", "{n, plural, one {# file} other {# files}}", "{n, plural, one {Eine Datei} other {# Dateien}}", "de-DE", None),
        ("ICU plural the source forgot", "{count} files by {who}", "{count, plural, one {# plik} few {# pliki} many {# plik\u00f3w} other {# pliku}} od {who}", "pl-PL", None),
        ("ICU no plural where there is one form", "{count, plural, one {# file} other {# files}}", "{count} t\u1ec7p", "vi-VN", None),
        ("ICU no plural where there are four", "{count, plural, one {# file} other {# files}}", "{count} plik\u00f3w", "pl-PL", "icu"),
        ("ICU a variable nobody fills", "{n, plural, one {# file} other {# files}}", "{n, plural, one {# Datei} other {# Dateien von {who}}}", "de-DE", "icu"),
        ("ICU offset gone", "{n, plural, offset:1 one {{a} and # other} other {{a} and # others}}", "{n, plural, one {{a} und # anderer} other {{a} und # andere}}", "de-DE", "icu"),
        ("ICU nesting turned round", "{n, plural, one {{g, select, male {his # file} other {their # file}}} other {{g, select, male {his # files} other {their # files}}}}",
         "{g, select, male {{n, plural, one {seine # Datei} other {seine # Dateien}}} other {{n, plural, one {ihre # Datei} other {ihre # Dateien}}}}", "de-DE", None),
        ("ICU tag not closed in one branch", "{n, plural, one {<b>#</b> file} other {<b>#</b> files}}", "{n, plural, one {<b># Datei} other {<b>#</b> Dateien}}", "de-DE", "icu"),
        ("ICU sentence moved round the number", "You have {n, plural, one {# file} other {# files}} in {p}", "Trong {p} c\u00f3 {n, plural, other {# t\u1ec7p}}", "vi-VN", None),
        ("fr-CA correct", "Delete profile?", "Supprimer le profil?", "fr-CA", None),
        ("fr-CA extra nbsp", "Delete profile?", "Supprimer le profil" + N + "?", "fr-CA", "typo"),
        ("de-DE no French rules", "Warning: file open", "Warnung: Datei offen", "de-DE", None),
    ]
    for name, en, tgt, loc, words in [
            ("one stands for 21 too", "{n, plural, one {One file} other {# files}}", "{n, plural, one {\u041e\u0434\u0438\u043d \u0444\u0430\u0439\u043b} few {# \u0444\u0430\u0439\u043b\u0430} many {# \u0444\u0430\u0439\u043b\u043e\u0432} other {# \u0444\u0430\u0439\u043b\u0430}}", "ru-RU", "more than one number"),
            ("a branch of a choice is gone", "{g, select, male {He} female {She} other {They}}", "{g, select, male {Er} other {Sie}}", "de-DE", "lacks female"),
            ("own text for 0 is gone", "{n, plural, =0 {Empty} one {# item} other {# items}}", "{n, plural, one {# Ding} other {# Dinge}}", "de-DE", "for 0"),
            ("a shown number written out", "{count, plural, one {{counter} reader} other {{counter} readers}}", "{count, plural, one {Ein Leser} other {{counter} Leser}}", "de-DE", "only if it is the number"),
            ("apostrophe before a variable", "Delete {name}", "Suppression d'{name}", "fr-FR", "swallows"),
            ("typographic apostrophe", "Delete {name}", "Suppression d\u2019{name}", "fr-FR", None),
            ("apostrophe before a variable that is not ICU", "Delete {{name}}", "Suppression d'{{name}}", "fr-FR", None)]:
        got = [(s_, m) for s_, c, m in qa.check_row({"EN": en}, tgt, (), loc) if c == "icu"]
        ok = not got if words is None else len(got) == 1 and got[0][0] == "WARN" and words in got[0][1]
        bad += not ok
        print("%-4s warning: %s %s" % ("OK" if ok else "FAIL", name, "" if ok else got))
    for name, en, tgt, loc, expect in extra:
        codes = {c for s_, c, _ in qa.check_row({"EN": en}, tgt, (), loc) if s_ == "FAIL"}
        ok = (not codes) if expect is None else (expect in codes)
        bad += not ok
        print("%-4s %-24s expected=%-8s got=%s" % ("OK" if ok else "FAIL", name, expect, sorted(codes)))
    # number formats, units, width and ICU outside French: (name, EN, target, locale, Max_Chars, expected FAIL, expected WARN)
    world = [
        ("de thousands dot", "Distance 1,000 km", "Entfernung 1.000 km", "de-DE", "", None, None),
        ("de decimal comma", "Pressure 2.5 bar", "Druck 2,5 bar", "de-DE", "", None, None),
        ("de wrong number", "Distance 1,000 km", "Entfernung 100 km", "de-DE", "", "number", None),
        ("es-ES thousands dot", "1,500 items", "1.500 artículos", "es-ES", "", None, None),
        ("es-MX thousands comma", "1,500 items", "1,500 artículos", "es-MX", "", None, None),
        ("de-CH apostrophe", "5,000 km", "5'000 km", "de-CH", "", None, None),
        ("en-IN lakh", "100,000 users", "1,00,000 users", "en-IN", "", None, None),
        ("millions", "1,250,000 rows", "1.250.000 Zeilen", "de-DE", "", None, None),
        ("big decimal", "1,234.5 km", "1.234,5 km", "de-DE", "", None, None),
        ("ja full-width digits", "Distance 1,000 km", "距離 １,０００ km", "ja-JP", "", None, None),
        ("ar arabic digits", "1,000 items", "١٬٠٠٠ عنصر", "ar-SA", "", None, None),
        ("unknown locale warns", "Distance 1,000 km", "Distance 1.000 km", "xx-XX", "", None, "number"),
        ("unknown locale wrong", "Distance 1,000 km", "Distance 200 km", "xx-XX", "", "number", None),
        ("ru unit localised", "Speed 50 km/h", "Скорость 50 км/ч", "ru-RU", "", None, "unit"),
        ("de unit dropped", "Speed 50 km/h", "Tempo 50 km", "de-DE", "", "unit", None),
        ("cjk width warns", "Settings", "設定を変更する", "ja-JP", "10", None, "width"),
        ("cjk too long", "Settings", "設定を変更してください", "ja-JP", "10", "length", None),
        ("ICU other in text only", icu_en, "{count, plural, one {# other file}}", "en-GB", "", "icu", None),
        ("ICU with Max_Chars", icu_en, "{count, plural, one {# Tür offen} other {# Türen offen}}", "de-DE", "20", None, "length"),
    ]
    for name, en, tgt, loc, mx, fail, warn in world:
        iss = qa.check_row({"EN": en, "Max_Chars": mx}, tgt, (), loc)
        fails = {c for s_, c, _ in iss if s_ == "FAIL"}
        warns = {c for s_, c, _ in iss if s_ == "WARN"}
        ok = ((not fails) if fail is None else (fail in fails)) and (warn is None or warn in warns)
        bad += not ok
        print("%-4s %-24s expected fail=%-7s warn=%-7s got=%s / %s" % ("OK" if ok else "FAIL", name, fail, warn, sorted(fails), sorted(warns)))
    import context_check as cc  # noqa: E402
    base = {"Key": "K1", "Role": "message", "Risk": "3", "Context_Status": "READY"}
    hits = lambda en, extra=(): [f["Code"] for f in cc.check([dict(base, EN=en)], extra)]
    ok = ("risk" in hits("This cannot be undone") and "risk" not in hits("Reboot now")
          and "risk" in hits("Reboot now", ["reboot\\w*"]) and "risk" not in hits("Sort by name"))
    bad += not ok
    print("%-4s context_check risk terms, general and from a pack" % ("OK" if ok else "FAIL"))
    # signs, units after a variable, glossary by role, and the command line on both file layouts
    extra = [
        ("minus lost", "Store at -10 °C", "Conserver à 10" + N + "°C", "fr-FR", {}, [], "number"),
        ("minus kept", "Store at -10 °C", "Conserver à -10" + N + "°C", "fr-FR", {}, [], None),
        ("true minus kept", "Store at -10 °C", "Conserver à \u221210" + N + "°C", "fr-FR", {}, [], None),
        ("range is not a sign", "Pages 5-10", "Pages 5-10", "fr-FR", {}, [], None),
        ("date is not a sign", "Due 2026-05-11", "Échéance" + N + ": 2026-05-11", "fr-FR", {}, [], None),
        ("unit after variable lost", "Wind speed: {speed} km/h", "Vitesse du vent" + N + ": {speed} km", "fr-FR", {}, [], "unit"),
        ("unit after variable kept", "Wind speed: {speed} km/h", "Vitesse du vent" + N + ": {speed} km/h", "fr-FR", {}, [], None),
        ("unit after printf lost", "%1$d kg left", "%1$d restants", "de-DE", {}, [], "unit"),
        ("open as button", "Open", "Ouvrir", "fr-FR", {"Role": "button"}, "OPEN", None),
        ("open as state", "Open", "Ouvert", "fr-FR", {"Role": "state"}, "OPEN", None),
        ("open button given state form", "Open", "Ouvert", "fr-FR", {"Role": "button"}, "OPEN", "glossary"),
        ("open with no role", "Open", "Ouvert", "fr-FR", {}, "OPEN", None),
        ("other locale entry ignored", "Open", "Öffnen", "de-DE", {"Role": "button"}, "OPEN", None),
    ]
    OPEN = [{"Term_EN": "Open", "Role": "button", "Locale": "fr", "Term_Target": "Ouvrir", "Forbidden_Target": "Ouvert"},
            {"Term_EN": "Open", "Role": "state", "Locale": "fr", "Term_Target": "Ouvert", "Forbidden_Target": "Ouvrir"}]
    for name, en, tgt, locale, rowx, gl, expect in extra:
        codes = {c for s_, c, _ in qa.check_row(dict({"EN": en}, **rowx), tgt, OPEN if gl == "OPEN" else gl, locale) if s_ == "FAIL"}
        ok = (expect in codes) if expect else not codes
        bad += not ok
        print("%-4s %-24s expected=%-11s got=%s" % ("OK" if ok else "FAIL", name, expect, sorted(codes)))
    import csv as _csv, os as _os, tempfile as _tmp
    with _tmp.TemporaryDirectory() as d:
        def w(name, header, rows):
            with open(_os.path.join(d, name), "w", encoding="utf-8-sig", newline="") as fh:
                _csv.writer(fh).writerows([header] + rows)
        w("context.csv", ["Key", "EN", "Role", "Max_Chars"], [["K1", "Open", "button", ""], ["K2", "Store at -10 °C", "message", ""]])
        w("candidates.csv", ["Cand_ID", "Source_Key", "Locale", "Origin", "Role", "Risk", "EN", "Variables", "Max_Chars",
                             "Condition", "Consequence", "Target", "QA_Issues", "Notes"],
          [["C100001", "K1", "fr-FR", "A", "button", "2", "Open", "", "", "", "", "Ouvrir", "", ""],
           ["C100002", "K2", "fr-FR", "A", "message", "1", "Store at -10 °C", "", "", "", "", "Conserver à 10" + N + "°C", "", ""]])
        w("translations.csv", ["Key", "Locale", "Target"], [["K1", "fr-FR", "Ouvrir"], ["K9", "fr-FR", "Ouvrir"]])
        here = _os.getcwd()
        _os.chdir(d)
        try:
            import io as _io, contextlib as _ctx
            with _ctx.redirect_stdout(_io.StringIO()):
                rc1 = qa.main(["qa_check.py", "context.csv", "candidates.csv"])
                rep1 = list(_csv.DictReader(open("qa_report.csv", encoding="utf-8-sig")))
                rc2 = qa.main(["qa_check.py", "context.csv", "translations.csv"])
                rep2 = list(_csv.DictReader(open("qa_report.csv", encoding="utf-8-sig")))
        finally:
            _os.chdir(here)
    ok = (rc1 == 1 and list(rep1[0]) == ["Key", "Locale", "Check", "Result", "Detail"]
          and any(r["Key"] == "C100001" and r["Result"] == "PASS" for r in rep1)
          and any(r["Key"] == "C100002" and r["Check"] == "number" and r["Result"] == "FAIL" for r in rep1)
          and rc2 == 1 and any(r["Key"] == "K9" and r["Check"] == "key" for r in rep2))
    bad += not ok
    print("%-4s command line on Candidates and Translations layouts" % ("OK" if ok else "FAIL"))
    ok = qa.fix_typo("Supprimer le profil ?", locale="fr-CA") == "Supprimer le profil?" and qa.fix_typo("Tür: offen", locale="de-DE") == "Tür: offen"
    bad += not ok
    print("%-4s fix_typo by locale" % ("OK" if ok else "FAIL"))
    ok = (qa.fix_typo("Attention: «Eco» actif; 20% à 80km/h!", locale="fr-FR") == "Attention\u00a0: «\u00a0Eco\u00a0» actif\u202f; 20\u00a0% à 80\u202fkm/h\u202f!"
          and qa.fix_typo("Attention: 20%", locale="fr-CA") == "Attention\u00a0: 20\u00a0%" and qa.fix_typo("Prêt!", "\u00a0", "fr-FR") == "Prêt\u00a0!")
    bad += not ok
    print("%-4s fix_typo: narrow before ; ! ?, normal before : and inside quotation marks, or the one that is given" % ("OK" if ok else "FAIL"))
    G2 = [{"Term_EN": "saved card", "Term_Target": "carte enregistrée", "Forbidden_Target": "carte sauvée"},
          {"Term_EN": "active filter", "Term_Target": "filtre actif"},
          {"Term_EN": "USB port", "Term_Target": "port USB"},
          {"Term_EN": "main menu", "Term_Target": "menu principal"}]
    infl = [
        ("plural", "Saved card on", "Cartes enregistrées activées", None),
        ("feminine", "Active filter", "Option active : filtre actif", None),
        ("if -> ive", "Active filter", "Filtres actifs", None),
        ("al -> aux", "Main menu", "Menus principaux", None),
        ("forbidden inflected", "Saved card", "Cartes sauvées", "forbidden"),
        ("port vs porte", "USB port open", "Porte USB ouverte", "glossary"),
        ("missing term", "Saved card", "Carte mémorisée", "glossary"),
    ]
    for name, en, tgt, expect in infl:
        codes = {c for s_, c, _ in qa.check_row({"EN": en}, qa.fix_typo(tgt, locale="fr-FR"), G2, "fr-FR") if s_ == "FAIL"}
        ok = (not codes) if expect is None else (expect in codes)
        bad += not ok
        print("%-4s %-24s expected=%-9s got=%s" % ("OK" if ok else "FAIL", name, expect, sorted(codes)))
    # how hard a term binds, which entry holds, and what is only another form: (name, row, target, terms, locale, result or None)
    T = lambda source, target, **more: dict(Term_Source=source, Term_Target=target, **more)
    R = lambda text, **more: dict(Source_Text=text, Source_Locale="en-GB", **more)
    order = [T("order", "Auftrag", Forbidden_Target="Bestellung"), T("order history", "Bestellverlauf"), T("order confirmation", "Bestellung bestätigt")]
    case_ = [T("case", "Koffer", Concept_ID="box"), T("case", "Fall", Concept_ID="matter")]
    loan = [T("loan", "Ausleihe", Binding="mandatory", Forbidden_Target="Kredit|Kredite"), T("loan", "Darlehen", Binding="exception", Context="bank page")]
    D = "de-DE"
    binding = [
        ("approved term is missing", R("Return the drill"), "Bohrer zurück", [T("drill", "Bohrmaschine", Term_Status="APPROVED")], D, "FAIL"),
        ("no status said: as before", R("Return the drill"), "Bohrer zurück", [T("drill", "Akkuschrauber")], D, "FAIL"),
        ("proposed term forces nothing", R("Return the drill"), "Akkuschrauber zurück", [T("drill", "Bohrmaschine", Term_Status="DRAFT")], D, "WARN"),
        ("term in conflict", R("Return the drill"), "Akkuschrauber zurück", [T("drill", "Bohrmaschine", Term_Status="CONFLICT")], D, "WARN"),
        ("retired term is not asked for", R("Return the drill"), "Akkuschrauber zurück", [T("drill", "Bohrmaschine", Term_Status="DEPRECATED")], D, None),
        ("preferred term forces nothing", R("Return the drill"), "Bohrmaschine zurückbringen", [T("return", "Rückgabe", Binding="preferred")], D, "WARN"),
        ("preferred term, its ban holds", R("Return the drill"), "Bohrmaschine retournieren", [T("return", "Rückgabe", Binding="preferred", Forbidden_Target="retournieren")], D, "FAIL"),
        ("contextual term at its place", R("New order", Screen="Checkout"), "Neue Reihenfolge", [T("order", "Bestellung", Binding="contextual", Context="checkout")], D, "FAIL"),
        ("contextual term elsewhere", R("New order", Screen="Sort list"), "Neue Reihenfolge", [T("order", "Bestellung", Binding="contextual", Context="checkout")], D, "WARN"),
        ("term of another market", R("The drill", Market="AT"), "Bohrer", [T("drill", "Bohrmaschine", Market="DE")], D, None),
        ("the longer term covers the shorter", R("Open the order history"), "Bestellverlauf öffnen", order, D, None),
        ("the shorter stands there as well", R("Order history of this order"), "Bestellverlauf dieses Kaufs", order, D, "FAIL"),
        ("banned word inside another term", R("Order confirmation"), "Bestellung bestätigt", order, D, None),
        ("banned word by itself", R("Order confirmation of the order"), "Bestellung bestätigt für den Auftrag, Bestellung 5", order, D, "FAIL"),
        ("wrong concept, concept known", R("Case closed", Concept_ID="matter"), "Koffer geschlossen", case_, D, "FAIL"),
        ("right concept, concept known", R("Case closed", Concept_ID="matter"), "Fall geschlossen", case_, D, None),
        ("two concepts, nothing decides", R("Case closed"), "Koffer geschlossen", case_, D, "WARN"),
        ("exception at its place", R("Your loan", Screen="Bank page"), "Ihre Ausleihe", loan, D, "FAIL"),
        ("exception elsewhere", R("Your loan", Screen="Tools"), "Ihre Ausleihe", loan, D, None),
        ("plural in the source, banned word", R("Your loans"), "Ihre Kredite", loan, D, "FAIL"),
        ("plural in an English target", dict(Source_Text="Đơn hàng", Source_Locale="vi-VN"), "Orders", [T("Đơn hàng", "order")], "en-GB", None),
        ("another word in an English target", dict(Source_Text="Đơn hàng", Source_Locale="vi-VN"), "Purchases", [T("Đơn hàng", "order")], "en-GB", "FAIL"),
        ("plural with another vowel", R("Return the books"), "Bücher zurückgeben", [T("book", "Buch")], D, "WARN"),
        ("adjective bends as well", R("With a saved card"), "Mit einer gespeicherten Karte", [T("saved card", "gespeicherte Karte")], D, "WARN"),
        ("end of a compound", R("Customer order"), "Kundenauftrag", order, D, "WARN"),
        ("Arabic article on the word", R("Cancel the order"), "إلغاء الطلب", [T("order", "طلب")], "ar-SA", "WARN"),
        ("short word, other word", R("Return the bike"), "Radio zurückgeben", [T("bike", "Fahrrad")], D, "FAIL"),
        ("Vietnamese marks are letters", R("Lock the door"), "Khoa cửa", [T("lock", "khóa")], "vi-VN", "FAIL"),
    ]
    for name, row, tgt, terms, loc, expect in binding:
        got = [i for i in qa.check_row(row, tgt, terms, loc) if i[1] in ("glossary", "forbidden")]
        level = "FAIL" if any(i[0] == "FAIL" for i in got) else "WARN" if got else None
        ok = level == expect
        bad += not ok
        print("%-4s %-36s expected=%-5s got=%s" % ("OK" if ok else "FAIL", name, expect, got))
    dup = qa.check_consistency([("K1", "Off", "state", "Désactivé"), ("K2", "Off", "state", "Arrêt"),
                                ("K3", "Off", "button", "Désactiver")])
    ok = [k for k, _ in dup] == ["K2"]
    bad += not ok
    print("%-4s consistency -> %s" % ("OK" if ok else "FAIL", dup))
    # target equals source, lost diacritics, decimal separator, plural branches: (name, EN, target, locale, warning or None)
    names = [{"Term_EN": "Notely", "Term_Target": "Notely"}, {"Term_EN": "Pro", "Term_Target": "Pro"}]
    one, few = "one {# plik} ", "few {# pliki} "
    en_f = "{n, plural, one {# file} other {# files}}"
    en_o = "{n, selectordinal, one {#st place} two {#nd place} few {#rd place} other {#th place}}"
    m = lambda body: "{n, plural, " + body + "}"
    lang = [
        ("de same as source", "Shopping cart", "Shopping cart", "de-DE", "untranslated"),
        ("ja same as source", "Save changes", "Save changes", "ja-JP", "untranslated"),
        ("es ICU same as source", en_f, en_f, "es-ES", "untranslated"),
        ("name stays", "Notely Pro", "Notely Pro", "de-DE", None),
        ("abbreviation stays", "USB", "USB", "vi-VN", None),
        ("variable only", "{name} · {speed} km/h", "{name} · {speed} km/h", "it-IT", None),
        ("en-GB may equal", "Shopping cart", "Shopping cart", "en-GB", None),
        ("vi correct", "Settings", "Cài đặt", "vi-VN", None),
        ("vi marks lost, two words", "Settings", "Cai dat", "vi-VN", "diacritics"),
        ("vi marks lost, sentence", "Your account is locked", "Tai khoan cua ban da bi khoa", "vi-VN", "diacritics"),
        ("vi correct without marks", "Join", "Tham gia", "vi-VN", None),
        ("vi name in sentence", "Open Notely", "Mở Notely", "vi-VN", None),
        ("vi decimal comma", "Rating: 4.5 out of 5", "Đánh giá: 4,5 trên 5", "vi-VN", None),
        ("vi decimal point", "Rating: 4.5 out of 5", "Đánh giá: 4.5 trên 5", "vi-VN", "decimal"),
        ("de decimal point", "Pressure 2.5 bar", "Druck 2.5 bar", "de-DE", "decimal"),
        ("de-CH decimal point", "Pressure 2.5 bar", "Druck 2.5 bar", "de-CH", None),
        ("es-ES decimal point", "Rating 4.5", "Valoración 4.5", "es-ES", "decimal"),
        ("es-MX decimal point", "Rating 4.5", "Calificación 4.5", "es-MX", None),
        ("ja decimal comma", "Rating 4.5", "評価 4,5", "ja-JP", "decimal"),
        ("ja decimal point", "Rating 4.5", "評価 4.5", "ja-JP", None),
        ("version keeps its point", "Requires version 2.5", "Cần phiên bản 2.5", "vi-VN", None),
        ("thousands are no decimal", "1,000 files", "1.000 tệp", "vi-VN", None),
        ("vi separators of the source", "Total: 1,250.50", "Tổng: 1,250.50", "vi-VN", "decimal"),
        ("vi separators correct", "Total: 1,250.50", "Tổng: 1.250,50", "vi-VN", None),
        ("vi month as number", "Free until 31 March", "Miễn phí đến 31 tháng 3", "vi-VN", None),
        ("ja month as number", "Free until 31 March", "3月31日まで無料", "ja-JP", None),
        ("vi wrong month", "Free until 31 March", "Miễn phí đến 31 tháng 5", "vi-VN", "number"),
        ("vi plural complete", en_f, m("other {# tệp}"), "vi-VN", None),
        ("vi plural with one", en_f, m("one {# tệp} other {# tệp}"), "vi-VN", "plural"),
        ("ja plural complete", en_f, m("other {# 件のファイル}"), "ja-JP", None),
        ("pl plural complete", en_f, m(one + few + "many {# plików} other {# pliku}"), "pl-PL", None),
        ("pl plural lacks few", en_f, m(one + "many {# plików} other {# pliku}"), "pl-PL", "plural"),
        ("ru plural like English", en_f, m("one {# файл} other {# файла}"), "ru-RU", "plural"),
        ("ar plural complete", en_f, m("zero {لا ملفات} one {ملف واحد} two {ملفان} few {# ملفات} many {# ملفًا} other {# ملف}"), "ar-EG", None),
        ("ar plural by exact numbers", en_f, m("=0 {لا ملفات} =1 {ملف واحد} =2 {ملفان} few {# ملفات} many {# ملفًا} other {# ملف}"), "ar-EG", None),
        ("ar plural lacks two", en_f, m("zero {لا ملفات} one {ملف واحد} few {# ملفات} many {# ملفًا} other {# ملف}"), "ar-EG", "plural"),
        ("fr plural complete", en_f, m("one {# fichier} other {# fichiers}"), "fr-FR", None),
        ("fr plural with many", en_f, m("one {# fichier} many {# de fichiers} other {# fichiers}"), "fr-FR", None),
        ("fr =1 leaves 0", en_f, m("=1 {# fichier} other {# fichiers}"), "fr-FR", "plural"),
        ("de =1 is enough", en_f, m("=1 {eine Datei} other {# Dateien}"), "de-DE", None),
        ("cs plural complete", en_f, m("one {# soubor} few {# soubory} many {# souboru} other {# souborů}"), "cs-CZ", None),
        ("fr ordinal complete", en_o, "{n, selectordinal, one {#re place} other {#e place}}", "fr-FR", None),
        ("de ordinal like English", en_o, "{n, selectordinal, one {#. Platz} two {#. Platz} few {#. Platz} other {#. Platz}}", "de-DE", "plural"),
        ("unknown language", en_f, m("one {# x} other {# y}"), "xx", "plural"),
        ("nested select and plural", "{g, select, a {{n, plural, one {# file} other {# files}}} other {none}}",
         "{g, select, a {{n, plural, one {# Datei} other {# Dateien}}} other {keine}}", "de-DE", None),
    ]
    mail = [{"Term_EN": "email", "Term_Target": "correo electrónico"}]
    lang = [(*x, names) for x in lang] + [
        ("Wi-Fi stays", "Wi-Fi", "Wi-Fi", "de-DE", None, []), ("Bluetooth stays", "Bluetooth", "Bluetooth", "vi-VN", None, []),
        ("NFC and GPS stay", "NFC · GPS", "NFC · GPS", "ja-JP", None, []), ("QR and PIN stay", "QR / PIN", "QR / PIN", "pl-PL", None, []),
        ("Email stays", "Email", "Email", "vi-VN", None, []), ("name in a translated text", "Turn on Wi-Fi", "Bật Wi-Fi", "vi-VN", None, []),
        ("name does not hide the rest", "Turn on Bluetooth", "Turn on Bluetooth", "de-DE", "untranslated", []),
        ("pin the verb is no PIN", "Pin", "Pin", "de-DE", "untranslated", []),
        ("terms file wins: warning", "Email", "Email", "es-ES", "untranslated", mail),
        ("terms file wins: missing term", "Email", "Email", "es-ES", "glossary", mail),
        ("terms file wins: correct", "Email", "Correo electrónico", "es-ES", None, mail),
    ]
    places = [{"Term_EN": "Ho Chi Minh City", "Term_Target": "Thành phố Hồ Chí Minh|Hồ Chí Minh"}, {"Term_EN": "Green Home", "Term_Target": "Nhà Xanh Việt"}]
    V = "vi-VN"
    lang += [
        ("vi space before ?", "Delete profile?", "Xóa hồ sơ ?", V, "spacing", []),
        ("vi space before !", "Saved!", "Đã lưu !", V, "spacing", []),
        ("vi space before :", "Total: 5", "Tổng cộng : năm", V, "spacing", []),
        ("vi space before ;", "Saved; not sent", "Đã lưu ; chưa gửi", V, "spacing", []),
        ("vi no-break space before ?", "Delete profile?", "Xóa hồ sơ\u00a0?", V, "spacing", []),
        ("vi space after a variable", "Delete {name}?", "Xóa {name} ?", V, "spacing", []),
        ("vi title case", "Account settings", "Cài Đặt Tài Khoản", V, "titlecase", []),
        ("vi title case in one sentence", "Done. View your order now", "Đã xong. Xem Đơn Hàng Ngay", V, "titlecase", []),
        ("vi title case, name not in terms", "Green Home", "Nhà Xanh Việt", V, "titlecase", []),
        ("vi question correct", "Delete profile?", "Xóa hồ sơ?", V, None, []),
        ("vi colon correct", "Total: 5", "Tổng cộng: 5", V, None, []),
        ("vi colon after a variable", "{name}: online", "{name}: đang trực tuyến", V, None, []),
        ("vi time", "Starts at 22:00", "Bắt đầu lúc 22:00", V, None, []),
        ("vi ratio", "Ratio 16 : 9", "Tỷ lệ 16 : 9", V, None, []),
        ("vi address", "See https://example.com/?a=1", "Xem https://example.com/?a=1", V, None, []),
        ("vi sentence case", "Account settings", "Cài đặt tài khoản", V, None, []),
        ("vi two words with capitals", "New York", "Đà Nẵng", V, None, []),
        ("vi name in a sentence", "Delivery to Ho Chi Minh City", "Giao hàng đến Thành phố Hồ Chí Minh", V, None, []),
        ("vi name alone in terms", "Ho Chi Minh City", "Hồ Chí Minh", V, None, places),
        ("vi product name in terms", "Green Home", "Nhà Xanh Việt", V, None, places),
        ("vi abbreviations", "Turn on GPS and NFC", "Bật GPS và NFC", V, None, []),
        ("vi capitals throughout", "WARNING: BATTERY LOW", "CẢNH BÁO: PIN YẾU", V, None, []),
        ("vi short sentences", "Done. Thank you!", "Xong. Cảm ơn!", V, None, []),
        ("vi ICU correct", "{n, plural, one {# file: open} other {# files: open}}", "{n, plural, other {# tệp: đang mở}}", V, None, []),
        ("ar percent sign", "80% charged", "الشحن ٨٠٪", "ar-SA", None, []),
        ("fa percent sign, other number", "80% charged", "شارژ ۸۱٪", "fa-IR", "number", []),
        ("fr space stays", "Delete profile?", "Supprimer le profil\u202f?", "fr-FR", None, []),
        ("de title case is no matter", "Account settings", "Neue Datei Öffnen", "de-DE", None, []),
    ]
    for name, en, tgt, loc, expect, terms in lang:
        got = {c for s_, c, _ in qa.check_row({"EN": en}, tgt, terms, loc)}
        ok = (not got) if expect is None else (expect in got)
        bad += not ok
        print("%-4s %-28s expected=%-12s got=%s" % ("OK" if ok else "FAIL", name, expect, sorted(got)))
    print("\nRESULT: %s" % ("ALL PASSED" if not bad else "%d CASES FAILED" % bad))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
