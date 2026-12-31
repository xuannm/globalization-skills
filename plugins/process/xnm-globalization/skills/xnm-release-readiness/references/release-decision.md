# From faults to a decision: two judgements, kept apart

| | Translation severity | Product risk |
|---|---|---|
| Asks | How far is this text from what it should say? | What happens to people and to the business if something is wrong **here**? |
| Looks at | the words, beside source and context | the place: what is done there, how many, can it be undone |
| Judged by | who checks the language | the owner of the product, with safety, law or support where it touches them |
| Values | Critical, Major, Minor, Preference | HIGH, MEDIUM, LOW |
| Is there without the other | yes: a turned sentence on a page about the company | yes: a payment nobody has tested, with perfect words |

Calling a fault Critical because the page is important, or a page harmless because the mistake is small, loses one of the two. A turned negation is Critical on the help page and in the warning. A missing comma is Minor in both. What differs is what follows from it.

`Severity` is the word of the reviewer. A quality model may count a kind of fault as more (`Counted_Severity`, xnm-translation-qa). That never makes a STOP: where it would weigh heavier than the reviewer's word, the outcome is DECIDE until a person has settled the severity.

The care level of a string (`Risk` 1, 2, 3 in the context) says how carefully a text is made and checked. It is a good first guess for the product risk and no decision about it.

## Product risk of a place
A place is a feature, a screen or, where one text stands out, that text.
| | HIGH | MEDIUM | LOW |
|---|---|---|---|
| If it goes wrong | harm to health, money, rights or data; a main task cannot be done | trouble, a call to support, a detour | nobody acts on it |
| Can it be undone | no, or only with help | yes, with effort | nothing to undo |
| Who meets it | read together with the two above: many people raise MEDIUM to HIGH, few people never lower a HIGH | | |

One line with the consequence stands behind every value, and a name. What nobody has decided counts as at least MEDIUM: silence is no permission.

## The table
| Severity | Product risk HIGH | MEDIUM | LOW |
|---|---|---|---|
| **Critical** | STOP | STOP | DECIDE |
| **Major** | STOP | DECIDE | FIX_LATER |
| **Minor** | FIX_LATER, first | FIX_LATER | FIX_LATER |
| **Preference** | NOTE | NOTE | NOTE |

- **STOP:** repair and check again, switch the language or the function off for this release, or let the owner decide the risk anew with a reason. A signature under a STOP lifts nothing.
- **DECIDE:** a named person accepts it with a reason and a date by which it is repaired, or it is repaired. Then it says ACCEPTED.
- **FIX_LATER:** goes out, stands in the list of the next version.
- The table is a start. A project may make it stricter; making it milder is a decision with a name.

Functional QA uses the same table; severity is there how far the task is from being done: Critical, it cannot be done or stores something wrong; Major, only with a detour or help; Minor, seen without effect. Three things come from outside the table: what readers misread and stopped is STOP until new words passed a new round; a HIGH place without a test in this language is DECIDE although no fault is known; a rule of a field or a law is decided by its people and not here.

**The status of the text is not touched.** A text with an open Critical or Major stays `BLOCKED` and is never called checked, also when a person lets the version go out with it.

## Priority of repair
A third column, worked out from both and written back into neither. It says what is repaired first; the outcome says what may go out.
| `Priority` | Which |
|---|---|
| P1 | every STOP |
| P2 | every DECIDE, also after a person has accepted it |
| P3 | Minor at HIGH, Major at LOW |
| P4 | the other Minor ones |

A Preference has none. Inside P3 the owner looks at what the fault really does there.

| Fault | Severity | Product risk | Outcome | Priority |
|---|---|---|---|---|
| a sentence about the company says the opposite | Critical | LOW | DECIDE | P2 |
| wrong unit of the amount to pay | Critical | HIGH | STOP | P1 |
| a small slip of style beside the payment | Minor | HIGH | FIX_LATER | P3 |

## Work
1. `python scripts/release_decision.py start context.csv --out product_risk.csv` lists the places with a proposal. The owner fills in `Product_Risk`, `Consequence`, `Decided_By`. Never fill these in yourself; propose, with the reason.
2. `python scripts/release_decision.py decide findings.csv --risks product_risk.csv --context context.csv --functional functional.csv --out decision.csv`. For the next round `--accepted` takes the last decision along.
3. Show both judgements side by side: a heat map of severity by product risk with the number of open faults in each cell, then the STOPs, then what somebody has to decide.

| Weak | Strong |
|---|---|
| "2 Critical errors, not ready" | "de-DE stopped by one of 14 faults: 'Storno' for refund in Payment. Major, product risk HIGH (money, cannot be undone; decided by the product owner). The Critical one stands on 'About us', risk LOW: Ana decides by Friday" |
| "Payment is Risk 1, so the comma is Critical" | "Minor at a place of HIGH risk: goes out, first in the next version" |
| "No Critical, no Major: ready" | "No open fault in the texts. Payment was not run in ar-SA: DECIDE" |
