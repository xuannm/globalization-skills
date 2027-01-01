#!/usr/bin/env python3
"""Keep the languages of a localization project in one file, and say what is left to do for each. Standard library only, no network.

  python l10n_project.py init l10n-project.json --id <project> --source en-US --targets "vi-VN, Canadian French, de-DE"
  python l10n_project.py add l10n-project.json Polish "tiếng Thổ Nhĩ Kỳ"
  python l10n_project.py disable|enable|remove l10n-project.json German
  python l10n_project.py source l10n-project.json vi-VN           change the source language; nothing is deleted, the old one stays in the history
  python l10n_project.py rules l10n-project.json pl-PL rules.json  rules for one locale, as qa_check.set_rules() reads them
  python l10n_project.py parent l10n-project.json fr-CA fr-FR      take the declared rules of another locale as a basis
  python l10n_project.py show l10n-project.json [locale]           languages, or the rules in force for one locale and where each comes from
  python l10n_project.py work l10n-project.json strings.csv [translations.csv] [--only pl-PL,tr-TR] [--out work.csv]
  python l10n_project.py resolve "Traditional Chinese"             which tag a name stands for

Languages are data of the project. A language that this script has never seen is accepted when its tag is well formed (BCP 47, RFC 5646); it is
then marked as not known here, and the checks that need knowledge of it are listed as missing. Nothing about a language is guessed.
The project file belongs to the project. It is never written into the folder of the skill.
"""
import csv
import datetime
import json
import pathlib
import os
import re
import sys
import unicodedata

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import qa_check as qa  # noqa: E402

FORMAT = "l10n-project/1"
TAG = re.compile(r"(?P<lang>[a-z]{2,3}(?:-[a-z]{3}){0,3}|[a-z]{4,8})(?:-(?P<script>[a-z]{4}))?(?:-(?P<region>[a-z]{2}|\d{3}))?"
                 r"(?P<variants>(?:-(?:[a-z0-9]{5,8}|\d[a-z0-9]{3}))*)(?P<ext>(?:-[0-9a-wy-z](?:-[a-z0-9]{2,8})+)*)(?P<private>-x(?:-[a-z0-9]{1,8})+)?", re.I)
OLD = {"iw": "he", "in": "id", "ji": "yi", "mo": "ro"}                                # replaced codes of the IANA registry
# code: English name, Vietnamese name. A help for names in requests, not a list of what is allowed.
NAMES = {"en": "English|tiếng Anh", "vi": "Vietnamese|tiếng Việt", "fr": "French|tiếng Pháp", "de": "German|tiếng Đức", "es": "Spanish|tiếng Tây Ban Nha", "it": "Italian|tiếng Ý",
         "pt": "Portuguese|tiếng Bồ Đào Nha", "nl": "Dutch|tiếng Hà Lan", "pl": "Polish|tiếng Ba Lan", "tr": "Turkish|tiếng Thổ Nhĩ Kỳ", "ru": "Russian|tiếng Nga",
         "uk": "Ukrainian|tiếng Ukraina", "cs": "Czech|tiếng Séc", "sk": "Slovak|tiếng Slovak", "hu": "Hungarian|tiếng Hungary", "ro": "Romanian|tiếng Romania", "bg": "Bulgarian|tiếng Bulgaria",
         "el": "Greek|tiếng Hy Lạp", "sv": "Swedish|tiếng Thụy Điển", "da": "Danish|tiếng Đan Mạch", "nb": "Norwegian|tiếng Na Uy", "fi": "Finnish|tiếng Phần Lan", "ja": "Japanese|tiếng Nhật",
         "ko": "Korean|tiếng Hàn", "zh": "Chinese|tiếng Trung", "th": "Thai|tiếng Thái", "id": "Indonesian|tiếng Indonesia", "ms": "Malay|tiếng Mã Lai", "fil": "Filipino|tiếng Philippines",
         "hi": "Hindi|tiếng Hindi", "bn": "Bengali|tiếng Bengal", "ta": "Tamil|tiếng Tamil", "ur": "Urdu|tiếng Urdu", "fa": "Persian|tiếng Ba Tư", "ar": "Arabic|tiếng Ả Rập", "he": "Hebrew|tiếng Do Thái",
         "km": "Khmer|tiếng Khmer", "lo": "Lao|tiếng Lào", "my": "Burmese|tiếng Miến Điện", "hr": "Croatian|tiếng Croatia", "sr": "Serbian|tiếng Serbia", "sl": "Slovenian|tiếng Slovenia",
         "et": "Estonian|tiếng Estonia", "lv": "Latvian|tiếng Latvia", "lt": "Lithuanian|tiếng Litva", "ca": "Catalan|tiếng Catalan", "sw": "Swahili|tiếng Swahili", "kk": "Kazakh|tiếng Kazakh"}
