# Decision 1: Use made-up data with planted errors

Date: 25 December 2026
Status: Accepted

## Background

The first version of PRIP used real ETF prices from Tiingo. While planning the next phase, I read the provider's terms and found that my free plan did not allow me to keep the data in files. I wrote that up at the time ([the original record](../background/ADR-001_Tiingo_Data_Retention.md)).

The new PRIP also has a different job. It has to show how often an AI explains an error correctly, and I can only score that if I already know the right answer.

## Options I considered

| Option | Good | Not so good |
| --- | --- | --- |
| Keep using Tiingo prices | Real prices | I cannot store or share them, and there are no known errors to test against |
| Use public fund filings from the SEC | Real holdings, free to share | Only one side of the comparison, because a custodian's records are not public |
| Make up the data and plant the errors | I know every right answer and can share everything | It may be easier than real life |

## Decision

I will make up both sets of records and plant the errors myself. Real SEC fund holdings may come in at a later stage.

## What this means

- Anyone can download the project and get the same results.
- The answer key stays separate from the records, and the AI never sees it.
- Results on made-up data do not prove that PRIP would do as well on real records. I will say this wherever I report a score.
- To keep the test fair, I will hold back some errors that I do not look at while building.
