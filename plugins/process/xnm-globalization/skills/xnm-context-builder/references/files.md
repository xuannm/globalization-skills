# What the files of this skill hold

Look up the line you need.

## Documents
- `references/contract.md`: the shared data contract: sources, records and IDs, batches, files, statuses, images, industry packs. Read before the first project file.
- `references/workflow.md`: choosing a skill, the order of a translation project, the Figma and Excel handover, how to present a reply, pages of a drawn report. Read when several skills, roles or files work together, or to find the step.
- `references/menu.md`: the list of functions with example prompts. Read when asked how to use this.
- `references/evidence.md`: error severity, risk level of a string, the status table, rules when there is no human reviewer.
- `references/schemas.md`: column names of every table. Search it for the table in hand; do not read it whole.
- `references/channels.md`: rules by channel (device display, mobile, web, voice) and the checks against real conditions.
- `references/rounds.md`: a batch in separate sessions led by a script: who sees what, how to start them, the record of the context.
- `references/source-check.md`: the wording of the source before translation: two readings, missing facts, what is asked and what is only noted.
- `references/context-sufficiency.md`: when a missing screen, specification or answer holds a text back, and when not: compare the words under both readings, what counts as proof, a sample to keep it honest. Read before setting HOLD or asking.

## Scripts
- `scripts/context_sufficiency.py` tells whether what is missing about a text can change its translation, and lifts the holds that change nothing.
- `scripts/context_check.py` audits the Context table before translation.
- `scripts/source_check.py` lists source texts that can be read in two ways, and puts the answers into the context.
- `scripts/l10n_evidence.py` says which source settles which question, lists contradictions, and keeps back only the texts they concern.
- `scripts/figma_context.py` reads place, part, neighbours, way on and room of each text from exported design data.
- `scripts/figma_context.js` fetches that data in the design tool; it changes nothing.

---

© 2026 xuannm. Globalization Skills. License CC BY-ND 4.0. Origin ID: udt-d82cbdd0c0c5
