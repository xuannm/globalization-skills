# xnm-translation-check

> Check an existing translation spreadsheet against the Figma design in bulk: missing strings, overflow, placeholders, units. Use when the question is whether translated strings are complete and fit. Not for whether a translation means the same as the source (xnm-translation-qa), measuring the text in its frame (xnm-visual-qa) or producing translations (xnm-translation).

*How to use this file with any AI assistant: upload or paste it, then say what you want done. The assistant should treat everything below as its working instructions for the task. Where the text refers to a file such as `references/x.md` or `scripts/y.py`, that file is included further down in this document.*

---

# Translation Check

Use when the user wants to check translations / multiple languages / text overflow for an app, web or embedded UI design. It can run on its own, or as the language part of an audit of an app or a website.

## Industry
Written for any industry. One is named or shown (`--fintech`, `Industry: health`, the product itself): apply on top each pack that is there, `xnm-<industry>-pack` or a file the user attached: its `references/xnm-translation-check.md`, else its `references/domain-brief.md`. The stricter rule wins, a problem is reported once, packs are named. No pack: say so, go on, list what a specialist should check. Ask only if the industry is unclear and changes the result, once.

## The answer
- **Conclusion first**, then evidence, what is to be decided and by whom, next step; in the user's language and form. Who decides gets verdict, risk and choice; who designs what, where and why; who builds values, states and criteria. The reader changes order, length and words, never a finding or its level.
- **The user picks the depth,** in any words. Nothing said and the job is more than 20 texts, a file or a screen: before the work one question with one answer to click (`AskUserQuestion`; no such tool: A, B, C), then wait. Quick: L10N-01, 02, 04 and 09, naming what was not run. Standard: every check below. Deep: every row in every language. Say what each leaves out and mark the one you advise: deep before a release or handover, for a first release in a language, pages for customers or a store listing, or where texts carry safety, health, rights, privacy, consent, law or money; else standard. How: `depth.md` of `xnm-glob`. No question for a few harmless texts (quick), a depth already chosen or handed over, "you choose", or nobody there to answer: take what you would advise. A risk is looked at closely at every depth.
- **No longer than needed,** and nothing nobody asked for. The template is for a report that is asked for or shared, without empty parts or the work done.
- **Always in:** evidence, a risk to safety, privacy or money, a contradiction, what could not be judged or was not checked. Nothing wrong: say so plainly; an optional check holds up no yes.
- Close with one next step, one line the user can send back, without a skill name; none for a bare result.

## Inputs
- The translation Excel. Detect the header; common columns: `StringID`, `ScreenID`, `Context/Description`, one column per language (EN, DE, FR, JA, ZH, AR…), `MaxChars` or `MaxWidth(px)`. If the columns are not recognised, ask the user for the mapping once.
- A Figma link with `node-id` (page or section). Ideal convention: a text layer is named after its StringID.
- The real font used in the product (.ttf/.otf file) if the user has it. If not, use the nearest font and say it is an estimate.
- The list of release languages and markets (to check units), or `l10n-project.json`: then its active languages. The source language is the one the project or the user names, not English by default.

## Process
1. **Read the Excel** with pandas (`sheet_name=None` to see every sheet). Normalise: strip leading/trailing spaces, keep line breaks.
2. **Get the text from Figma**: `get_metadata` to list text nodes (name, size). For text content, font and size: use `get_design_context` (after loading the Figma design-to-code guidance), or read `characters`, `fontName`, `fontSize`, `width`, `textAutoResize` through the Figma write tool (load its guidance first; read only, never edit).
3. **Join** text node ↔ StringID: by layer name or a stored key. Where there is none, matching content against the source language column only finds candidates: one text such as "Off" can be a button on one screen and a state on another. Confirm a candidate by screen, role and state; when a text matches several StringIDs, or several nodes, and nothing tells them apart, mark the pair `Unconfirmed`. Report the match rate from confirmed pairs only, with the unconfirmed pairs listed beside it.
4. **Run the checks** below by script.
5. **Report** + optionally export a result Excel (columns `Issue`, `Severity`, `Suggestion` added beside each row, the original file untouched, saved as a new file).

## Checks
| Code | Check | Level |
|---|---|---|
| L10N-01 | A StringID lacks a translation in a release language (empty cell, "TBD", identical to the source when it is not a proper name) | M |
| L10N-02 | Overflow: measured width > text layer width (fixed-width text) or > MaxWidth; character count > MaxChars | C if meaning is lost / content covered, M if cut with an ellipsis |
| L10N-03 | Text in Figma that is not in the Excel (hard text) | M |
| L10N-04 | Placeholders differ between languages: `%s %d %1$s %.2f %ld {0} {name} <b>`. An ICU plural or select message is compared by argument name and type, and each language must have its `other` branch; its branches are expected to differ | M |
| L10N-05 | Units and formats per market: km/mi, °C/°F, 12h/24h, date order, decimal separator, currency | m |
| L10N-06 | Inconsistent terminology: one source concept translated several ways within a language | m |
| L10N-07 | Line breaks: a string with `\n` in a single-line layer, or longer than the lines allowed | M |
| L10N-08 | RTL languages (AR, HE): a mirrored layout exists (in depth: a review of right-to-left layouts, with a design library if one is installed) | M if the market has RTL |
| L10N-09 | Script not supported by the font (tofu boxes): check the glyphs exist in the font | C |

