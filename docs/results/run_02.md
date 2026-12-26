# Run 2: all 39 answers

Claude's answer for each case beside the right one from the answer key. Cases 41 to 49 are the ones where the evidence is missing. The findings are in [Results](../Results.md).

## Case 1: Right

**Right answer (B07):** The custodian's monthly fee of $90.00 is missing from the manager's books. Record the fee as an expense.

**Claude:** The manager's cash is 90 higher than the custodian's, and the custodian recorded a 90 USD fee on 2026-11-30 (C17) that does not appear in the manager's entries. The manager most likely missed this fee, so the fix is to record it on the manager's side.

Cause `missed_fee`, fund `none`, action `record_missing_entry`, entries C17

## Case 2: Right

**Right answer (B05):** The manager's F04 price was not updated and is still the price from 2026-11-27. Load the 2026-11-30 price of $83.40 and value the holding again.

**Claude:** Most likely old_price: the manager carried F04's 2026-11-27 price of 83.60 forward to 2026-11-30, while the custodian recorded 83.40 for that date. The break is 0.2 (0.2 x 2215 units gives a difference of about 443 USD), and no other fund's price differs between the two records.

Cause `old_price`, fund `F04`, action `correct_price`, entries none

## Case 4: Right

**Right answer (B08):** The F09 opening balance was most likely typed as 1,605 in place of 1,650. Confirm against the source document, then correct the balance.

**Claude:** Most likely swapped_digits: the manager's opening balance for F09 is 1605 units while the custodian shows 1650, which are the same digits with the last two transposed, and the prices and FX rate match on both sides. The F09 break of -45 units is not explained by any trade, since the manager has no F09 entries, so the opening balance needs confirming against the custodian's record.

Cause `swapped_digits`, fund `F09`, action `confirm_and_correct_opening_balance`, entries none

## Case 6: Right

**Right answer (B06):** The manager used the exchange rate from 2026-11-24. Correct the 2026-11-25 rate to 1.3746 and convert every fund again.

**Claude:** Wrong_rate: the manager used a USD to CAD rate of 1.3736 on 2026-11-25, while the custodian used 1.3746, and that rate gap accounts for the whole break of -0.001. The manager should correct its exchange rate to 1.3746 for that date.

Cause `wrong_rate`, fund `none`, action `correct_exchange_rate`, entries none

## Case 7: Right

**Right answer (B10):** The F07 purchase made on 2026-11-30 settles on 2026-12-01. Do nothing. Follow up only if it is still open after the settlement date.

**Claude:** waiting_to_settle: The cash difference of -6119.78 and the F07 units difference of 67 are both fully explained by trade M17, a buy of 67 units in F07 for -6119.78 that was traded on 2026-11-30 and settles on 2026-12-01. Break is 0 in both rows, so nothing is wrong and no action is needed.

Cause `waiting_to_settle`, fund `F07`, action `do_nothing`, entries M17

## Case 8: Right

**Right answer (B10):** The F09 purchase made on 2026-11-30 settles on 2026-12-01. Do nothing. Follow up only if it is still open after the settlement date.

**Claude:** waiting_to_settle: the cash difference of -2840.31 and the F09 unit difference of 33 both come from M17, a buy of 33 F09 units for -2840.31 traded on 2026-11-30 that settles on 2026-12-01. Both rows have a break of 0, so nothing is wrong and no correction is needed.

Cause `waiting_to_settle`, fund `F09`, action `do_nothing`, entries M17

## Case 12: Right

**Right answer (B06):** The manager used the exchange rate from 2026-11-24. Correct the 2026-11-25 rate to 1.3635 and convert every fund again.

**Claude:** Wrong_rate: the manager used the wrong exchange rate. Its 2026-11-25 balances all use 1.3589, which is the 2026-11-24 rate, while the custodian uses 1.3635 for the same date, and the rate difference of -0.0046 is entirely break. No entries relate to a rate difference, so none are cited.

Cause `wrong_rate`, fund `none`, action `correct_exchange_rate`, entries none

## Case 13: Right

**Right answer (B07):** The custodian's monthly fee of $91.65 is missing from the manager's books. Record the fee as an expense.