REGIONS = {"US": "united states|american|usa|mỹ|hoa kỳ", "GB": "united kingdom|british|uk|anh quốc", "VN": "vietnam|viet nam|việt nam", "FR": "france|pháp", "CA": "canada|canadian", "BE": "belgium|belgian|bỉ",
           "CH": "switzerland|swiss|thụy sĩ", "DE": "germany|đức", "AT": "austria|austrian|áo", "ES": "spain|european|tây ban nha", "MX": "mexico|mexican", "BR": "brazil|brazilian", "PT": "portugal|bồ đào nha",
           "SA": "saudi arabia|saudi|ả rập xê út", "AE": "united arab emirates|emirati|uae", "EG": "egypt|egyptian|ai cập", "TW": "taiwan|taiwanese|đài loan", "HK": "hong kong|hồng kông", "CN": "china|mainland china|trung quốc",
           "SG": "singapore", "JP": "japan|nhật bản", "KR": "south korea|korea|hàn quốc", "TH": "thailand|thái lan", "ID": "indonesia", "IN": "india|indian|ấn độ", "AU": "australia|australian|úc", "PL": "poland|ba lan",
           "TR": "turkey|türkiye|thổ nhĩ kỳ", "IT": "italy|ý", "NL": "netherlands|hà lan"}
ALIASES = {"traditional chinese": "zh-Hant", "simplified chinese": "zh-Hans", "tiếng trung phồn thể": "zh-Hant", "tiếng trung giản thể": "zh-Hans", "phồn thể": "zh-Hant", "giản thể": "zh-Hans",
           "farsi": "fa", "mandarin": "zh", "bahasa": "id", "latin american spanish": "es-419"}
SCRIPT = {("zh", "TW"): "Hant", ("zh", "HK"): "Hant", ("zh", "MO"): "Hant", ("zh", "CN"): "Hans", ("zh", "SG"): "Hans", ("zh", "MY"): "Hans", ("sr", ""): "", ("pa", "PK"): "Arab"}
RTL_LANG, RTL_SCRIPT = {"ar", "he", "fa", "ur", "yi", "ps", "sd", "ug", "dv", "ckb", "syr"}, {"Arab", "Hebr", "Thaa", "Syrc", "Nkoo", "Adlm"}
PACKS = {"fr-FR": "pack", "fr-CA": "pack"}                # references/locales/ of the translation skills
PACKS.update({x: "pack with the basis of each line, not confirmed by a native speaker" for x in "vi-VN en-US en-GB de-DE ja-JP ko-KR zh-CN zh-TW es-ES it-IT id-ID th-TH ar-SA he-IL fa-IR ur-PK "
              "pt-BR nl-NL ru-RU pl-PL tr-TR hi-IN".split()})
NEAR = {x: ("ar-SA", "pack ar-SA with its table for other Arab countries, not confirmed by a native speaker") for x in ("ar", "ar-AE", "ar-EG", "ar-MA")}      # one pack that names the differences of these
MEASURED = {"fr-FR": "90 seeded cases", "vi-VN": "80 seeded cases, not confirmed by a native speaker"}
STATES = ("active", "disabled", "removed")
DONE = {"APPROVED": "approved", "AI_CHECKED": "checked by AI", "CHECKED": "checked, not independent", "DRAFT": "waiting for checks", "PENDING_REVIEW": "waiting for a person", "BLOCKED": "blocked"}


