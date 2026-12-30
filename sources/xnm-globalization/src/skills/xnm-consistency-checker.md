---
name: xnm-consistency-checker
description: "Find where the same concept, action or state is worded or behaves differently across screens, channels and markets. Use for are we consistent, before a release, or after copy from several teams is merged. Not for one translation against its source (use xnm-translation-qa) building the glossary (use xnm-terminology-manager) or deciding the name of a feature (use xnm-feature-naming)."
user-invocable: false
---

## What to compare

- Group by concept, role, state, version and locale.
- Compare CTA with outcome, warning with setting, phone notification with the product's real state, voice terminology with the visible name.
- Tell an allowed variant from a functional contradiction.
- Do not flag an error only because sentences differ in length or register.
- Check IDs used in several places that need splitting, opposite pairs on/off and lock/unlock, and auto-restore conditions.

## Output

Output the group, compared positions, evidence, valid exceptions, the proposed standard and the list of IDs to fix. Never bulk-replace by keyword.
Output the Consistency table per references/schemas.md. When Python is available, use `qa_check.check_consistency` in `scripts/qa_check.py` for the part where the same source and role have different translations, running each locale separately; meaning and behavior still have to be compared by reading.
- Texts that belong together, across screens and displays: `python scripts/l10n_flow.py review strings.csv translations.csv --project P --out consistency.csv`. Give relations on the sheet Relations where the design does not show them. What differs for a reason (part, display, concept, noted exception) is listed as variation, not as fault.
- A flow is judged by reading it in order: `l10n_flow.py pack` makes the folder for a separate session. Do not ask for equal wording where the meaning is the same.
- `python scripts/l10n_impact.py agree translations.csv strings.csv` finds one text with several translations and one translation for several texts. Different roles may be right; the same role is a conflict.
