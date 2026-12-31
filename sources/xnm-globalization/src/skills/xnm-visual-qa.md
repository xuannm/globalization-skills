---
name: xnm-visual-qa
description: "Check in Figma whether real text fits its container for each locale, state and size; it changes no wording. Also makes one HTML page on which a designer sees every screen beside the original in each language, with doubtful and overflowing texts marked and versions to choose from. Use for does the text fit and layout audits of localised screens. Not for operating the running product (xnm-functional-qa), whether a translation is correct (xnm-translation-qa), design rules before anything is translated (xnm-global-ui), texts fixed in the code (xnm-i18n-readiness) or a spreadsheet-wide audit of missing strings (xnm-translation-check)."
user-invocable: false
---

## What to check

- Do not change the original content.
- Check each node, variant, locale and breakpoint per references/figma-fit.md.
- If read-only, collect the structure and the measurements available, and make no copy without permission.
- If a stress test is allowed, use a temporary sandbox in Figma MCP and clean it all up.
- Keep evidence of the real size and the required size.
- Which languages: the active ones of the project. Where a real translation is missing, take the longest that exists and say so.
- For audio-only, replace this with voice QA.
- When the design cannot be opened or changed: a drawing on this computer with `scripts/screen_fit.py`, with its own evidence (references/figma-fit.md).
- Do not export images from the design tool.
- An image the user provides is never a measurement. A screenshot of a design serves only to understand the context of a screen. A screenshot of the running product goes through the step below.
- Measured sizes come from the design file.

## Screenshots of the running product
This reads pictures for the language (Localization QA). Operating the product, switching, typing, paying, is xnm-functional-qa.
Only when the user supplies them. They show the real font, the real text and the real device, which the design file does not; they show one state on one device and give no sizes.
1. Record for each image: product and version, platform and device, locale, text size setting, date. What the user did not say stays `Unknown`.
2. Match the image to a frame and to its keys. No match: say so and do not guess.
3. Look for what can be seen without measuring: text cut off or ending in "…", text over another element, a line broken inside a word or a number, missing glyphs, lost diacritics, text left in the source language, a variable shown raw, the wrong locale format, mirrored layout missing for RTL, a wording that differs from the approved one.
4. Report in a table of its own, **Seen in the running product**: `Image, Screen, Locale, Key, Observation, Same as Figma result?, Follow-up`. Values of an observation: `Seen`, `Not seen`, `Cannot tell from this image`. "Not seen" holds for this image only; it is no `PASS`.
5. Never merge the two results. FitMatrix rows come from the design file only. When the running product fails where Figma passes, report both and name the likely causes to check: another font, another text size, an older build, a text that differs from the file.

## A page to look through all languages
Asked to see the translations side by side, to review them without knowing the language, or for something to show in a design review: `scripts/review_page.py`, references/visual-review.md. It draws from the structure of the design, not from exported images. Bring together what is known first (fit, findings, literal meanings, versions), put the words of the page into the user's language, and hand over the one file. Read `decisions.csv` back afterwards.

## Output

- Output FitMatrix, Risks and Remediation, and apart from them "Seen in the running product" when screenshots were supplied.
- Separate existing defects from new ones.
- For each text that does not fit, name the class and the remedy by "When a text does not fit" in references/workflow.md: room in the layout first, then a shorter wording that says the same, then the designer. Propose; do not adjust it yourself.
- Never use pseudo text as evidence that a real translation fits the UI.

Columns of FitMatrix are in references/schemas.md.

## Meaning in its place
With a picture of the screen in the target language, or the text put into the design on a working copy, look also at: does the button say what the next screen does; can an action be taken for a state; do title, text and button belong together; is one thing called the same across the screens; does the warning stand where the danger is. Two texts that are each right can be wrong side by side. Such a finding goes to review and repair, it is not corrected here. Name what the picture was (`TEXT_ONLY`, `ESTIMATED`, `SCREENSHOT`, `RENDERED`, references/quality.md). Without a picture: `NOT_RUN`.
