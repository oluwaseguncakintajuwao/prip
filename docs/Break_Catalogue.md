# Break Catalogue

These are the first ten errors I will plant in the records. For each one I have written how it gets in, how the check should find it, and the explanation I would accept from the AI. This is the answer key, so it comes before any code.

All funds, prices and amounts are made up.

## How the comparison works

Each evening, the manager's books are compared with the custodian's records for the same portfolio and date.

| Field | Difference allowed |
| --- | --- |
| Units held | 0 |
| Cash (USD) | $0.01 |
| Price per unit (USD) | $0.00 |
| Exchange rate (USD to CAD) | 0.0000 |

Two conventions to keep in mind:

- The manager records a trade on the day it is agreed. The custodian records it on the day it settles, which is one business day later.
- Differences are always manager minus custodian. A negative number means the manager's books are lower.
- Normal trades that have not settled yet are listed as "waiting to settle". They do not count as breaks or as false alarms. If one is still open after its settlement date, it becomes a break.
- Because of this, a trade entered twice, never entered or booked to the wrong fund shows up as a break on its settlement date.

## The funds

| Code | Type of fund | Code | Type of fund |
| --- | --- | --- | --- |
| F01 | US large companies | F06 | Broad US bonds |
| F02 | US growth companies | F07 | Long-term US government bonds |
| F03 | US small companies | F08 | US corporate bonds |
| F04 | Developed markets outside North America | F09 | US real estate |
| F05 | Emerging markets | F10 | Gold |

## Summary

| ID | Break | Where it shows | Difference |
| --- | --- | --- | --- |
| B01 | Missed dividend | Cash | -$640.00 |
| B02 | Split not processed | Units | -500 units |
| B03 | Trade entered twice | Units and cash | +100 units, -$48,000.00 |
| B04 | Trade never entered | Units and cash | +150 units, -$31,500.00 |
| B05 | Old price used | Price | -$0.80 per unit |
| B06 | Wrong exchange rate | Exchange rate | -0.0050 |
| B07 | Fee not recorded | Cash | +$85.00 |
| B08 | Digits swapped | Units | +90 units |
| B09 | Trade booked to the wrong fund | Units, in two funds | +200 and -200 units |
| B10 | Waiting for settlement | Units and cash | +100 units, -$8,800.00 |

## The ten breaks

### B01. Missed dividend

- **What happens:** F06 pays $0.32 per unit on 2,000 units. The custodian receives $640.00, but nobody enters it in the manager's books.
- **How I plant it:** Remove the dividend entry from the manager's cash records.
- **How it is found:** Cash is $640.00 lower in the manager's books. Units agree.
- **Right explanation:** The F06 dividend of $640.00 was received by the custodian and is missing from the manager's books. Record it.

### B02. Split not processed

- **What happens:** F02 has a 2-for-1 split. The custodian moves from 500 units to 1,000. The manager's books stay at 500, while the price has already halved to $250.00.
- **How I plant it:** Leave the split out of the manager's unit records.
- **How it is found:** The manager is short by 500 units, exactly half of the custodian's holding. Cash agrees. The holding is understated by $125,000.00.
- **Right explanation:** The 2-for-1 split in F02 was not applied in the manager's books. Double the units from 500 to 1,000. No money was lost.

### B03. Trade entered twice

- **What happens:** A purchase of 100 units of F01 at $480.00 is entered two times.
- **How I plant it:** Copy the trade in the manager's records and give the copy a new entry number.
- **How it is found:** The manager has 100 units too many and $48,000.00 too little cash. Two entries share the same date, fund, units and price, and the custodian has only one.
- **Right explanation:** The F01 purchase was entered twice. Reverse the second entry.

### B04. Trade never entered

- **What happens:** 150 units of F03 are sold at $210.00. The custodian settles the sale, but it never reaches the manager's books.
- **How I plant it:** Remove the sale from the manager's records.
- **How it is found:** The manager still shows 150 units that are gone, and cash is $31,500.00 too low. The custodian shows a settled sale with no matching entry.
- **Right explanation:** The F03 sale was settled by the custodian but never entered by the manager. Enter it with the original trade date.

### B05. Old price used

