# Results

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