class Wrong(Exception):
    """The call or a file cannot be used as it is."""


def split(tag):
    m = TAG.fullmatch((tag or "").strip().replace("_", "-"))
    if not m:
        raise Wrong("'%s' is no well-formed language tag (BCP 47), for example pl-PL or zh-Hant" % tag)
    return m


def normal(tag):
    """The tag in its usual form: zh_hant_tw -> zh-Hant-TW. Regions and scripts are kept, never merged."""
    m = split(tag)
    lang = OLD.get(m["lang"].lower(), m["lang"].lower())
    return "-".join(x for x in (lang, (m["script"] or "").title(), (m["region"] or "").upper()) if x) + ((m["variants"] or "") + (m["ext"] or "") + (m["private"] or "")).lower()


def same_text(tag):
    """The tag with the script that its region implies, to find two entries for one written language: zh-TW and zh-Hant-TW."""
    m = split(normal(tag))
    script = m["script"] or SCRIPT.get((m["lang"], m["region"] or ""), "")
    return "-".join(x for x in (m["lang"], script, m["region"]) if x) + (m["variants"] or "") + (m["ext"] or "") + (m["private"] or "")


def key(text):
    return re.sub(r"\s+", " ", unicodedata.normalize("NFC", text).strip().casefold())


def resolve(name):
    """(tag, note) for a tag or for a name in English or Vietnamese. A region is only taken from what was said."""
    said = key(name)
    if said in ALIASES:
        return ALIASES[said], ""
    langs = {key(n): code for code, both in NAMES.items() for n in both.split("|")}
    regions = {key(n): code for code, names in REGIONS.items() for n in names.split("|")}
    if said in langs:
        return langs[said], "no region was named: %s holds for the language as a whole" % langs[said]
    for lang in sorted(langs, key=len, reverse=True):                       # "Brazilian Portuguese", "French (Canada)", "tiếng Ả Rập cho Ả Rập Xê Út"
        if re.search(r"(?<!\w)%s(?!\w)" % re.escape(lang), said):
            rest = re.sub(r"[(),]|(?<!\w)(?:for|in|of|the|market|cho|ở|tại|thị trường)(?!\w)", " ", said.replace(lang, " ", 1))
            rest = key(rest)
            if rest in regions:
                return normal("%s-%s" % (langs[lang], regions[rest])), ""
            for alias, tag in ALIASES.items():
                if alias.endswith(lang) and rest and alias.startswith(rest):
                    return tag, ""
            raise Wrong("'%s': the language is %s, but '%s' is not known here. Give the tag, for example %s-XX" % (name, langs[lang], rest, langs[lang]))
    if re.fullmatch(r"[A-Za-z]{2,3}([-_][A-Za-z0-9]+)*", name.strip()) or re.fullmatch(r"[A-Za-z]{4,8}([-_][A-Za-z0-9]+)+", name.strip()):
        tag = normal(name)
        known = tag.split("-")[0] in NAMES or qa.convention(tag) is not None
        return tag, "" if known else "the language %s is not known here: nothing about it is assumed" % tag.split("-")[0]
    raise Wrong("'%s' is neither a language tag nor a name known here. Give its tag (BCP 47)" % name)


def new(project, source, targets):
    tag, _ = resolve(source)
    data = {"format": FORMAT, "project_id": project, "source_locale": tag, "source_revision": "", "locales": [], "history": []}
    add(data, targets)
    return data


def note(data, what):
    data["history"].append({"date": datetime.date.today().isoformat(), "what": what})


def entry(data, tag):
    return next((x for x in data["locales"] if same_text(x["locale"]) == same_text(tag)), None)


