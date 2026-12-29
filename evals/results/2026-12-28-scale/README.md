# Large jobs, simulated

Made with `evals/scale/run_scale.py`. **The translator and the checks are a few lines of code: no model was asked. Nothing here says how long, how good or how costly a real translation is.** Measured is what the scripts need for themselves, on two processor cores.

| | 10,000 texts, 10 languages | 20,000 | 50,000 |
| --- | --- | --- | --- |
| Translations | 100,000 | 200,000 | 500,000 |
| Batches | 1,725 | 3,405 | 8,488 |
| Plan the job, s | 6.28 | 12.72 | 44.73 |
| All batches, s | 40.78 | 106.94 | 502.51 |
| Second tries | 1,038 | 2,030 | 5,028 |
| Named as failed after three tries | 0 | 0 | 3 |
| Find what a change reaches, s | 1.22 | 2.4 | 5.8 |
| Translations it reaches | 333 | 335 | 350 |
| Single checks after it | 2,492 | 2,500 | 2,560 |
| Single checks if all were repeated | 800,000 | 1,600,000 | 4,000,000 |
| Read an Android file with all texts, s | 1.39 | 5.72 | 37.06 |
| Write it and compare, s | 5.61 | 16.99 | 89.87 |
| Most memory, MB | 262 | 494 | 1,176 |

Counted in each run: every translation arrives once, after a stop in the middle and with one answer in fifty wrong; finished batches are not given out again; what a change reaches is exactly what was made from the changed parts.

The change: 30 texts, 5 terms, 2 narrower parts. With 20,000 texts in ten languages it reaches 335 of 200,000 translations; 315 of them need another look at the words, the others only at picture and approval.

One run failed first: with 100,000 translations one was wrong three times in a row by chance and stayed open, as it should. The check had expected none. It now counts done and named as failed together, and works the failed ones off on request.

---

© 2026 xuannm. Localization Skills. License CC BY-ND 4.0. Origin ID: udt-d82cbdd0c0c5
