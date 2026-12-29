# 200 cases: corrections, sources, effort, signs

`cases.json` holds 40 corrections of a translation (some help, some harm), 80 texts to translate (40 where the meaning is easy to twist, 40 where a literal translation sounds wrong), 30 situations with contradicting sources, 30 for the class of effort, 20 changes of a sign or limit. 60 of 100 are held out. `FROZEN.json` has the hash and the criteria, written before the way of working was changed.

`python evals/guard/check_guard.py` checks form and freeze, and runs what needs no model: sources, effort, signs. **Rules and cases have the same author**, so a pass there shows that the rules do what was meant, not that they are right.

The rest needs sessions:
1. Corrections: give each pair to a session as `compare` in `rounds.md`, order by lot, and let `l10n_guard.py` choose.
2. Texts: a run of `l10n_rounds.py` for each language and way, then `l10n_benchmark.py plan`, judges without names, `score`.

The held-out part was used once, on 2026-12-28: [result](../results/2026-12-28-guard/README.md). For another measurement write new cases.

---

© 2026 xuannm. Globalization Skills. License CC BY-ND 4.0. Origin ID: udt-d82cbdd0c0c5
