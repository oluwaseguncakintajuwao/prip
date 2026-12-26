# PRIP: Portfolio Risk Intelligence Platform

PRIP compares an asset manager's books with the custodian's records, finds where they disagree, and asks an AI to explain why. A person makes the final decision, and I keep score of how often the AI was right.

**Status:** PRIP can create made-up records for both sides, plant known errors, find them with a SQL check, ask Claude to explain them and score the result against the answer key. A harder test, where some of the evidence is missing, is built and has not been scored yet.

Everything in this project is made up: the asset manager, the funds, the prices and the errors. It is a learning project and not investment advice.

## Where to start

| Document | What it covers |
| --- | --- |
| [Project charter](docs/Project_Charter.md) | Why I am building this, what is in the first version, and how I will know it works |
| [Results](docs/Results.md) | How PRIP did, what the score missed and what I will change |
| [Break catalogue](docs/Break_Catalogue.md) | The first ten errors I will plant, and the right explanation for each one |
| [Decision 1: made-up data](docs/decisions/0001-made-up-data.md) | Why PRIP does not use real market data |

## Try it

You need Python 3.11 or newer.

```bash
git clone https://github.com/oluwaseguncakintajuwao/prip.git
cd prip
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
python -m prip.generate --seed 1
python -m prip.plant --seed 1
python -m prip.check
python -m prip.score
pytest
```

The first command that starts with `python -m` writes one clean month to `data/manager` and `data/custodian`. The second writes 49 test months to `data/cases` (30 with one planted error each, 10 clean and 9 where the evidence is missing) and the right answers to `data/answer_key.json`. `prip.check` compares the two sides and saves the breaks it finds in `data/results`, and `prip.score` marks them against the answer key. The same seed always gives the same files.

## Ask Claude to explain the breaks

This part needs a Claude API key with some credit on it. Everything above works without one. Put the key in a file called `.env`, which Git ignores:

```
ANTHROPIC_API_KEY=your-key
```

```bash
python -m prip.explain --case case_12 --show
python -m prip.explain --case case_12
python -m prip.explain
python -m prip.score
```

The first command prints the evidence for one case without sending it. The second asks Claude about that case, and the third asks about every case and shows what it cost. Claude sees the differences, the balances and the entries up to that day. It never sees the answer key.

Claude chooses the cause from a list of eleven, including "not enough evidence", so the score shows how well it picks from known causes. The amounts come from the SQL check. The score looks at the cause, the fund, the action and whether the entries Claude points to really exist. I read the written explanations myself.

## Results so far

| Measure | Result (seed 1) |
| --- | --- |
| Planted breaks handled correctly by the SQL check | 30 of 30 |
| Clean months with a false alarm | 0 of 10 |
| Claude's explanations marked Right | 29 of 30 |

A perfect score is expected from the check, because I wrote both the errors and the check. It shows that the check follows the rules in the break catalogue. It does not show how PRIP would do on real records.

These results are from run 1, which had the 30 planted and 10 clean months only. Claude's score comes from an easy first test, with one known error in each month. The [results page](docs/Results.md) says what the score missed.

An earlier version of this project is kept at [prip-v0-archive](https://github.com/oluwaseguncakintajuwao/prip-v0-archive).

## Author

Oluwasegun Chuks Akintajuwa, Financial Analyst and CFA Level I candidate. [LinkedIn](https://www.linkedin.com/in/akintajuwao/)
