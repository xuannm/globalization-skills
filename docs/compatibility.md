# Compatibility

## Together with other libraries
| Installed | Works |
| --- | --- |
| This library alone | everything described here |
| With Product Design Skills | its skills write and review source texts and hand over a request |
| With HMI Design Skills | it adds facts about the vehicle and judges the result for its field |
| With both | the same, in this order |

No order of installation matters. Results of real installations: [migration](migration.md#what-was-tested).

## Do not install twice
Product Design Skills from before its release 1.0.0 contains twelve of these skills under the same names. Update it to the version that no longer has them before, or together with, installing this library. Both at once give two skills of one name, and nobody can say which one answers.

| Product Design Skills | This library | Do |
| --- | --- | --- |
| before 1.0.0, with `xnm-review` and `xnm-ux-writing` as plugins | not installed | works as before |
| before 1.0.0, with `xnm-review` and `xnm-ux-writing` as plugins | installed | **not supported**: update Product Design Skills |
| 1.0.0 or later | not installed | writing works, translation is not there |
| 1.0.0 or later | installed | as intended |

## Data
- Tables with `EN` and `Term_EN` are still read, as English. A table with a column `FR` is still French.
- One change can show: a call of `qa_check.py` without a language used to mean fr-FR. Now it runs only the checks for all languages and says so. Give the language, or fill the column `Locale`.
- Contracts carry their own number, apart from the version of the library.

## Platforms
| Platform | State |
| --- | --- |
| Claude Code | installation tested by a script |
| Codex | tested by the same script on GitHub |
| Claude and ChatGPT, upload | the archive is checked against the rules, the upload itself was not tried |

---

© 2026 xuannm. Globalization Skills. License CC BY-ND 4.0. Origin ID: udt-d82cbdd0c0c5
