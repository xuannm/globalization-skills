#!/usr/bin/env python3
"""Write refs/markets.json, the facts about every country that a standard knows, from a folder with files of the Unicode CLDR.

    python tools/make_markets.py <folder> --version 48

The folder holds, from https://github.com/unicode-org/cldr-json at the tag of that version: measurementData.json, weekData.json, timeData.json,
territoryInfo.json, currencyData.json, territoryContainment.json (cldr-core/supplemental), territories.json (cldr-localenames-full/main/en), and in
num/ the file numbers.json of ar-XX for each country XX, named XX.json. Nothing is loaded from the network. Groups, notes and corrections that people wrote
stay as they are, and the corrections go over the new countries; only `cldr` and `countries` and the groups taken from the containment are written anew. Run it for a new version of the CLDR.
"""
import json, pathlib, re, sys

OUT = pathlib.Path(__file__).resolve().parent.parent / "sources/xnm-globalization/src/refs/markets.json"
REGIONS = {"Africa": "002", "Europe": "150", "Southeast Asia": "035", "East Asia": "030", "South Asia": "034", "Central Asia": "143", "Latin America and Caribbean": "419", "Oceania": "009", "European Union": "EU"}


def main(argv):
    here = pathlib.Path(argv[0])
    read = lambda n: json.loads((here / n).read_text(encoding="utf-8"))
    sup = lambda n, k: read(n)["supplemental"][k]
    measure, week, time_ = sup("measurementData.json", "measurementData"), sup("weekData.json", "weekData"), sup("timeData.json", "timeData")
    info, money, inside = sup("territoryInfo.json", "territoryInfo"), sup("currencyData.json", "currencyData")["region"], sup("territoryContainment.json", "territoryContainment")
    names = read("territories.json")["main"]["en"]["localeDisplayNames"]["territories"]
    of = lambda table, c: table.get(c, table["001"])

    def leaves(code):
        out = set()
        for c in inside.get(code, {}).get("_contains", []):
            out |= leaves(c) if c in inside and not re.fullmatch("[A-Z]{2}", c) else {c}
        return out

    countries = {}
    for c in sorted(info):
        if not re.fullmatch("[A-Z]{2}", c) or c not in names or c == "ZZ":
            continue
        now = [k for x in money.get(c, []) for k, v in x.items() if "_from" in v and "_to" not in v and v.get("_tender") != "false"]
        people = info[c].get("languagePopulation", {})
        rank = lambda kinds: [l.replace("_", "-") for l, v in sorted(people.items(), key=lambda x: -float(x[1].get("_populationPercent", 0))) if v.get("_officialStatus") in kinds]
        row = {"name": names[c], "languages": rank(("official", "de_facto_official")), "regional": rank(("official_regional",)), "currency": now, "measures": of(measure["measurementSystem"], c),
               "temperature": "fahrenheit" if measure["measurementSystem-category-temperature"].get(c, of(measure["measurementSystem"], c)) == "US" else "celsius",
               "paper": of(measure["paperSize"], c), "week": of(week["firstDay"], c), "weekend": "-".join(dict.fromkeys((of(week["weekendStart"], c), of(week["weekendEnd"], c)))),
               "clock": of(time_, c)["_preferred"]}
        if (here / "num" / (c + ".json")).exists():
            row["arabic digits"] = next(iter(read("num/%s.json" % c)["main"].values()))["numbers"]["defaultNumberingSystem"]
        countries[c] = {k: v for k, v in row.items() if v not in ([], "")}
    old = json.loads(OUT.read_text(encoding="utf-8"))
    for f in old.get("corrections", []):
        now = countries[f["market"]].get(f["rule"])
        if now != f["standard"]:
            print("look again: %s, %s: the standard said %s and says %s now, the correction says %s" % (f["market"], f["rule"], f["standard"], now, f["value"]))
        countries[f["market"]][f["rule"]] = f["value"]
    old["cldr"], old["countries"] = argv[argv.index("--version") + 1], countries
    old["groups"].update({n: sorted(leaves(c) & set(countries)) for n, c in REGIONS.items()})
    lines = lambda d: "{\n" + ",\n".join("  %s: %s" % (json.dumps(k), json.dumps(v, ensure_ascii=False)) for k, v in d.items()) + "\n }"
    OUT.write_text("{\n" + ",\n".join(' %s: %s' % (json.dumps(k), lines(v) if isinstance(v, dict) else "[\n  " + ",\n  ".join(json.dumps(x, ensure_ascii=False) for x in v) + "\n ]" if isinstance(v, list) else json.dumps(v, ensure_ascii=False))
                                      for k, v in old.items()) + "\n}\n", encoding="utf-8")
    print("%d countries, %d groups" % (len(countries), len(old["groups"])))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]) if len(sys.argv) > 3 else print(__doc__) or 2)
