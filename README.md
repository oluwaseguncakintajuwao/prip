# PRIP: Portfolio Risk Intelligence Platform

PRIP compares an asset manager's books with the custodian's records, finds where they disagree, and asks an AI to explain why. A person makes the final decision, and I keep score of how often the AI was right.

**Status:** the first piece works. PRIP can create a month of made-up records for both sides. Planting the errors, the checks and the AI are not built yet.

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
pytest
```

The records are written to `data/manager` and `data/custodian`. The same seed always gives the same files.

An earlier version of this project is kept at [prip-v0-archive](https://github.com/oluwaseguncakintajuwao/prip-v0-archive).

## Author

Oluwasegun Chuks Akintajuwa, Financial Analyst and CFA Level I candidate. [LinkedIn](https://www.linkedin.com/in/akintajuwao/)
