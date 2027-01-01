// What CLDR says about the languages and packs of this library, read from the ICU inside Node. Writes evals/language/cldr.json.
// node evals/language/cldr.js "<languages>" "<packs>" > evals/language/cldr.json   (check_cldr.py --command prints the whole line)
const [langs, packs] = process.argv.slice(2).map((x) => x.split(" "));
const MONEY = { SA: "SAR", DE: "EUR", GB: "GBP", US: "USD", ES: "EUR", IR: "IRR", CA: "CAD", FR: "EUR", IL: "ILS", ID: "IDR", IT: "EUR", JP: "JPY", KR: "KRW", TH: "THB", PK: "PKR", VN: "VND", CN: "CNY", TW: "TWD", BR: "BRL", RU: "RUB", PL: "PLN", TR: "TRY", IN: "INR", NL: "EUR" };
const whole = [...Array(200).keys(), 1000, 1003, 1011, 1000000, 2000000];
const letter = { zero: "z", one: "1", two: "2", few: "f", many: "m", other: "o" };
const out = { about: "Read from CLDR by evals/language/cldr.js. Do not edit.", cldr: process.versions.cldr, icu: process.versions.icu, whole_numbers: "0 to 199, 1000, 1003, 1011, 1000000, 2000000", languages: {}, packs: {} };
for (const l of langs) {
  const c = new Intl.PluralRules(l), o = new Intl.PluralRules(l, { type: "ordinal" });
  out.languages[l] = {
    plural: whole.map((n) => letter[c.select(n)]).join(""),
    cardinal: c.resolvedOptions().pluralCategories.slice().sort().join(" "), ordinal: o.resolvedOptions().pluralCategories.slice().sort().join(" "),
    decimal: new Intl.NumberFormat(l).formatToParts(1.5).find((p) => p.type === "decimal").value,
  };
}
const day = new Date(Date.UTC(2026, 11, 21, 14, 30));
for (const l of packs) {
  const n = (v, x = {}) => new Intl.NumberFormat(l, x).format(v), d = (x) => new Intl.DateTimeFormat(l, { timeZone: "UTC", ...x }).format(day);
  out.packs[l] = { number: n(1234567.5), percent: n(0.8, { style: "percent" }), unit: n(21.5, { style: "unit", unit: "kilogram" }), money: n(1250, { style: "currency", currency: MONEY[l.slice(-2)] }), date: d({ dateStyle: "long" }), time: d({ timeStyle: "short" }) };
}
const line = (o) => "{\n" + Object.entries(o).map(([k, v]) => "  " + JSON.stringify(k) + ": " + JSON.stringify(v)).join(",\n") + "\n }";
console.log("{\n" + Object.entries(out).map(([k, v]) => " " + JSON.stringify(k) + ": " + (typeof v === "object" ? line(v) : JSON.stringify(v))).join(",\n") + "\n}");
