# Moving over

## From Localization to Globalization
The plugin `xnm-localization` is now called `xnm-globalization`. It holds everything the old one held and four new skills.

| Stays the same | Changes |
| --- | --- |
| names of all other skills | the start `xnm-loc` is now `xnm-glob`. In Claude Code `/xnm-loc` still leads there; elsewhere the skill knows its earlier name, but a list shows only the new one |
| your files, their columns and statuses, the contracts | name of the plugin, and so the long form of a call: `/xnm-globalization:xnm-glob` |
| | name of the marketplace: `globalization-skills`, earlier `localization-skills` |
| | version numbers start again at 1.0.0, so 1.0.0 is newer than 1.x and 2.0.0 of the old address |
| | the market overview moved from `xnm-i18n-readiness` to `xnm-market-launch` |
| | address of the repository: `xuannm/globalization-skills`. The old address, `xuannm/localization-skills`, no longer works; folders `sources/`, `plugins/` and `bundles/` |

- **Claude Code and Codex:** remove the marketplace and add it again from the new address, with the lines below. An update alone does not reach it.
- **Uploaded archives:** remove the old archive, then upload `xnm-globalization`. Both side by side give two skills of the same name.

```
/plugin marketplace remove localization-skills
/plugin marketplace add xuannm/globalization-skills
/plugin install xnm-globalization@globalization-skills
```
```
codex plugin remove xnm-localization@localization-skills
codex plugin marketplace remove localization-skills
codex plugin marketplace add xuannm/globalization-skills
codex plugin add xnm-globalization@globalization-skills
```

## From 1.0.0 to 1.0.1
In 1.0.0 the marketplace still had the name `localization-skills`. It is now `globalization-skills`, like the repository. Plugin, skills and your files are the same. An installed copy is tied to the old name, so remove the marketplace and add it again once.

```
/plugin marketplace remove localization-skills
/plugin marketplace add xuannm/globalization-skills
/plugin install xnm-globalization@globalization-skills
```
```
codex plugin remove xnm-globalization@localization-skills
codex plugin marketplace remove localization-skills
codex plugin marketplace add xuannm/globalization-skills
codex plugin add xnm-globalization@globalization-skills
```

- **Claude app:** remove the old marketplace on the page **Plugins**, add `https://github.com/xuannm/globalization-skills` again and install the plugin.
- **Uploaded archives:** nothing has to be removed; upload the new archive in place of the old one.

## From Product Design Skills

Before its release 1.0.0, Product Design Skills held the skills for localization. They now live here.

### For users
1. Update Product Design Skills to the version without them.
2. Install this library: [Getting started](../README.md#getting-started).
3. Go on with your files. Names of skills, tables and statuses are the same.

```
/plugin marketplace update product-design-skills
/plugin update xnm-ux-writing@product-design-skills
/plugin update xnm-review@product-design-skills
/plugin marketplace add xuannm/globalization-skills
/plugin install xnm-globalization@globalization-skills
```

Uploaded archives: replace the old one of `xnm-ux-writing` and of `xnm-review`, then upload `xnm-globalization`. An old and a new archive side by side give two skills of the same name; remove the old one. If you installed the old library and never translate, you need nothing from here.

## What moved
| Skill | Before | Now |
| --- | --- | --- |
| `xnm-translation`, `xnm-translation-qa`, `xnm-terminology-manager`, `xnm-context-builder`, `xnm-project-navigator`, `xnm-consistency-checker`, `xnm-change-detection`, `xnm-visual-qa`, `xnm-competitor-benchmark`, `xnm-pipeline-eval`, `xnm-release-readiness` | `xnm-ux-writing` | `xnm-globalization` |
| `xnm-translation-check` | `xnm-review` | `xnm-globalization` |
| command `xnm-check-translations` | `xnm-review` | `xnm-globalization` |
| `xnm-localization-project` | none | `xnm-globalization`, new |

`xnm-ux-writing`, `xnm-writing-review` and `xnm-figma-english-editor` stay in Product Design Skills: they write and polish source texts.

## What behaves differently
- No language is assumed: neither English as source nor French as target.
- New files name the source `Source_Text` with `Source_Locale`. Files with `EN` are still read.
- Everything else is as before; the check script gives the same marks on all 170 stored texts.

## Where it came from
The texts and scripts were taken from Product Design Skills, as they stood in a private repository before this one.

Only named folders were copied: twelve skills, their references, scripts and invented test sets. The history of the other library was not imported and stays there.

## Evidence
Older measurements stay in Product Design Skills under `evals/results/`, unchanged: `2026-12-27-seeded-translations`, `2026-12-27-seeded-translations-vi`, `2026-12-27-seeded-consistency`. They were made with the skills as they were at that time.

## What was tested
The seven combinations of the three libraries, and the update of an older one, are installed by a script in HMI Design Skills (`tools/install_matrix.py`), because that library is the only one that may know both others. This library's own test (`tools/install_test.py`) installs it alone.

## Going back
Nothing here has to be undone for the others to work: each library is taken back by itself.
1. Uninstall `xnm-globalization`.
2. In Product Design Skills, revert the merge that removed the skills, or install the archives you had before.
3. Project files stay readable for the old skills if the tables have a column `EN`: rename `Source_Text`, when the source is English. A file with another source language cannot be used there.

---

© 2026 xuannm. Globalization Skills. License CC BY-ND 4.0. Origin ID: udt-d82cbdd0c0c5
