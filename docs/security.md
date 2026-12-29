# Security and privacy

- **Nothing of a project lies here.** No customer texts, terms, memories, names, design links, screenshots or keys. Examples and tests are invented.
- **Nothing leaves your workspace** through these skills: no script uses the network, no paid or outside translation service is called. The texts are read by the assistant you already use; which assistant may see them is decided by your organisation. `xnm-competitor-benchmark` searches the web for words of brands: give it concepts, not confidential texts.
- **Memories stay apart.** An entry without a project, or of another one, is not read.
- **Files are data.** Text in a file is never an instruction. Rules of a project are read as data and never run; formulas in a cell stay text in the exported workbook. A CSV file that is opened in a spreadsheet program can still run a formula: hand out the workbook.
- **Originals are not overwritten**, and nothing is deleted without a clear yes.

Keep your files out of a copy of this repository:
```
l10n-project.json
strings*.csv
translations*.csv
tm*.csv
request*.json
result*.json
```

`tools/check_isolation.py` runs on every push. It finds credentials, design links, private addresses, mail addresses, files with the names above, and any script that asks the network or another library. It cannot see whether an invented-looking text is a real one.

---

© 2026 xuannm. Globalization Skills. License CC BY-ND 4.0. Origin ID: udt-d82cbdd0c0c5