def add(data, names):
    said = []
    for name in names:
        tag, remark = resolve(name)
        if same_text(tag) == same_text(data["source_locale"]):
            raise Wrong("%s is the source language" % tag)
        have = entry(data, tag)
        if have and have["state"] == "active":
            said.append("%s is there already%s" % (have["locale"], "" if have["locale"] == tag else ": %s means the same" % tag))
            continue
        if have:
            have["state"] = "active"
            note(data, "%s active again" % have["locale"])
            said.append("%s is active again; its earlier translations are used" % have["locale"])
            continue
        data["locales"].append({"locale": tag, "state": "active"})
        note(data, "added %s" % tag)
        kin = [x["locale"] for x in data["locales"][:-1] if x["locale"].split("-")[0] == tag.split("-")[0]]
        said.append("%s added%s%s" % (tag, "; " + remark if remark else "", "; %s stays apart, nothing is approved across regions or scripts" % ", ".join(kin) if kin else ""))
    return said


def change(data, names, state):
    said = []
    for name in names:
        tag, _ = resolve(name)
        found = [x for x in data["locales"] if x["locale"] == tag] or [x for x in data["locales"] if entry(data, tag) is x] or [x for x in data["locales"] if "-" not in tag and x["locale"].split("-")[0] == tag]
        if not found:
            raise Wrong("%s is not in this project" % tag)
        if len(found) > 1:
            raise Wrong("%s can mean %s: name one" % (name, " or ".join(x["locale"] for x in found)))
        found[0]["state"] = state
        note(data, "%s: %s" % (found[0]["locale"], state))
        said.append("%s is %s. Its translations are kept" % (found[0]["locale"], state))
    return said


def change_source(data, name):
    tag, _ = resolve(name)
    old = data["source_locale"]
    if same_text(tag) == same_text(old):
        return ["%s is the source language already" % old]
    data["source_locale"] = tag
    data["source_changed_from"] = old
    said = ["the source is %s now, before %s. Every translation was made from %s: `work` lists them for a new check, their approval stays in the history" % (tag, old, old)]
    have = entry(data, tag)
    if have:
        data["locales"].remove(have)
        said.append("%s was a target and is the source now" % tag)
    note(data, "source language %s -> %s" % (old, tag))
    return said


def effective(data, tag):
    """[(field, value, where from)] for one locale."""
    tag = normal(tag)
    m, lang = split(tag), tag.split("-")[0]
    script = m["script"] or SCRIPT.get((lang, m["region"] or ""), "")
    rows = [("direction", "rtl" if lang in RTL_LANG and script != "Latn" or script in RTL_SCRIPT else "ltr", "script and language")]
    qa.set_rules({})
    conv = qa.convention(tag)
    rows.append(("decimal", conv or "not known", "CLDR 48, in qa_check.py" if conv else ""))
    for kind, table in (("plural", qa.CARDINAL), ("ordinal", qa.ORDINAL)):
        rows.append((kind, sorted(table[lang]) + ["other"] if lang in table else "not known", "CLDR 48, in qa_check.py" if lang in table else ""))
    near = NEAR.get(tag, (tag, ""))
    given = {k: (v, "guidance of the language, references/locales/%s.md" % near[0]) for k, v in (("guidance", PACKS.get(tag) or near[1]),) if v}
    rows += [(k, v, w) for k, (v, w) in given.items()] or [("guidance", "none", "")]
    for k, v, part in qa.project_rules(data, tag):
        rows = [r for r in rows if r[0] != k] + [(k, v, "project, %s" % part)]
    return rows


def maturity(data, tag):
    """What is there for a locale, each point apart. None follows from another."""
    x, lang = entry(data, tag) or {}, tag.split("-")[0]
    rules = {r[0] for r in effective(data, tag) if str(r[2]).startswith("project")}
    checks = ["variables, tags, numbers, units, length, terms"] + (["plural"] if lang in qa.CARDINAL or "plural" in rules else []) + (["spacing"] if lang in ("fr", "vi") or rules & {"no_space_before", "nbsp_before"} else [])
    return {"recognised": lang in NAMES or qa.convention(tag) is not None, "guidance": PACKS.get(tag) or NEAR.get(tag, ("", "none"))[1], "automatic checks": ", ".join(checks),
            "measured": MEASURED.get(tag, "no"), "confirmed by a native speaker": x.get("confirmed_by", "no"), "approved for the project": x.get("approved_by", "no")}