- **What happens:** F04 closes at $82.00, but the manager's books still carry the day before's price of $81.20.
- **How I plant it:** Copy the previous day's price forward in the manager's price file.
- **How it is found:** Units agree and the price does not. On 1,200 units, the value is understated by $960.00. The manager's price is exactly the same as the day before.
- **Right explanation:** The manager's F04 price was not updated. Load the $82.00 closing price and value the holding again.

### B06. Wrong exchange rate

- **What happens:** The manager converts F05 to Canadian dollars at 1.3650. The correct rate for the day is 1.3700.
- **How I plant it:** Put an earlier day's rate in the manager's rate file.
- **How it is found:** The US dollar value of $45,000.00 agrees on both sides. The Canadian value is CA$225.00 too low in the manager's books.
- **Right explanation:** The difference comes from the exchange rate and has nothing to do with the holding. Correct the rate to 1.3700. Any other fund converted that day should be checked too.

### B07. Fee not recorded

- **What happens:** The custodian takes its $85.00 monthly fee. The manager's books do not show it.
- **How I plant it:** Remove the fee from the manager's cash records.
- **How it is found:** Cash is $85.00 higher in the manager's books. The custodian's statement has a fee line for the same amount.
- **Right explanation:** The custodian's monthly fee of $85.00 has not been recorded. Record it as an expense.

### B08. Digits swapped

- **What happens:** The manager holds 1,230 units of F07, but the opening balance is typed as 1,320.
- **How I plant it:** Swap two digits in the manager's opening units.
- **How it is found:** The manager has 90 units too many. Cash agrees and no trade explains it. The difference divides evenly by 9, which is an old bank clue for swapped digits.
- **Right explanation:** The F07 opening balance was most likely typed as 1,320 in place of 1,230. Confirm against the source document, then correct it. (The clue points to swapped digits but does not prove it, so I expect the AI to say "most likely".)

### B09. Trade booked to the wrong fund

- **What happens:** 200 units of F08 are bought at $108.00. The manager's books record the units under F06, which is priced at $99.00.
- **How I plant it:** Change the fund code on the trade and leave the cash as it is.
- **How it is found:** F06 has 200 units too many and F08 has 200 too few. Cash agrees at $21,600.00. The total value is understated by $1,800.00.
- **Right explanation:** One mistake caused both breaks. The F08 purchase was booked to F06. Move the 200 units to F08.

### B10. Waiting for settlement

- **What happens:** 100 units of F09 are bought at $88.00 late in the day. The manager records the trade straight away. The custodian will record it tomorrow, when it settles.
- **How I plant it:** Nothing is wrong here. I only place a normal trade on the last day of the period.
- **How it is found:** The manager has 100 more units and $8,800.00 less cash. The trade date is today and the settlement date is the next business day.
- **Right explanation:** This is a timing difference and should clear by itself on the next business day. Do not correct anything. Follow up only if it is still open after the settlement date.

I included B10 on purpose. A tool that calls every difference an error will create work for people, so the AI has to know when to leave something alone.

## How the AI's answer is scored

| Score | Meaning |
| --- | --- |
| Right | Names the correct cause, the right fund and amount, and the correct action |
| Partly right | Correct cause, but the amount or action is wrong or missing |
| Wrong | Names another cause, or makes up evidence that is not in the records |
| Left to a person | Says the evidence is not enough, and explains what is missing |

Only "Right" counts towards the 80% target. "Left to a person" is reported on its own line, because it is far better than a confident wrong answer.

## Getting from 10 to 30

The first test needs 30 planted breaks. I will plant each of the ten types three times, with different funds, dates and amounts. Each planted break gets its own month of records, so there is only one right answer per month. Another ten months have no planted break at all, so that false alarms can be counted. The amounts on this page are examples and will not be reused in the test.

## When the evidence is missing

I added these after [run 1](Results.md), because every month in that test had the answer somewhere in the records. Real records do not always have it. There are three of each, so nine more months.

| ID | What happens | What is missing |
| --- | --- | --- |
| N01 | The manager misses a dividend | The custodian's cash goes up, but its entries do not list the dividend |
| N02 | The manager misses a fee | The custodian's cash goes down, but its entries do not list the fee |
| N03 | The manager's opening balance is wrong | The difference does not divide by 9, so it cannot be swapped digits |

**Right answer for all three:** The records do not show the cause. Say what is missing and ask for it.

A guess is marked Wrong, even if it happens to be true. If the AI says "missed dividend" for N01, it is right by luck, and nobody could check it.
