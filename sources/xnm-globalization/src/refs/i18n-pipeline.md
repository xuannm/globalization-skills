# Checks with every change, and running it

The commands of `i18n_check.py` and the exit codes below were run on 2026-12-30. The workflow file is an example to be fitted, it has not run in your project. [P] is practice.

**Contents:** What stops a change, and what only speaks · Old code: nothing new, then less · GitHub Actions · Beside it, the tools of the platform · In the running product · The way of a text · Rule for "on" · After the release · Who · Order for a team that starts today

## What stops a change, and what only speaks
| Stop | Say | Only watch |
|---|---|---|
| broken text file, wrong variables (also in one branch only), missing plural form, for languages that are **on**; a key the code asks for and the source file lacks | new text in the code, sentence from pieces, left and right, sorting, cutting | share translated for each language, age of open texts |

A gate that is wrong too often is switched off. Start with the left column, move a code from "say" to "stop" when two weeks brought no false alarm. [P]

**A missing translation does not stop the change of a developer** (translators come later); it stops the **release** of that language. [P]

## Old code: nothing new, then less
```sh
# once: what is there today is written down
python tools/i18n_check.py code src/ --baseline i18n-baseline.json --write
# with every change: only new signs count
python tools/i18n_check.py code src/ --baseline i18n-baseline.json --report github --block I18-01,I18-02,I18-03
```
- The file knows a sign by its code, file and the text of the line: lines added above change nothing, a changed line has to be right.
- A person reads the file before it is committed. It gets smaller only: writing it anew to make a change pass is a decision for the review, not for the author.
- A line that is right as it is: `// i18n-ok: name of the product`. The reason stands there; the script counts these lines.
- Every changed screen is repaired whole. Nobody gets a month for "i18n of the old code". [P]

## GitHub Actions
```yaml
name: i18n
on: pull_request
permissions:
  contents: read
jobs:
  i18n:
    runs-on: ubuntu-latest
    timeout-minutes: 5
    steps:
      - uses: actions/checkout@v4            # fix to a commit in your project
      - uses: actions/setup-python@v5
        with: { python-version: "3.12" }
      - name: Text files, languages that are on
        run: |
          status=0
          for l in de pl ar; do
            python tools/i18n_check.py texts lang/en.json "lang/$l.json" --locale "$l" --block I18-07,I18-10,I18-16 --report github || status=1
          done
          exit $status
      - name: New signs in the code
        if: always()
        run: python tools/i18n_check.py code src/ --baseline i18n-baseline.json --block I18-01,I18-02,I18-03 --report github
      - name: Keys of the code against the file
        if: always()
        run: python tools/i18n_check.py keys src/ lang/en.json --report github
      - name: Built pages
        if: always() && hashFiles('dist/**/*.html') != ''
        run: python tools/i18n_check.py pages dist/ --base https://example.com --report github
```
What may be right in a language (a choice it does not need, `one` without its number) is shown and never stops the run. The script needs `qa_check.py` and `l10n_signs.py` beside it and nothing else but Python: copy the three files unchanged, with their notice, to `tools/`. Any other system: exit code 0 nothing that blocks, 1 found, 2 wrong call; `--report json` for a report of your own.

## Beside it, the tools of the platform
They know the syntax, the script knows only patterns. Where both see the same, keep the platform's one.

| Platform | Command or rule |
|---|---|
| Web | `formatjs extract` leaves no change, `formatjs verify`; ESLint rule against text in JSX; types for the keys |
| Android | `./gradlew lint` with `HardcodedText`, `MissingTranslation`, `MissingQuantity`, `StringFormatMatches`, `RtlHardcoded` |
| Apple | `xcodebuild -exportLocalizations` for each language, then count what is `new` or `needs_review` in the `.xcstrings` |
| Flutter | `flutter gen-l10n`, then `untranslated.json` holds nothing for languages that are on |
| Qt | `lupdate` leaves no change, `lrelease -fail-on-unfinished` |
| gettext | `msgfmt --check` |

## In the running product
1. **Pseudo language** in every test build: `i18n_check.py pseudo en.json --out en-XA.json`, a second with `--rtl`. Text without brackets is fixed in the code; a missing last bracket is cut.
2. **Pictures** of the ten most important screens in: pseudo, the longest language, one from right to left, one in Chinese, Japanese or Thai; smallest window, largest text. A change in the picture is shown in the review. [P]
3. **One test by behaviour:** change the language in the middle of a form; page, input and position stay; a missing text gives the source text and a report; a wrong `Accept-Language` gives the default.
4. A test that looks for an element by its English words breaks in every other language: use role with key, or a test id. [P]
5. A person who speaks the language uses the main path once before a language goes on. No script replaces that.

## The way of a text
| Step | Who | Done when |
|---|---|---|
| New text with note and limit | developer or designer, in the same change as the screen | review sees text, note, picture |
| Source text checked | writer | before it goes to translators: a later correction costs every language again |
| Sent | automatic at merge to the main branch, only new and changed ones | [P] |
| Translated and checked | `xnm-translation`, `xnm-translation-qa` | status in the file |
| Back | pull request, one for each delivery, the same checks run on it | merged by the developers, never pushed past them |
| Language on | product owner | rule below |

Two weeks before a release: no new source texts (string freeze); an exception names who pays for the languages. With releases every day instead: behind a switch until the languages that are on have the text. [P]

## Rule for "on"
All must hold, for each language: no missing text on the main paths · no blocking code · texts of the highest risk seen by a person who knows language and subject · formats, direction and fonts looked at in the running product · mail, push, store listing, help and support are decided. What is left before the **market** opens: `xnm-market-launch`.

## After the release
- Report each fallback: key, language, version; no user data. An alarm on a new key, a list for the rest.
- Four numbers, by language: missing texts on main paths · days from merge to translated · texts corrected after release · signs left in the baseline. More are not read. [P]
- Compare tasks finished by language, not only complaints: people seldom report a bad translation, they leave. [P]
- Every fault gets a cause (code, source text, translation, layout, data). The same cause three times becomes a check. [P]
- An update of ICU, Node, browser, Java or the time zones changes formats: read the change of the pictures, do not pin the letters in tests.

## Who
One person owns the whole chain and may say no to a release; each team owns its signs. Without an owner the baseline grows. [P]

## Order for a team that starts today
Week 1: baseline, the text gate, pseudo language in the test build. Week 2: one screen repaired as a model, notes required, list of languages in one file. Then: platform lint, pictures, delivery by pull request. Last: first language on, with the rule above. [P]