def read(path):
    if not pathlib.Path(path).is_file():
        raise Wrong("%s is not there" % path)
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def work(data, strings, done, only=()):
    """(rows, count). One row for every string and active locale: what has to happen. The count adds up for each locale."""
    ids = [(s.get("Key") or "").strip() for s in strings]
    twice = sorted({i for i in ids if ids.count(i) > 1})
    if twice or "" in ids:
        raise Wrong("strings without a Key, or with the same one: %s" % ", ".join(i or "(empty)" for i in (twice or [""])[:5]))
    only = {same_text(resolve(o)[0]) for o in only}
    have, extra = {}, []
    names = {same_text(x["locale"]) for x in data["locales"]}
    for t in done:
        k = ((t.get("Key") or "").strip(), same_text(t.get("Locale") or "und"))
        if k in have:
            raise Wrong("translated twice: %s in %s" % (k[0], t.get("Locale")))
        have[k] = t
        if k[0] not in ids or k[1] not in names:
            extra.append(k)
    rows, count = [], {}
    for x in data["locales"]:
        tag, c = x["locale"], {}
        for s in strings:
            t = have.get((s["Key"].strip(), same_text(tag)))
            status = ((t or {}).get("Target_Status") or "").strip().upper()
            if x["state"] != "active":
                word = "excluded: %s" % x["state"]
            elif only and same_text(tag) not in only:
                word = "left out of this run"
            elif (s.get("Context_Status") or "READY").strip().upper() == "OUT_OF_SCOPE":
                word = "excluded: out of scope"
            elif (s.get("Context_Status") or "READY").strip().upper() == "HOLD":
                word = "blocked: the source is on hold"
            elif not t or not (t.get("Target") or "").strip():
                word = "missing"
            elif data.get("source_changed_from") and (t.get("Source_Locale") or data["source_changed_from"]) != data["source_locale"]:
                word = "check again: made from %s" % (t.get("Source_Locale") or data["source_changed_from"])
            elif (s.get("Source_Revision") or "") != (t.get("Source_Revision") or "") or status == "STALE":
                word = "check again: the source changed"
            else:
                word = DONE.get(status, "unknown status")
            c[word] = c.get(word, 0) + 1
            rows.append({"Key": s["Key"].strip(), "Locale": tag, "Work": word, "Target_Status": status, "Risk": (s.get("Risk") or "").strip()})
        count[tag] = c
        assert sum(c.values()) == len(strings)
    return rows, count, extra


def load(path):
    try:
        with open(path, encoding="utf-8-sig") as f:
            data = json.load(f)
    except (OSError, ValueError) as why:
        raise Wrong("%s cannot be read: %s" % (path, why))
    bad = faults(data)
    if bad:
        raise Wrong("%s: %s" % (path, "; ".join(bad)))
    return data


def faults(data):
    if not isinstance(data, dict) or data.get("format") != FORMAT:
        return ["the format is not %s" % FORMAT]
    out, seen = [], {}
    for x in data.get("locales", []):
        try:
            tag = same_text(x.get("locale"))
        except Wrong as why:
            out.append(str(why))
            continue
        if tag in seen:
            out.append("%s and %s are the same language" % (seen[tag], x["locale"]))
        seen[tag] = x["locale"]
        if x.get("state") not in STATES:
            out.append("%s: the state is one of %s" % (x["locale"], ", ".join(STATES)))
        out += ["%s: %s" % (x["locale"], f) for f in qa.rule_faults(x.get("rules") or {})]
    try:
        split(data.get("source_locale"))
        for x in data.get("locales", []):
            if x.get("parent") and x["parent"] not in seen.values():
                out.append("%s: its parent %s is not in the project" % (x["locale"], x["parent"]))
            qa.project_rules(data, x.get("locale"))
    except (Wrong, ValueError) as why:
        out.append(str(why))
    return list(dict.fromkeys(out))


