# Finding skills by name or by need

Read this when somebody asks for the list, a search, examples, setup or status, not for a task.

## The requests
Handle explicit discovery requests before normal task routing. Accept plain text, a leading dollar sign or slash, and a host-selected plugin mention when available. The canonical entry is `xnm-glob`. These are conversational commands, not a guarantee of native autocomplete.

- Bare entry or help: show **XNM Globalization**, the canonical entry, the existing short menu with representative exact skill IDs, and examples of list and find.
- `xnm-glob list`: enumerate this library's catalogue by purpose with exact IDs and short descriptions. Consult the Who does what table and references/menu.md and visible skill metadata. Distinguish catalogue entries from verified available skills; disclose incomplete visibility.
- `xnm-glob find <query>`: match intent and synonyms in the user's language (including Vietnamese and English); suggest up to five relevant skills with exact IDs, reasons and example prompts. Never invent IDs or execute a skill merely because it was suggested.
- `xnm-glob examples`: show practical prompts. `xnm-glob setup`: point to verified project setup or template resources; never invent files.
- `xnm-glob status`: report only verified plugin identity, version and available skills; mark unknowns explicitly. Do not infer activation from a catalogue.
- On ChatGPT, search for XNM using the host plugin picker if supported; on Claude, Claude Code, Codex, Cursor or other skill hosts, use their available plugin or skill picker. Plain-language requests such as "Use XNM Globalization to find skills for my task" are the portable fallback. Do not claim host-specific syntax works unless verified.

## Help with a form
For `help` after this entry or one of its commands, and whenever a command is called with a part of its "Needs" missing:
1. Only for `help`: two or three lines in the user's language: what it gives, when to take it, one example to send. For the entry: the short menu.
2. **A form with one field for each part under "Needs" that is missing,** with `AskUserQuestion`, in the first reply, all in one round and before the skill the command names is loaded (a form that stands on a skill page is read first), named as they stand there. What the request, its files or the conversation already hold is not asked again: two of three given, one field. A text field for a link (the design file, a document, a page) or a sentence; choices to click for what has a few answers. Each field says what goes in; a part with * under "Needs" is one the command cannot do without: its field is marked as required, the others may stay empty. Links go into the field; files are attached in the chat: say so once.
3. **Nothing typed after the command:** the same form at once, without the lines of point 1. Nothing missing: no form, begin. A command with a form of its own, such as a review, puts these fields into that form instead of showing two. "You choose" or "no questions": begin, and say what was assumed.
4. The answer comes back: begin the command with it, without a second form for the same things. Closed, or the marked field left empty: say in a line what is missing, and stop.

**For those who do not like to type,** every field can be answered with a click:
- Two or three suggestions of your own in each field, the likeliest first and marked, with half a line why. Take them from this conversation, the files and links in it, the project, the card of a topic, the present month; otherwise from what is usual for such a product. A suggestion is a guess and looks like one: no invented link, name, date or number.
- For a link or a file: one that was already seen here, "I attach it in the chat", or "begin without it", with what the result then cannot say.
- The last choice is "You choose": take the first suggestion, say it in the answer, go on. Free typing stays possible in each field.
- All clicked and nothing typed must be enough to begin, except where only the user has the material.

**Where the app shows no boxes** (ChatGPT, Codex and others), the same in text: each part numbered, its suggestions as A, B, C, the likeliest first, and "answer like 1A 2C, or write". Where commands do not exist, a job named in plain words is treated as its command would be: what it needs is asked in this way.