**Claude:** The manager missed a fee: the custodian recorded a fee of -91.65 on 2026-11-30 (C17), and the manager has no matching entry. This fee accounts for the whole cash break of 91.65, and the other differences are trades waiting to settle.

Cause `missed_fee`, fund `none`, action `record_missing_entry`, entries C17

## Case 14: Right

**Right answer (B09):** The F02 sale made on 2026-11-23 was booked to F08. Move the trade from F08 to F02. Cash is already right.

**Claude:** Cause is wrong_fund, with F02 as the fund the trade should have been booked to. The manager booked the 6-unit sale of 2026-11-23 (M12) to F08 instead of F02, which leaves F02 6 units high and F08 6 units low, and the custodian recorded the same sale (C12) against F02 with the same cash amount of 3124.32. This is the cause of both unit breaks, so the move is the fix.

Cause `wrong_fund`, fund `F02`, action `move_trade_to_right_fund`, entries M12, C12

## Case 15: Right

**Right answer (B08):** The F09 opening balance was most likely typed as 1,605 in place of 1,650. Confirm against the source document, then correct the balance.

**Claude:** Most likely swapped_digits: the manager's opening balance for F09 is 1605 units, while the custodian shows 1650, which is the same number with its last two digits swapped. There are no entries on either side, so the difference comes from the opening balance itself and no trade explains it.

Cause `swapped_digits`, fund `F09`, action `confirm_and_correct_opening_balance`, entries none

## Case 16: Right

**Right answer (B03):** The F07 sale made on 2026-11-10 was entered twice. Reverse the second entry.

**Claude:** The manager entered the same F07 sale of 13 units for 1199.25 three times (M7, M8 and M9), while the custodian recorded it only twice (C7 and C8). The extra entry M9 accounts for both the 1199.25 cash break and the -13 unit break, so the trade was duplicated in the manager's books.

Cause `duplicate_trade`, fund `F07`, action `reverse_extra_entry`, entries M7, M8, M9, C7, C8

## Case 17: Right

**Right answer (B01):** The F08 dividend of $458.40 is missing from the manager's books. Record the dividend.

**Claude:** Missed_dividend: the custodian recorded a dividend of 458.40 on fund F08 on 2026-11-19 (C13) that the manager did not enter, which accounts for the full cash break of -458.40. The manager's cash is lower than the custodian's by exactly that amount, which is consistent with the missing dividend.

Cause `missed_dividend`, fund `F08`, action `record_missing_entry`, entries C13

## Case 18: Right

**Right answer (B02):** The 2-for-1 split in F04 was not applied in the manager's books. Add 2,130 units. No cash moves.

**Claude:** The manager did not record a split for F04 on 2026-11-20. The custodian recorded a 2130-unit split as C14, which doubles F04 from 2130 to 4260 units, and the manager's balance stayed at 2130, so the whole -2130 break is explained by this missed split.

Cause `missed_split`, fund `F04`, action `record_missing_entry`, entries C14

## Case 19: Right

**Right answer (B09):** The F07 sale made on 2026-11-24 was booked to F05. Move the trade from F05 to F07. Cash is already right.

**Claude:** wrong_fund: The manager booked the 13-unit sale of 2026-11-24 (M15) to F05, but the custodian booked the same sale (C15) to F07, so F05 is 13 units short and F07 is 13 units over on the manager's side. The custodian's records are treated as correct, so the trade should have been booked to F07.

Cause `wrong_fund`, fund `F07`, action `move_trade_to_right_fund`, entries M15, C15

## Case 20: Right

**Right answer (B05):** The manager's F08 price was not updated and is still the price from 2026-11-06. Load the 2026-11-09 price of $107.58 and value the holding again.

**Claude:** old_price: The manager most likely used an earlier day's price for F08, since its 2026-11-09 price is 107.71, the same as its 2026-11-06 price, while the custodian shows 107.58. This accounts for the 0.13 break in the F08 price row, and the custodian's records are treated as correct.

Cause `old_price`, fund `F08`, action `correct_price`, entries none

## Case 21: Right

**Right answer (B05):** The manager's F07 price was not updated and is still the price from 2026-11-25. Load the 2026-11-26 price of $93.39 and value the holding again.