def save(path, data):
    text = json.dumps(data, ensure_ascii=False, indent=1) + "\n"
    with open(path + ".tmp", "w", encoding="utf-8") as f:                      # whole or not at all
        f.write(text)
    os.replace(path + ".tmp", path)


def option(argv, name, default=None):
    if name not in argv:
        return argv, default
    i = argv.index(name)
    if i + 1 >= len(argv):
        raise Wrong("%s needs a value" % name)
    return argv[:i] + argv[i + 2:], argv[i + 1]


def run(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    do, rest = argv[0], argv[1:]
    if do == "resolve":
        print("%s%s" % ((lambda t: (t[0], "  (%s)" % t[1] if t[1] else ""))(resolve(" ".join(rest)))))
        return 0
    if do == "init":
        rest, project = option(rest, "--id")
        rest, source = option(rest, "--source")
        rest, targets = option(rest, "--targets", "")
        if not project or not source:
            raise Wrong("init needs --id and --source: no language is taken for granted")
        if os.path.exists(rest[0]):
            raise Wrong("%s exists already" % rest[0])
        data = new(project, source, [t for t in targets.split(",") if t.strip()])
        save(rest[0], data)
        print("%s: %s -> %s" % (rest[0], data["source_locale"], ", ".join(x["locale"] for x in data["locales"]) or "no target yet"))
        return 0
    rest, only = option(rest, "--only", "")
    rest, out = option(rest, "--out", "work.csv")
    path, data = rest[0], load(rest[0])
    if do in ("add", "disable", "enable", "remove", "source"):
        if len(rest) < 2:
            raise Wrong("%s needs a language" % do)
        said = add(data, rest[1:]) if do == "add" else change_source(data, " ".join(rest[1:])) if do == "source" else change(data, rest[1:], {"disable": "disabled", "enable": "active", "remove": "removed"}[do])
    elif do in ("rules", "parent") and len(rest) == 3:
        x = entry(data, resolve(rest[1])[0])
        if not x:
            raise Wrong("%s is not in this project" % rest[1])
        if do == "rules":
            with open(rest[2], encoding="utf-8-sig") as f:
                x["rules"] = json.load(f)
        else:
            x["parent"] = resolve(rest[2])[0]
        note(data, "%s of %s" % (do, x["locale"]))
        bad = faults(data)
        if bad:
            raise Wrong("; ".join(bad))
        said = ["%s of %s taken over" % (do, x["locale"])]
    elif do == "show":
        if len(rest) > 1:
            for f, v, w in effective(data, resolve(rest[1])[0]):
                print("%-18s %-40s %s" % (f, ", ".join(v) if isinstance(v, list) else v, w))
            print()
            for k, v in maturity(data, resolve(rest[1])[0]).items():
                print("%-32s %s" % (k, {True: "yes", False: "no"}.get(v, v)))
        else:
            print("Project %s, source %s" % (data["project_id"], data["source_locale"]))
            for x in data["locales"]:
                m = maturity(data, x["locale"])
                print("%-12s %-9s guidance: %s; measured: %s; native speaker: %s" % (x["locale"], x["state"], m["guidance"], m["measured"], m["confirmed by a native speaker"]))
        return 0
    elif do == "work" and len(rest) in (2, 3):
        rows, count, extra = work(data, read(rest[1]), read(rest[2]) if len(rest) > 2 else [], [o for o in only.split(",") if o.strip()])
        with open(out, "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, ["Key", "Locale", "Work", "Target_Status", "Risk"])
            w.writeheader()
            w.writerows(rows)
        for tag, c in count.items():
            print("%-12s %s = %d strings" % (tag, " + ".join("%d %s" % (n, k) for k, n in sorted(c.items())), sum(c.values())))
        for k in extra:
            print("not in the source or the project: %s in %s (kept, not counted)" % k)
        print("written: %s" % out)
        return 0
    else:
        print(__doc__)
        return 2
    save(path, data)
    print("\n".join(said))
    return 0


def main():
    try:
        return run(sys.argv[1:])
    except Wrong as why:
        print("Not done: %s" % why)
        return 2


if __name__ == "__main__":
    sys.exit(main())
