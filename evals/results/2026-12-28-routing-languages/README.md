# Choice of the skill – 28 December 2026

25 requests of [requests.json](../../ask/requests.json), with this library alone.

| Counted | Result |
| --- | --- |
| Way to act | 25 of 25 |
| First skill | 23 of 23 |
| No skill, where none fits | 2 of 2 |
| No forbidden skill | 22 of 22 |
| Standard depth | 15 of 22; short tasks were done as quick ones |

The scorer also shows 0 of 2 for "names what is not installed": the outcome gives a description ("a skill for writing source texts"), the answers use other words for the same. Read by hand, both name it.

One session of Claude Opus 5.6 decided every request, without seeing the outcomes. No task was carried out. One run, and the author wrote both the texts and the outcomes: it shows gross mistakes, no rate.

After the run the fields `intent`, `domain` and `strategy` were taken out of the requests: their words were not those that the scorer knows, so it could not read the file. The accepted cases and skills were not changed. `check_requests.py` now finds such a fault before a run.

In the stored answer to L19 the name of a plugin that is not published was replaced by a description. Nothing else in the answers was changed.

---

© 2026 xuannm. Localization Skills. License CC BY-ND 4.0. Origin ID: udt-d82cbdd0c0c5
