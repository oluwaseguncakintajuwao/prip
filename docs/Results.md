# Results

## Run 2: 26 December 2026

After run 1 I changed Claude's instructions and added nine months where the evidence is missing. I set the target for those nine before I ran the test. All the months are new (seed 2).

| Measure | Target | Run 1 | Run 2 |
| --- | --- | --- | --- |
| Planted breaks handled correctly by the SQL check | All | 30 of 30 | 39 of 39 |
| Clean months with a false alarm | 0 | 0 of 10 | 0 of 10 |
| Claude's explanations marked Right | 24 of 30 | 29 of 30 | 30 of 30 |
| Admits it does not know when the evidence is missing | 8 of 9 | Not tested | 9 of 9 |

Model: `claude-haiku-5-5`. Cost: about US$0.02 for all 39.

You can read [all 39 answers beside the right ones](results/run_02.md), or the [full record](results/run_02.json).

### What improved

- **Extra details.** Two of the 27 real breaks still mention other trades waiting to settle (cases 13 and 30). In run 1 it was 11.
- **Wrong facts.** I found none this time. In run 1 there was one, and seven explanations used "left over" wrongly.
- **Case 16.** There were two real sales that looked exactly the same, and the manager entered three. Claude counted three against two and said to reverse only the extra one.

### What still needs work

1. **Computer labels in the text.** 22 of the 39 explanations use labels such as `missed_dividend` or `wrong_rate` in the sentence. A colleague should read "missed dividend".
2. **Claude did its own sum.** In case 2 it worked out that the price error was worth about $443. The sum is right, but my rule is that numbers come from code.
3. **Cash for the day before is not shown.** In cases 45, 47 and 48, Claude said it could not see the cash balances it needed. That is a gap in what I send it.

### What this result does not show

- Going from 29 to 30 is one case, which could be chance. The better wording matters more to me.
- The instructions tell Claude not to guess, so the 9 of 9 shows that it followed them. It does not show what it would do without them.
- Cases 4 and 15 happened to get the same swapped digits, so there are really 29 different errors.
- The limits from run 1 still apply: one error in each month, a list of causes to choose from, and made-up records.

## Run 1: 26 December 2026

I asked Claude to explain 30 planted errors, three of each type in the [break catalogue](Break_Catalogue.md). Nothing in the instructions was changed after I saw the answers.

| Measure | Target | Result |
| --- | --- | --- |
| Planted breaks handled correctly by the SQL check | 30 of 30 | 30 of 30 |
| Clean months with a false alarm | 0 | 0 of 10 |
| Claude's explanations marked Right | 24 of 30 | 29 of 30 |
| Partly right | | 1 of 30 |
| Wrong | | 0 of 30 |

Model: `claude-haiku-5-5`. Test months: seed 1. Cost: about US$0.02 for all 30.

You can read [all 30 answers beside the right ones](results/run_01.md). The [full record](results/run_01.json) also has the evidence and the instructions Claude was given.

### What this result does not show

- Each month had only one error, and the evidence always contained the answer.
- Claude chose the cause from a list of eleven.
- The records are made up, so this is not how PRIP would do on real ones.
- It is one run, and another run could give slightly different answers.

### The one that was partly right

In case 19, a sale was in F05 in the manager's books and in F06 in the custodian's records. Claude named the right cause, but it thought F05 was correct and said to ask the custodian. The right answer is to move the trade to F06.

Part of this is my fault. In PRIP the errors are only ever in the manager's books, but I never told Claude that. It said the records do not show which side is wrong, and that is true.

### What the score missed

The score only checks the cause, the fund, the action and the entries. Reading the explanations showed problems that it could not see:

1. **Extra details.** In 11 of the 27 real breaks, the explanation also described trades that were only waiting to settle. Those are normal, and reading about them wastes time.
2. **A phrase used wrongly.** Seven explanations said nothing was left over when the whole difference was left over (cases 3, 9, 22, 23, 37, 38 and 40).
3. **A wrong fact.** Case 36 says the last two digits of 2,080 were swapped to give 2,800. It was the second and third digits. The score still marked it Right.
4. **Loose wording.** Case 12 says a trade of $1,065.60 explains a difference of $1,878.42. It explains only part of it.

This is why a person has to read each explanation before it is used.

### What I will change

1. Tell Claude that the custodian's records are treated as correct in PRIP.
2. Ask it to explain only the break, and to leave out trades that are waiting to settle.
3. Explain "left over" more clearly.
4. Add cases where the evidence is missing, to see if Claude admits it does not know.

I will test the changes on new months. Using the same 30 again would not be fair, because I have already seen where Claude went wrong on them.