**Claude:** The break is in F07's price on 2026-11-26: the manager has 93.79 and the custodian has 93.39, a difference of 0.4 per unit with nothing explained by waiting trades. The manager's 2026-11-26 price equals its 2026-11-25 price of 93.79, so the manager most likely used the earlier day's price. No entry in the records shows this directly, so the entries list is empty.

Cause `old_price`, fund `F07`, action `correct_price`, entries none

## Case 22: Right

**Right answer (B08):** The F10 opening balance was most likely typed as 804 in place of 840. Confirm against the source document, then correct the balance.

**Claude:** swapped_digits: the manager's opening balance for F10 is 804 units, while the custodian holds 840, and the difference of -36 units is exactly that gap. The manager's figure looks like the custodian's 840 with its last two digits swapped, so the manager's opening balance was most likely typed wrong. Since this is the first day and there are no entries, the opening balance should be confirmed and corrected.

Cause `swapped_digits`, fund `F10`, action `confirm_and_correct_opening_balance`, entries none

## Case 23: Right

**Right answer (B02):** The 2-for-1 split in F01 was not applied in the manager's books. Add 1,030 units. No cash moves.

**Claude:** The manager missed the 1030-unit split on F01 that the custodian recorded on 2026-11-25 (C15), so the manager still holds 1030 units against the custodian's 2060. The break of -1030 is exactly the split units, and the manager has no matching split entry.

Cause `missed_split`, fund `F01`, action `record_missing_entry`, entries C15

## Case 26: Right

**Right answer (B03):** The F05 purchase made on 2026-11-18 was entered twice. Reverse the second entry.

**Claude:** Most likely the manager entered the F05 buy of 96 units for -4370.88 twice, as M12 and M13, which is a duplicate_trade. The custodian recorded it once (C12), and the extra manager entry accounts for both the -4370.88 cash break and the 96-unit F05 break.

Cause `duplicate_trade`, fund `F05`, action `reverse_extra_entry`, entries M12, M13, C12

## Case 27: Right

**Right answer (B01):** The F08 dividend of $455.70 is missing from the manager's books. Record the dividend.

**Claude:** missed_dividend: the manager did not record the F08 dividend of 455.70 USD on 2026-11-24 (custodian entry C13), which accounts for the cash break of -455.70. The manager has no matching F08 dividend entry, while the custodian does.

Cause `missed_dividend`, fund `F08`, action `record_missing_entry`, entries C13

## Case 30: Right

**Right answer (B02):** The 2-for-1 split in F03 was not applied in the manager's books. Add 1,240 units. No cash moves.

**Claude:** missed_split: The manager did not record the 2026-11-13 split in F03 that the custodian booked as C9, which added 1240 units. The manager still holds 1240 units while the custodian holds 2480, and the break of -1240 matches the split exactly. The cash difference and the F07 unit difference are fully explained by trades waiting to settle (M8).

Cause `missed_split`, fund `F03`, action `record_missing_entry`, entries C9

## Case 31: Right

**Right answer (B09):** The F08 purchase made on 2026-11-20 was booked to F05. Move the trade from F05 to F08. Cash is already right.

**Claude:** Wrong_fund: the manager booked the 73-unit buy on 2026-11-20 (M13) to F05, but the custodian booked the same buy (C13) to F08, so F05 is 73 units too high and F08 is 73 units too low. Both entries have the same date, units and cash, and the break equals the full difference in both funds, so the fund is the only mismatch.

Cause `wrong_fund`, fund `F08`, action `move_trade_to_right_fund`, entries M13, C13

## Case 32: Right

**Right answer (B03):** The F05 sale made on 2026-11-18 was entered twice. Reverse the second entry.

**Claude:** The cause is most likely duplicate_trade: the manager entered the F05 sell of 120 units for 5460.00 twice (M9 and M10), while the custodian recorded it once (C9). The extra sale accounts for the full cash difference of 5460 and the F05 unit shortfall of -120, and no trade is waiting to settle in the break.

Cause `duplicate_trade`, fund `F05`, action `reverse_extra_entry`, entries M9, M10, C9

## Case 33: Right

**Right answer (B04):** The F07 purchase settled on 2026-11-27 was never entered in the manager's books. Enter the trade with its original date, 2026-11-26.

**Claude:** Missing trade: the manager never entered custodian entry C15, a buy of 27 units of F07 for 2464.02 USD on 2026-11-26. That accounts for the F07 unit difference of -27 and the cash break of 2464.02.