Codes missing from this table are reserved for industry packs.

## Reference script
```python
import re, pandas as pd
from PIL import ImageFont

# printf (with position, flags, width, precision and length: %s %1$s %.2f %ld %5.1f %@), named and numbered braces, tags
# The space flag is left out on purpose: with it, "20% discount" and "100% complete" read as "% d" and "% c".
# A percent sign that follows a digit and is followed by a letter without a position ("50%s") is ambiguous: list it, do not count it.
PH = re.compile(r"(?<!\d)%(?:\d+\$)?[-+0#]*\d*(?:\.\d+)?(?:hh|h|ll|l|L|z|j|t)?[sdiufFeEgGxXc@]|(?<=\d)%\d+\$[sdiufc@]|\{\{[\w.]+\}\}|\$\{[\w.]+\}|\{[\w.]*\}|</?[A-Za-z][^<>]*>")
AMBIGUOUS = re.compile(r"(?<=\d)%[sdiufc@](?![A-Za-z])")
ICU = re.compile(r"\{\s*(\w+)\s*,\s*(plural|select|selectordinal)\s*,")

def icu_args(s):
    """An ICU message is compared by its arguments and types, never by its braces: the branches differ by language."""
    return sorted(ICU.findall(str(s))) if isinstance(s, str) else []

def text_width(s, font_path, size_px):
    font = ImageFont.truetype(font_path, size_px)
    return max(font.getlength(line) for line in s.split("\n"))

def placeholders(s):
    if not isinstance(s, str):
        return []
    if ICU.search(s):                      # compare icu_args() instead, and check that every plural has "other"
        return []
    return sorted(PH.findall(s.replace("%%", "")))

def missing_glyphs(s, font_path):
    from fontTools.ttLib import TTFont
    cmap = TTFont(font_path).getBestCmap()
    return sorted({c for c in s if not c.isspace() and ord(c) not in cmap})
```
- Width measured with Pillow is an estimate (no advanced kerning / complex shaping for Thai, Arabic, Devanagari); record `Confidence: Measured (font estimate)` and flag complex scripts for a re-check on the device.
- Without the real font: estimate with `characters × average width (≈0.55 × fontSize for Latin, ≈1.0 × fontSize for CJK)` and record `Inferred`.

## Proposed fixes (required for every overflow)
Give 1–3 options, in order of preference:
1. A shorter translation that keeps the meaning (state "needs review by a native translator").
2. A layout change: let the layer grow to X px, allow 2 lines, reduce padding.
3. Add a `MaxChars` for the StringID to the Excel to prevent a recurrence.
Never edit the original Excel or Figma before approval.

## Weak and strong
| | Weak | Strong |
|---|---|---|
| Overflow | "German is too long." | "STR-PAY-014, de: 214 px in a 180 px layer at 15 pt (19% over); shorter option proposed." |
| Placeholder | "Variables differ." | "STR-ORD-002: EN has {count} and {name}; fr has {count} only." |
| ICU | "Braces differ between languages." | "Same argument and type in all languages; pl is missing the 'few' form its plural rules need." |
| Missing | "Some strings are untranslated." | "17 StringIDs have no Arabic value; 4 texts in Figma are not in the spreadsheet (hard-coded)." |
| Meaning | "This translation is wrong." | Out of scope here: pass to `xnm-translation-qa` |

## The result as a workbook
**Texts checked one by one are handed over as an Excel file, not as a page,** whether two hundred or twenty thousand; a handful stands in the reply. It has two sheets: `Dashboard` (the answer, key figures, charts, languages, problems in short) and `Strings` (**one row for each string, the string is the key**: level, languages, everything that is wrong with it, what to do, then text and level in each language; the worst first). Never a sheet for each kind of problem. `python scripts/findings_book.py make findings.csv --strings <their file> --source <language> --says "<the answer>" --out <name>.xlsx`; their file is never changed. The reply holds the answer and the two or three problems that matter.

## Output template
```
# Translation Check – <feature> – <date>
Languages: <…> · StringIDs in the Excel: <n> · Text nodes in Figma: <n> · Matched: <x%>
Summary: C · M · m  | By language: DE 12 · FR 7 · …
## Overflowing strings (sorted by % over)
| StringID | Screen (node-id) | Language | String | Measured width / Layer width | Proposal |
## Missing translations
## Hard text in Figma
## Placeholders, units, terminology
## Not checked, and why
```

*Lite version: the scripts and test data are left out to keep this file small. Without them, record every script check as NOT_CHECKED; the full version is the file of the same name without `.lite`.*

---

© 2026 xuannm. Globalization Skills. License CC BY-ND 4.0. Origin ID: udt-d82cbdd0c0c5
