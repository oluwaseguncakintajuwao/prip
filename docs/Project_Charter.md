# PRIP Project Charter

**Portfolio Risk Intelligence Platform**
Author: Oluwasegun Chuks Akintajuwa
Date: 25 December 2026
Status: In progress. See the [README](../README.md) for what works today.

## Why I am building this

I spent 13 years in banking operations. A lot of that time went into two questions. Do these two numbers agree? If they do not, why?

Two things I built at Access Bank came from those questions:

- **A reconciliation for 3,300 ATMs.** It compared our records machine by machine, and it cut the daily check from about 15 minutes per machine to under a minute. This was about finding the difference.
- **A budget vs actual model for more than 700 business units.** It replaced manual checks on 12 general ledgers, so each unit could see its spending against its budget. This was about explaining the difference, because a variance only helps a manager who knows what caused it.

Investment teams need both. The manager keeps one set of books and the custodian (the bank that holds the assets) keeps another. When the two disagree, somebody has to find the difference and explain it before anyone can trust the reported return. I am studying for CFA Level I, and I want to bring what I know from banking into that work.

## What PRIP will do

1. Compare the manager's books with the custodian's records and list every difference (a "break").
2. Ask an AI to look at the evidence, suggest the cause and draft a short explanation.
3. Let a person accept, edit or reject that explanation.
4. Report how often the AI was right.

The fourth point matters most to me. I plant the errors myself, so I already know the right answer to each one and I can score the AI against it.

## The setting

The asset manager is called Olu. He shares my name, but he and everything he manages are made up. He runs model portfolios of ten made-up funds, priced in US dollars and reported in Canadian dollars. No real client, employer or market data is used, so everything here can be shared.

## Who it is for

- Investment operations, performance and data teams who deal with breaks every day
- Managers who want to use AI but need to know how far they can trust it

## Scope of the first version

| In | Out, for now |
| --- | --- |
| Units, cash, prices and exchange rates | Returns, benchmarks, attribution and risk (second stage) |
| The ten breaks in the [break catalogue](Break_Catalogue.md) | Budget vs actual module for finance teams (last stage) |
| Python, SQL, automated tests | Alteryx, Power BI and AWS (later stages) |
| One AI explanation for each break | Live trading or investment advice (never) |

## How I will know it works

These are my starting targets. I may change them, and if I do I will write down why.

| Measure | Target |
| --- | --- |
| Planted breaks found by the checks | 30 out of 30 |
| False alarms on days with no planted break | 0 |
| AI explanations with the right cause | At least 24 out of 30 (80%) |
| Admits it does not know when the evidence is missing | At least 8 out of 9 |
| Someone else can run it | One command, using only the README |

I added the target for missing evidence on 26 December 2026, after run 1 and before testing it. It is higher than 80% because a confident guess can do more harm than no answer.

I have not set a due date for the first version. I will publish it once it meets these targets.

## Rules I will keep

- Numbers come from code. The AI explains them but never changes them.
- The AI can read the records. It cannot edit them.
- If the evidence is not enough, the AI should say so, and that counts as a good answer.
- I use Claude to help me write the code. I will not commit anything I cannot explain in my own words.
- This page and the README will only claim what has been built.
