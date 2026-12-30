# Finding skills by name or by need

Read this when somebody asks for the list, a search, examples, setup or status, not for a task.

## The requests
Handle explicit discovery requests before normal task routing. Accept plain text, a leading dollar sign or slash, and a host-selected plugin mention when available. The canonical entry is `xnm-glob`; its earlier name `xnm-loc` means the same, with every word after it. These are conversational commands, not a guarantee of native autocomplete.

- Bare entry or help: show **XNM Globalization**, the canonical entry, the existing short menu with representative exact skill IDs, and examples of list and find.
- `xnm-glob list`: enumerate this library's catalogue by purpose with exact IDs and short descriptions. Consult the Who does what table and references/menu.md and visible skill metadata. Distinguish catalogue entries from verified available skills; disclose incomplete visibility.
- `xnm-glob find <query>`: match intent and synonyms in the user's language (including Vietnamese and English); suggest up to five relevant skills with exact IDs, reasons and example prompts. Never invent IDs or execute a skill merely because it was suggested.
- `xnm-glob examples`: show practical prompts. `xnm-glob setup`: point to verified project setup or template resources; never invent files.
- `xnm-glob status`: report only verified plugin identity, version and available skills; mark unknowns explicitly. Do not infer activation from a catalogue.
- On ChatGPT, search for XNM using the host plugin picker if supported; on Claude, Claude Code, Codex, Cursor or other skill hosts, use their available plugin or skill picker. Plain-language requests such as "Use XNM Globalization to find skills for my task" are the portable fallback. Do not claim host-specific syntax works unless verified.