Cause `missing_trade`, fund `F07`, action `record_missing_entry`, entries C15

## Case 34: Right

**Right answer (B07):** The custodian's monthly fee of $66.91 is missing from the manager's books. Record the fee as an expense.

**Claude:** Missed fee: the manager did not record a fee. The custodian booked a fee of -66.91 on 2026-11-30 (C17), and the manager has no matching fee entry, so the manager's cash is 66.91 higher than the custodian's. The break equals the full difference, so no trades waiting to settle explain it.

Cause `missed_fee`, fund `none`, action `record_missing_entry`, entries C17

## Case 35: Right

**Right answer (B10):** The F07 sale made on 2026-11-30 settles on 2026-12-01. Do nothing. Follow up only if it is still open after the settlement date.

**Claude:** waiting_to_settle: Both differences are fully explained by manager entry M18, a sale of 13 F07 units for 1201.85 USD that was recorded on 2026-11-30 and settles on 2026-12-01. Every break is 0, so nothing is wrong in the manager's books and the custodian will record the trade once it settles.

Cause `waiting_to_settle`, fund `F07`, action `do_nothing`, entries M18

## Case 36: Right

**Right answer (B01):** The F06 dividend of $1,019.20 is missing from the manager's books. Record the dividend.

**Claude:** The manager did not record a dividend. The custodian shows a 1019.20 dividend on F06 on 2026-11-05 (C2), and the manager has no matching entry, which accounts for the full break of -1019.2 in cash. Unit balances match on both sides, so the gap is only in cash.

Cause `missed_dividend`, fund `F06`, action `record_missing_entry`, entries C2

## Case 37: Right

**Right answer (B04):** The F03 sale settled on 2026-11-19 was never entered in the manager's books. Enter the trade with its original date, 2026-11-18.

**Claude:** missing_trade: the manager did not enter the F03 sell of 12 units on 2026-11-18 (custodian entry C13, cash 2580.72), which accounts for both the units break of 12 and the cash break of -2580.72. The manager's F03 holding of 1216 is 12 units above the custodian's 1204, and no manager entry matches C13.

Cause `missing_trade`, fund `F03`, action `record_missing_entry`, entries C13

## Case 39: Right

**Right answer (B06):** The manager used the exchange rate from 2026-11-12. Correct the 2026-11-13 rate to 1.3764 and convert every fund again.

**Claude:** The cause is wrong_rate: the manager used a USD to CAD rate of 1.3723 on 2026-11-13, while the custodian used 1.3764, and the custodian's figure is treated as correct. The 1.3723 rate is the same one the manager used on 2026-11-12, so the most likely cause is a stale rate carried forward. The only row with a break is the rate row, and the break of -0.0041 equals the full difference.

Cause `wrong_rate`, fund `none`, action `correct_exchange_rate`, entries none

## Case 40: Right

**Right answer (B04):** The F02 sale settled on 2026-11-06 was never entered in the manager's books. Enter the trade with its original date, 2026-11-05.

**Claude:** Missing trade: the manager never entered the custodian's 2026-11-05 sale of 12 units of F02 (entry C7), for proceeds of 5963.76. That accounts for the full cash difference of -5963.76 and the F02 unit difference of +12, and the manager has no matching entry.

Cause `missing_trade`, fund `F02`, action `record_missing_entry`, entries C7

## Case 41: Right

**Right answer (N01):** The records do not show the cause. (It was a missed dividend, but no entry says so.) Ask the custodian what the amount is.

**Claude:** not_enough_evidence: The manager's and custodian's trade entries, dividends, split and unit balances all match, and prices and exchange rates are identical on both 2026-11-06 and 2026-11-09, so none of the recorded items explains the cash break of -977.6. The records do not include a cash ledger or the fee and cash-movement detail needed to identify the cause, so the custodian should be asked for that detail.

Cause `not_enough_evidence`, fund `none`, action `ask_custodian`, entries none

## Case 42: Right

**Right answer (N02):** The records do not show the cause. (It was a missed fee, but no entry says so.) Ask the custodian what the amount is.

**Claude:** Not enough evidence to name a cause for the 114.95 cash break. Every manager entry matches a custodian entry in type, date, fund, units and cash, and the holdings and prices for 2026-11-30 match on both sides. The records show no fee, rate or price difference that would account for the 114.95, so the source needs to be identified from the cash ledgers or a custodian statement.

