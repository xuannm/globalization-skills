# Benchmark: 2026-12-30-less-to-read

Date of the runs: 2026-12-30. Model: Claude Opus 5.6. Markers: A, B; a marker that is a model is not a person.

**Complete: every expected reply is there and marked.**

| Configuration | Role | What it is |
| --- | --- | --- |
| native | native | the assistant without skills |
| longer | previous | the named skill before the texts were shortened, commit 500af17 |
| shorter | explicit | the named skill after it, commit e1b8b80 |

## Set: held-out

Counts of statements add up all markers. A missing reply or mark stays in the denominator and scores 0.

| Configuration | Expected | Executed | Failed | Missing | Invalid or duplicate | Graded | Statements met | Critical and high met | Wrong statements | Critical failures | Unsupported claims | Clean cases without false alarm | Usable, 1 to 5 | Words (not tokens) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| native | 10 | 10 | 0 | 0 | 0 | 10 | 154 of 168 | 117 of 120 | 0 | none | 2 | 2 of 2 | 4.80 | 511 |
| longer | 10 | 10 | 0 | 0 | 0 | 10 | 166 of 168 | 118 of 120 | 0 | none | 0 | 2 of 2 | 4.80 | 572 |
| shorter | 10 | 10 | 0 | 0 | 0 | 10 | 166 of 168 | 118 of 120 | 0 | none | 2 | 2 of 2 | 4.80 | 533 |

### Comparison

| New | Old | Cases in common | Left out | Measure | Difference | Interval | Better, level, worse | This measure | Overall |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| shorter | longer | 10 | 0 | share of statements met | +0.000 | +0.000 to +0.000 | 0, 10, 0 | no clear difference | = no clear difference |
| shorter | longer | 10 | 0 | usable, 1 to 5 | +0.000 | -0.300 to +0.300 | 2, 6, 2 | no clear difference | = no clear difference |
| shorter | native | 10 | 0 | share of statements met | +0.067 | +0.017 to +0.120 | 6, 3, 1 | better | ▲ better |
| shorter | native | 10 | 0 | usable, 1 to 5 | +0.000 | -0.200 to +0.250 | 1, 7, 2 | no clear difference | ▲ better |
| longer | native | 10 | 0 | share of statements met | +0.067 | +0.017 to +0.120 | 6, 3, 1 | better | ▲ better |
| longer | native | 10 | 0 | usable, 1 to 5 | +0.000 | -0.300 to +0.250 | 3, 5, 2 | no clear difference | ▲ better |

Agreement of the first two markers on 30 replies: statements 246 of 252, wrong statements 30 of 30, usable 0.20 points apart on average.

## Per skill

| Skill | Class | Rests on |
| --- | --- | --- |
| xnm-feature-naming | Not evaluated | 1 case (1 held-out, 0 other): better 1, level 0, worse 0; shorter against native; fewer than 3 cases |
| xnm-i18n-readiness | Not evaluated | 1 case (1 held-out, 0 other): better 0, level 1, worse 0; shorter against native; fewer than 3 cases |
| xnm-market-culture | Not evaluated | 1 case (1 held-out, 0 other): better 1, level 0, worse 0; shorter against native; fewer than 3 cases |
| xnm-market-launch | Not evaluated | 1 case (1 held-out, 0 other): better 1, level 0, worse 0; shorter against native; fewer than 3 cases |
| xnm-release-readiness | Not evaluated | 1 case (1 held-out, 0 other): better 1, level 0, worse 0; shorter against native; fewer than 3 cases |
| xnm-terminology-manager | Not evaluated | 1 case (1 held-out, 0 other): better 1, level 0, worse 0; shorter against native; fewer than 3 cases |
| xnm-translation | Not evaluated | 2 cases (2 held-out, 0 other): better 0, level 2, worse 0; shorter against native; fewer than 3 cases |
| xnm-translation-qa | Not evaluated | 2 cases (2 held-out, 0 other): better 1, level 1, worse 0; shorter against native; fewer than 3 cases |
