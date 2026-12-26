# PRIP: Portfolio Risk Intelligence Platform

PRIP compares an asset manager's books with the custodian's records, finds where they disagree, and asks an AI to explain why. A person makes the final decision, and I keep score of how often the AI was right.

**Status:** PRIP can create made-up records for both sides, plant known errors, find them with a SQL check and score the result against the answer key. The AI is not built yet.

Everything in this project is made up: the asset manager, the funds, the prices and the errors. It is a learning project and not investment advice.

## Where to start

| Document | What it covers |
| --- | --- |
| [Project charter](docs/Project_Charter.md) | Why I am building this, what is in the first version, and how I will know it works |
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

The first command that starts with `python -m` writes one clean month to `data/manager` and `data/custodian`. The second writes 40 test months to `data/cases` (30 with one planted error each and 10 clean) and the right answers to `data/answer_key.json`. `prip.check` compares the two sides and saves the breaks it finds in `data/results`, and `prip.score` marks them against the answer key. The same seed always gives the same files.

## Results so far

| Measure | Result (seed 1) |
| --- | --- |
| Planted breaks handled correctly by the SQL check | 30 of 30 |
| Clean months with a false alarm | 0 of 10 |

A perfect score is expected here, because I wrote both the errors and the check. It shows that the check follows the rules in the break catalogue. It does not show how PRIP would do on real records.

An earlier version of this project is kept at [prip-v0-archive](https://github.com/oluwaseguncakintajuwao/prip-v0-archive).

## Author

Oluwasegun Chuks Akintajuwa, Financial Analyst and CFA Level I candidate. [LinkedIn](https://www.linkedin.com/in/akintajuwao/)