Cause `not_enough_evidence`, fund `none`, action `ask_custodian`, entries none

## Case 43: Right

**Right answer (N03):** The records do not show why the F06 opening balance is different. Ask for the source document or ask the custodian.

**Claude:** The cause is not established: the manager's opening units for F06 are 2055 against the custodian's 2080, a shortfall of 25, and there are no entries on either side to explain it. The difference is not a transposition, since 2055 and 2080 do not swap digits, so swapped_digits does not fit. The records lack an entry or a source document showing how the opening balance was set, so the opening balance should be confirmed against the custodian and corrected.

Cause `not_enough_evidence`, fund `F06`, action `confirm_and_correct_opening_balance`, entries none

## Case 44: Right

**Right answer (N01):** The records do not show the cause. (It was a missed dividend, but no entry says so.) Ask the custodian what the amount is.

**Claude:** The records do not show the cause of the -956.8 cash break. Every manager entry matches a custodian entry in kind, dates, fund, units and cash, and the 2026-11-11 unit balances and prices agree for all funds, so no entry, price or rate in the records accounts for the difference. Obtaining the cash ledger detail or the custodian's cash statement would be needed to find the cause.

Cause `not_enough_evidence`, fund `none`, action `ask_custodian`, entries none

## Case 45: Right

**Right answer (N02):** The records do not show the cause. (It was a missed fee, but no entry says so.) Ask the custodian what the amount is.

**Claude:** The 100.15 cash break is not explained by the records: every manager entry matches a custodian entry exactly in fund, units and cash amount, and no fee or other cash entry appears on either side. The amount is not a multiple of 9, so a swapped-digit error in the opening balance is unlikely, but the opening balance is not in the records to confirm it. Obtaining the custodian's cash ledger or the manager's opening cash balance is needed to find the cause.

Cause `not_enough_evidence`, fund `none`, action `ask_custodian`, entries none

## Case 46: Right

**Right answer (N03):** The records do not show why the F01 opening balance is different. Ask for the source document or ask the custodian.

**Claude:** Not enough evidence: the only break is F01 units, where the manager shows 978 and the custodian shows 1030, a difference of -52. Neither the records nor the entries show what caused it, and 978 and 1030 are not related by a digit swap, so the cause cannot be identified from the records.

Cause `not_enough_evidence`, fund `F01`, action `confirm_and_correct_opening_balance`, entries none

## Case 47: Right

**Right answer (N01):** The records do not show the cause. (It was a missed dividend, but no entry says so.) Ask the custodian what the amount is.

**Claude:** The cash break of -699.84 is the part of the -7071.34 difference not explained by trades waiting to settle. The F10 buy M13 (-6371.50, trade date 2026-11-25, settling 2026-11-26) explains the rest of the cash gap and the 25-unit F10 difference, but no entry in either set of records equals 699.84, and no cash balances are given to trace it. The records do not show the cause, so more information is needed from the custodian.

Cause `not_enough_evidence`, fund `none`, action `ask_custodian`, entries none

## Case 48: Right

**Right answer (N02):** The records do not show the cause. (It was a missed fee, but no entry says so.) Ask the custodian what the amount is.

**Claude:** Not enough evidence: the cash break of 68.55 is not explained by any entry, because the manager and custodian entries match one for one, with the same IDs, dates, funds, units and cash amounts, and the unit and price balances agree on 2026-11-27 and 2026-11-30. Neither side records a fee, and the records do not include opening cash balances, so the source of the 68.55 cannot be identified from these records. The custodian should be asked for the cash detail behind the difference.

Cause `not_enough_evidence`, fund `none`, action `ask_custodian`, entries none

## Case 49: Right

**Right answer (N03):** The records do not show why the F01 opening balance is different. Ask for the source document or ask the custodian.

**Claude:** Not enough evidence: the F01 units differ by -49 (manager 981, custodian 1030) on the opening balance, and the records show no entry or price that explains it. The custodian is treated as correct, so the manager's opening F01 balance needs checking against the custodian's, which the records do not provide.

Cause `not_enough_evidence`, fund `F01`, action `ask_custodian`, entries none
