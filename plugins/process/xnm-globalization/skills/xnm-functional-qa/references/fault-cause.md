# From what was seen to who repairs it

A tester sees a sign, not a cause. English in a German page can come from the file, the settings, the build, the service or the code, and it looks the same each time. A fault sent to the wrong person comes back after days with "works here". So three things are written down apart:

| | Column | Says | Filled in |
|---|---|---|---|
| **Sign** | `Seen` | what stood there, where, in which build, language, region and device | always, at once |
| **Cause** | `Cause_Kind`, `Cause_State`, `Cause_Shown_By` | which link is broken, how sure that is, what shows it | as far as somebody has looked |
| **Repair** | `Goes_To` | who changes something | only for a confirmed cause; until then `triage` |

**A fault is never held back for its cause.** It is reported the moment it is seen, with its severity; severity depends on the task and not on the cause. `triage` is the person who divides the faults of this project. Nobody named: ask who it is.

## How sure
| `Cause_State` | Holds when |
|---|---|
| `CONFIRMED` | The broken link itself was seen, for **this** text and **this** build (the line in the file, the content of the package, the answer of the service, a log), and it explains all that was seen. Best proof: only this one thing was changed and the sign was gone |
| `SUSPECTED` | Signs point there, or the other links are ruled out, but nobody has seen the broken one. Name the next look and who can do it |
| `UNKNOWN` | Nothing points anywhere yet. A right and complete answer |

What ruled out the others is no proof of the one left. "It is always the cache" is a memory, not a sign. [Zeller] puts it so: a cause is shown only when it was changed and the failure no longer came.

## Narrow it before opening a file
Costs a minute, needs no code. **First write down and picture the state as it is:** a new installation or an emptied cache can wipe out the only trace.

| What the tester tries | If so, look first at |
|---|---|
| Only this text, its neighbours are right | file and key (link 1) |
| A whole screen or feature | the part of the build with its texts (2), or the service that fills it (4) |
| Everything, in this language only | build (2), then language in effect (3) |
| `de-DE` right, `de-AT` wrong | fallback (3) |
| Right after closing and opening again | the screen is not drawn anew after the change (5) |
| Right after a new installation or with an emptied store | old texts kept on the device or in between (5) |
| Right in the test build, wrong from the store | packing (2) |
| Wrong only with a connection, or first right and then changing | service (4) |
| Still English in a pseudo language, in which all texts of the files look odd | text in the code, or from a service (1, 4) |

These say where to look first. They prove nothing.

## The links, cheapest first
Go down until a broken link is **seen**, then stop. A link nobody here can look at is "not looked at", never "good": pass the question on and go no further than `SUSPECTED`.

| Link | Look at | Who can | Broken when | `Cause_Kind` | Usual `Goes_To` |
|---|---|---|---|---|---|
| 0 Sign | Do it twice. Build number, device, system, language and region of system **and** app, connection | tester | does not come again: keep it, `UNKNOWN`, with how often | | `triage` |
| 1 Key and file | Which key does this place ask for (build that shows keys, developer, context table)? What stands under it in the file **as it was for this build**, not today's? | who keeps the files; the key often a developer | no line, empty, or still the source text | `translation` | `translation` |
| | | | place asks for another or a renamed key | `key` | `code` |
| | | | there is no key, the words stand in the code | `hard-coded` | `code` |
| 2 Build | Is the file in the package that was tested, with this line? Compare version or date | who builds; a tester who can open the package | file or language missing, or older than the translation | `build` | `build` |
| 3 Language in effect | Which language did the app take, from where (choice, account, system), and which chain of fallback follows? | tester by changing one setting; developer by log | language not switched on, wrong tag (`zh-TW`, `zh-Hant`), wrong chain | `configuration` | `configuration` |
| 4 Service | What came back for this request, and which language was asked for? | backend, or a tester who can read the traffic | right language asked for, wrong words came | `service` | `service` |
| | | | the entry has no text in this language in the content system | `content` | `content` |
| | | | the app asked for no language or the wrong one | `loading` | `code` |
| 5 Load and choose | Which file, which version, which entry did the running app take? | developer | old copy kept, or a language pack not renewed | `cache` | `code`, or `service` if the copy lies there |
| | | | loaded too late, not drawn anew, wrong form chosen | `loading` | `code` |

A text that is known to come from a service starts at link 4. For faults that are no wrong text (comma refused, wrong order, page not mirrored) the same holds, shorter: is the setting right, is the value from the service right, then `logic`, repaired in `code`. Missing letters: is the font in the build (2)? A layout that was drawn wrong is `design`. A date typed into the source text is `content`.

`Goes_To` is a proposal by the usual division of work. Where a team divides otherwise, its division holds.

## Traps
- **The file is right today.** The translation came after the build was made. Compare with the state of the build, or the developer hears of a fault that is none.
- **Android, a language chosen in the app:** a store installs by default only the languages of the device. An app with its own choice of language has to switch this off or load languages on demand. [Android-split] A package installed by hand can therefore be right while the one from the store is wrong: test the one from the store.
- **iOS** goes through the languages of the person and takes the first one that has a folder in the app; if none has, the development language set in the app. [Apple] English can so be the second wish of the person and no fault: write down the whole list.
- **Fallback did its work.** English for a text that is missing is what was agreed on. The fault is the missing text, not the fallback.
- **Two broken links.** After the repair the case is run again; is the sign still there, the first cause stays and the search goes on below it.
- **One cause, many signs.** Twelve English texts on one screen are one cause if one missing file explains them all. Look at two or three before saying so.

## What the report says
- Confirmed: "FQ-de-DE-07: 'Pay now' in English in Payment, build 2.0.14 from the store. Cause: build. `pay.now` has its German text in the file of 2.0.14; the package holds no `de` (listing of the package, picture 4). Goes to: build."
- Suspected: "… Cause: suspected cache, right after a new installation. Next look: version of the language pack on the device, by the app developer. Goes to: triage."
- Not known: "… Cause: not known. File looked at, the German text is there; package, language in effect and service not looked at. Goes to: triage."

| Weak | Strong |
|---|---|
| "German is in the file, so it is a code bug" | "German is in the file. That rules out the translation and nothing else: `UNKNOWN`, next look: the package" |
| "Probably cache" as `CONFIRMED` | `SUSPECTED`, with the look that would show it |
| Waits three days for the cause | reported today to `triage`, cause added when somebody has seen it |

## Sources
Read December 2026. [Zeller] Causes and Effects in Computer Programs, https://arxiv.org/pdf/cs/0309047 · [Android-split] https://developer.android.com/guide/app-bundle/configure-base · [Apple] https://developer.apple.com/library/archive/qa/qa1828/_index.html. The order of the links, the table of first looks and the usual owners are practice of this library, without a source of their own.
