# Reading the culture of a market without inventing one

What people of a market expect from a product is found out, not known. This page gives the questions, the places where answers lie, and the way to write them down so that nobody takes a guess for a fact. Sources are named with day of reading; lines without one are practice [assumption].

## How far the well-known models carry
| Model | Gives | Does not give |
|---|---|---|
| Hofstede: dimensions such as power distance, individualism, uncertainty avoidance, a number for each country | questions: do people expect a named authority, rules, a personal tone? | a design. A replication with students in nine countries did not find the dimensions again and asks for caution (Oshlyansky, Cairns, Thimbleby 2006, https://www-users.york.ac.uk/~pc530/pubs/Oshlyansky_HCI06.pdf). The number is an average of a country and says nothing about one person or your users |
| GLOBE: nine dimensions, each asked twice: how it is, how it should be | a second question: is this what people do, or what they wish for? | one number for a culture. In seven of nine dimensions the two answers ran against each other (Maseland, van Hoorn 2009, https://pure.mpg.de/pubman/item/item_1232656_4/component/file_2047873/JIBS_40_2009_Maseland.pdf) |
| Hall: high and low context, how much is said and how much is understood | a question: how much has to stand in words? | a ranking of countries. A review found the usual lists of countries to rest on "seemingly less-than-adequate evidence" (Kittler, Rygl, Mackinnon 2011, https://open.fau.de/handle/openfau/2667) |
| Tables "what a colour means in country X" | a reason to ask | a choice of colour. Among 4,598 people of 30 nations the links between colour and feeling were very similar, mean r = .88 (Jonauskaite and others 2020, https://eprints.whiterose.ac.uk/169496/) |

- What was measured: taste for colourful and complex pages differs between countries, and also by age, sex and education (Reinecke, Gajos 2014, 2.4 million ratings, https://eecs.harvard.edu/~kgajos/papers/2014/reinecke14visual.shtml). An interface adapted to the culture of the person was used 22 % faster in one study (Reinecke, Bernstein 2011, https://www.merlin.uzh.ch/publication/show/2477). Adapting can pay; which adaptation has to be found out for the product.
- What stays: the main guidelines of usability are the same in all countries, details differ (Nielsen Norman Group, https://www.nngroup.com/articles/international-usability-details-differ/). A study on site found "no huge differences" but small signs that mattered: a local address, labels for food, room for the family (https://www.nngroup.com/articles/cultural-nuances/). All read December 2026.

**Rule:** a model may write a question into the table below. It never writes an answer.

## What kind of statement it is
Kind and basis are two questions. The kind says **what sort of claim** it is, the basis **how well it is shown**. A stereotype with a study behind it is still one: about 80 % of the variation in cultural values lies inside of countries, not between them (Taras, Steel, Kirkman 2016, 558 studies, https://ideas.repec.org/a/spr/manint/v56y2016i4d10.1007_s11575-016-0283-x.html).

| `Kind` | Is | Sign | Example, invented | Needs |
|---|---|---|---|---|
| `FACT` | true or false whatever anybody thinks of it: law, service, calendar, a count of what these people did | could be looked up or counted again | "Our card service declined 3 of 10 local cards in the trial, May 2027" | `MEASURED` or `SOURCE`, with date |
| `CONVENTION` | usual because people keep to it; nobody has to | "most do", "one does not"; somebody can break it and something happens | "4 of 5 local shops show the bill as the first way to pay" | `OBSERVED`, `SOURCE` or `MEASURED`, with date |
| `ASSUMPTION` | could be true, not shown; says who, doing what, so that it can be wrong | a test comes to mind at once | "First buyers look for a telephone number before they pay" | a test |
| `STEREOTYPE` | says what people are, or puts one trait on all of a country, faith, sex or age | no who, when or doing; whoever does not fit is "an exception" | "They are careful people", also when it is a compliment | to be written anew, or dropped |

Sort in this order:
1. Does it say what people **are**, or that all of them want something? `STEREOTYPE`. A second look: put another country into the sentence. If it sounds just as wise, it says nothing.
2. Can it be shown, and was it? No: `ASSUMPTION`. That one person of the market said so is still an assumption, a good one.
3. Would it hold if nobody there kept to it any more? Yes: `FACT`. No: `CONVENTION`.

- **Usual is not the same as expected.** What most do and what most approve of are two norms and can point in different directions (Cialdini, Reno, Kallgren 1990, https://public.websites.umich.edu/~prestos/Consumption/pdfs/Cialdinietal1990.pdf). For each convention ask: what happens to somebody who does it otherwise? Nothing: a habit. People take offence or lose trust: an expectation, and `If_Ignored` says so.
- **A country holds opposites.** The same people can be formal with a bank and blunt with a seller; the situation decides which value counts (Osland, Bird 2000, https://scilit.com/publications/01944351a4428203ab2b47adfd1e0120). Write the situation into the statement.
- **Writing a stereotype anew:** ask what somebody may have seen that led to it, and make that the statement: who, in which situation, doing what. The old row stays with `Becomes` = ID of the new one, so that the sentence does not come back in the next meeting. Nothing seen: drop it and say so.

## Basis of a statement
| Basis | Is | May decide |
|---|---|---|
| `MEASURED` | own users of this market, a test or data, with date and number of people | yes, for this product |
| `OBSERVED` | seen in products people there use: which, how many, when | what is usual, not that it is liked or needed |
| `SOURCE` | published study or statistic: who was asked, where, year, link | a reason to try it. Old numbers are questions |
| `TOLD` | what somebody says about a market, or about what they would do: role, region, date. Posts and reviews too | a reason to look; two people of different age or region weigh more |
| `HYPOTHESIS` | a model, an assistant, somebody's experience elsewhere | nothing. It names the test |

An assistant writes `HYPOTHESIS` unless it has the source open. "Known from training" is a hypothesis.

**Scores from different countries** are not compared as they stand. In 26 countries people used the ends, the middle and the yes of a scale differently (Harzing 2006, https://harzing.com/blog/2017/02/what-if-fully-agree-doesnt-mean-the-same-thing-across-cultures). "Satisfaction 4.5 there, 3.9 here" may be a habit of answering. Compare what people did, or let them put things in order. What else has to be alike before two markets are compared: references/culture-research.md of xnm-market-culture.

## Questions
| Topic | Ask | Look at | What it could change |
|---|---|---|---|
| Formality | How does a bank, a shop, a young app address people; where does the tone change (error, payment, reminder)? Who speaks: a company or a person? | sign-up, error and bill of five local products of the same field; the locale pack for forms of address | form of address, names with title, tone of errors |
| Trust | What do people check before they pay or give data: company and address, a seal, reviews, a telephone number, return terms, a known way to pay? Which of it do local products show, and at which step? | foot of the page, checkout, page of a seller; complaints in store reviews | which proof stands where, not how many |
| Density of information | How much is on one page of local products of this field? Is it many offers, or much text about one? Do people compare on the page or ask somebody? | pages of the same type side by side at the same size; count parts, words, pictures | default number of items, what is open or folded. Reading order and size of type are not a matter of taste |
| Symbols and colours | Does a hand, animal, number, colour or religious sign mean something here, in this field, for this age? Is it a rule (traffic, medicine, finance) or a feeling? | standards of the field; two people of the market, shown the real screen, asked "what is this?" before "is it all right?" | single icons, gains and losses in finance, holidays |
| People in pictures | Who is seen, doing what, with whom, dressed how, in which rooms and streets? Who is missing? Does the plug, car, kitchen or meal belong there? | own pictures beside local ones; a person of the market | choice of pictures. Also people inside of a market differ: no "typical family" |
| Money and paying | Which ways to pay are usual for this amount and this thing? Is the price shown with tax, in instalments, with delivery? Pay before, at the door, by bill? | statistic of a central bank or ministry with its year; checkout of local shops | order of the ways to pay, wording of the price, a step more or less |
| Directness | How plainly do local products say no, warn, or ask for money? | errors and reminders in local products | wording, never the content: a consequence is stated everywhere |
| Help and contact | Where do people ask first: chat app, telephone, shop, family? | contact page of local products | which channel is shown first |
| Life around it | Shared devices, more than one language at home, prepaid data, weak network, holidays, week | person of the market, statistic | sign-in, size of downloads, calendar |

Take only topics that touch this product. Three answered questions are worth more than nine copied ones.

## Look and write down
- Look at five products people of this market use in this field, two of them local, with date and screen; then sources with a year; then a person. The questions above come from outside: leave room for what people there raise themselves.
- `culture.csv`: `ID, Market, Group, Topic, Statement, Kind, Basis, Source, Date, Counter, If_Ignored, Would_Change, Test, Becomes, Decided_By`. One statement a row. `Counter`: what speaks against it, or where it does not hold. If nothing was found, write "looked for, nothing found" and where. `If_Ignored`: what happens to people if it is true and the product does nothing: `HARM`, `LOSS`, `FRICTION`, `NONE`; empty when nobody knows. A table made before these columns existed goes on working; its rows count as not sorted, that is as assumptions.
- For each row that would change something, the smallest test that could prove it wrong. Then references/culture-decisions.md; a `HYPOTHESIS` goes with its test, not as a requirement.

## Write
| Weak | Strong | Why |
|---|---|---|
| "Japanese users like dense pages." | "OBSERVED, 4 of 5 shops for electronics, 12 March 2027: more than 30 products on the first page, three rows of filters open. Counter: two apps of the same shops show 6. Test: list with 6 and 12 items." | says what was seen, where, when, and what speaks against it |
| "Germans score high on uncertainty avoidance, so add security badges." | "HYPOTHESIS (model): do buyers look for the company behind the shop before paying? Test: five people buy a real thing and say what they check." | the model asks, the test answers |
| "Red is lucky in China, use it for the button." | "Red marks rising prices in finance apps there [SOURCE or OBSERVED, link]. Our chart needs a check." | a convention of one field can be looked up |
| "Cash on delivery is a must." | "SOURCE: Japan, ministry survey 2013: 43.8 % of those who buy online used cash on delivery (https://www.soumu.go.jp/johotsusintokei/whitepaper/ja/h26/html/nc253140.html). More than ten years old: ask again before building it." | the year decides what a number is worth |

- No sentence "people in X are ...". Write who, how many, when, doing what.
- No humour about a people, no accent, no costume as decoration.
- A difference between two markets is only a difference when both were looked at in the same way.
- Laws, religion, politics, borders and names of places: put to the people responsible, with the official source if one was read.
