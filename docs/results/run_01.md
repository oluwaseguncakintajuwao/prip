# Run 1: all 30 answers

Claude's answer for each case beside the right one from the answer key. The findings are in [Results](../Results.md).

## Case 1: Right

**Right answer (B04):** The F09 sale settled on 2026-11-09 was never entered in the manager's books. Enter the trade with its original date, 2026-11-06.

**Claude:** The left-over cash difference of -4290.44 and the F09 unit difference of 49 both come from custodian entry C4, a sale of 49 F09 units on 2026-11-06 that settled on 2026-11-09 for 4290.44 USD. The manager has no matching entry, so its F09 units (1650) still exceed the custodian's (1601). The other difference is F03's 12 units and -2494.32 cash, which are manager entry M4, a buy still waiting to settle on 2026-11-10, and that is normal.

Cause `missing_trade`, fund `F09`, action `record_missing_entry`, entries C4

## Case 2: Right

**Right answer (B03):** The F03 sale made on 2026-11-10 was entered twice. Reverse the second entry.

**Claude:** The manager has two identical sell entries for fund F03 (M4 and M5, each -49 units and 10420.83 USD), while the custodian has only one (C4). The manager's F03 units are 1142 against the custodian's 1191, a difference of -49, and the cash difference of 10420.83 is exactly one of these duplicate sales, so it is left over after trades waiting to settle are removed. This points to the manager entering one trade twice.

Cause `duplicate_trade`, fund `F03`, action `reverse_extra_entry`, entries M4, M5, C4

## Case 3: Right

**Right answer (B02):** The 2-for-1 split in F04 was not applied in the manager's books. Add 2,130 units. No cash moves.

**Claude:** The difference is in F04 units: the manager shows 2130 and the custodian shows 4260, so manager minus custodian is -2130, and nothing is left over after trades waiting to settle. The custodian recorded a 2130-unit split for F04 on 2026-11-06 (C2), while the manager's F04 balance stayed at 2130 units, so the manager most likely did not record that split.

Cause `missed_split`, fund `F04`, action `record_missing_entry`, entries C2

## Case 4: Right

**Right answer (B02):** The 2-for-1 split in F01 was not applied in the manager's books. Add 1,030 units. No cash moves.

**Claude:** The difference is -1030 units in F01 (manager 1030 minus custodian 2060), and it is fully left over because no trade is waiting to settle. The custodian recorded a split on 2026-11-12 (C4) adding 1030 units to F01, while the manager has no matching split entry, so the manager's books are missing a split. The manager's F01 units still show 1030 on 2026-11-12, consistent with the split not being recorded.

Cause `missed_split`, fund `F01`, action `record_missing_entry`, entries C4

## Case 7: Right

**Right answer (B06):** The manager used the exchange rate from 2026-11-19. Correct the 2026-11-20 rate to 1.3749 and convert every fund again.

**Claude:** The only difference on 2026-11-20 is the USD to CAD rate: the manager used 1.3763 and the custodian used 1.3749, a difference of 0.0014 that is entirely left over after waiting-to-settle items are removed. The manager's 2026-11-20 balances use the same 1.3763 rate on every fund, and the custodian's use 1.3749, so the most likely cause is that the manager applied the wrong exchange rate. The F07 unit gap on 2026-11-19 is the M8 sale settling on 2026-11-20, which is waiting to settle and is not part of this rate difference.

Cause `wrong_rate`, fund `none`, action `correct_exchange_rate`, entries none

## Case 8: Right

**Right answer (B10):** The F10 sale made on 2026-11-30 settles on 2026-12-01. Do nothing. Follow up only if it is still open after the settlement date.

**Claude:** The cash difference of 1964.88 and the F10 unit difference of -8 both come from manager entry M18, a sale of 8 F10 units on 2026-11-30 that settles 2026-12-01. The custodian has not yet recorded it, so nothing is left over after the trade waiting to settle is removed, and the difference is expected to clear on settlement.

Cause `waiting_to_settle`, fund `F10`, action `do_nothing`, entries M18

## Case 9: Right

**Right answer (B08):** The F07 opening balance was most likely typed as 1,530 in place of 1,350. Confirm against the source document, then correct the balance.

**Claude:** F07 has a manager-minus-custodian difference of 180 units (1530 manager vs 1350 custodian), and nothing is left over because there are no trade entries on either side and this is the opening balance. The prices and exchange rates match for every fund, so the gap is in the units themselves. Swapping the second and third digits of 1350 gives 1530, so the cause is most likely a swapped-digits error in the manager's opening balance.

Cause `swapped_digits`, fund `F07`, action `confirm_and_correct_opening_balance`, entries none

## Case 10: Right

**Right answer (B10):** The F07 purchase made on 2026-11-30 settles on 2026-12-01. Do nothing. Follow up only if it is still open after the settlement date.

**Claude:** The cash difference of -6142.56 and the F07 unit difference of +67 both come from manager entry M17, a buy of 67 F07 units on 2026-11-30 that settles 2026-12-01. The custodian has not yet recorded it, so after removing trades waiting to settle nothing is left over. This is normal timing and needs no correction.

Cause `waiting_to_settle`, fund `F07`, action `do_nothing`, entries M17

## Case 12: Right

**Right answer (B01):** The F08 dividend of $812.82 is missing from the manager's books. Record the dividend.

**Claude:** The cash difference of -1878.42 is explained by M6, a F05 buy of -1065.60 that is waiting to settle (trade 2026-11-12, settles 2026-11-13). The remaining -812.82 matches custodian entry C9, an 812.82 dividend on F08 that the manager has no entry for, so the manager most likely missed this dividend. The F05 unit difference of 24 is the same M6 trade still waiting to settle.

Cause `missed_dividend`, fund `F08`, action `record_missing_entry`, entries C9

## Case 14: Right

**Right answer (B02):** The 2-for-1 split in F03 was not applied in the manager's books. Add 1,240 units. No cash moves.

**Claude:** The left-over difference is -1240 units in F03: the manager holds 1240 units and the custodian holds 2480. The custodian recorded a 1240-unit split on 2026-11-16 (C7), which the manager has no entry for, and F03's price halving from 213.73 to 107.90 is consistent with a 2-for-1 split. The cash difference of -4033.60 and the F10 unit difference of 16 are fully explained by manager entry M6, a buy that settles on 2026-11-17 and is waiting to settle, so they leave nothing over.

Cause `missed_split`, fund `F03`, action `record_missing_entry`, entries C7

## Case 15: Right

**Right answer (B08):** The F10 opening balance was most likely typed as 804 in place of 840. Confirm against the source document, then correct the balance.

**Claude:** The F10 units difference is -36 and is left over after settling trades are removed, since there are no custodian or manager entries for F10. The manager shows 804 units and the custodian shows 840, which are the same two digits swapped, so this is most likely an opening balance typed with swapped digits. The cash and F04 differences are explained by manager entry M1, a sale that settles on 2026-11-03.

Cause `swapped_digits`, fund `F10`, action `confirm_and_correct_opening_balance`, entries none

## Case 16: Right

**Right answer (B03):** The F03 sale made on 2026-11-24 was entered twice. Reverse the second entry.

**Claude:** After removing trades waiting to settle, the only thing left over is the F03 difference of -24 units and 5204.88 USD cash. The manager recorded the same F03 sale of 24 units twice (M12 and M13, both on 2026-11-24), while the custodian recorded it once (C12). The 14233.20 USD cash from the F01 sale M16 explains the rest of the cash difference and the F01 unit difference, since it settles on 2026-11-26.

Cause `duplicate_trade`, fund `F03`, action `reverse_extra_entry`, entries M12, M13, C12

## Case 17: Right

**Right answer (B01):** The F08 dividend of $951.60 is missing from the manager's books. Record the dividend.

**Claude:** The cash difference of -951.60 (manager minus custodian) is left over after trades waiting to settle are removed. The custodian recorded a dividend of 951.60 on F08 on 2026-11-17 (C10) that has no matching manager entry, so the manager most likely did not record it.

Cause `missed_dividend`, fund `F08`, action `record_missing_entry`, entries C10

## Case 19: Partly right

**Right answer (B09):** The F06 sale made on 2026-11-19 was booked to F05. Move the trade from F05 to F06. Cash is already right.

**Claude:** The 83-unit difference in F05 (manager 2327 vs custodian 2410) and F06 (manager 2164 vs custodian 2081 on 2026-11-20) is not waiting to settle. It comes from the sale of 83 units on 2026-11-19 (M12), which the manager booked to F05 but the custodian booked to F06 (C12), so the units sit in different funds on each side. The manager's F05 position matches the sale, so F05 is most likely the correct fund, but the records do not show which side posted it wrongly, so the custodian should confirm C12. The cash difference of -10095.95 is fully explained by trades waiting to settle (M13 and M14, which total -10095.95), and the F07 and F08 unit differences are also waiting to settle.

Cause `wrong_fund`, fund `F05`, action `ask_custodian`, entries M12, C12

## Case 22: Right

**Right answer (B05):** The manager's F10 price was not updated and is still the price from 2026-11-17. Load the 2026-11-18 price of $246.74 and value the holding again.

**Claude:** The only difference is the F10 price on 2026-11-18: the manager has 245.17 and the custodian has 246.74, so the difference is -1.57 and nothing is left over after settlement. The manager's 245.17 is exactly the 2026-11-17 F10 price, so the manager most likely used an earlier day's price. No F10 entry is waiting to settle, so this is not a timing issue.

Cause `old_price`, fund `F10`, action `correct_price`, entries none

## Case 23: Right

**Right answer (B07):** The custodian's monthly fee of $102.16 is missing from the manager's books. Record the fee as an expense.

**Claude:** Manager cash is 102.16 higher than custodian cash, and nothing is left over after trades waiting to settle are removed, since every manager trade settled by 2026-11-26. Custodian entry C17 is a 102.16 fee dated 2026-11-30 that has no matching manager entry, so the manager most likely did not record this fee.

Cause `missed_fee`, fund `none`, action `record_missing_entry`, entries C17

## Case 24: Right

**Right answer (B10):** The F10 sale made on 2026-11-30 settles on 2026-12-01. Do nothing. Follow up only if it is still open after the settlement date.

**Claude:** The cash difference of 6093.25 and the F10 unit difference of -25 both come from sale M18 (F10, -25 units, 6093.25 USD), which the manager recorded on its 2026-11-30 trade date. The custodian records it on settlement date 2026-12-01, so the trade is waiting to settle. Nothing is left over after that trade is removed, so no action is needed.

Cause `waiting_to_settle`, fund `F10`, action `do_nothing`, entries M18

## Case 25: Right

**Right answer (B04):** The F05 sale settled on 2026-11-23 was never entered in the manager's books. Enter the trade with its original date, 2026-11-20.

**Claude:** The left-over difference is 72 units of F05 and -3,342.96 cash, manager minus custodian. The custodian recorded a sale of 72 F05 units for 3,342.96 (C12, trade 2026-11-20, settled 2026-11-23), and the manager has no matching entry, so this is most likely a missing trade. The sign fits: the manager still holds 72 extra units and has 3,342.96 less cash than the custodian.

Cause `missing_trade`, fund `F05`, action `record_missing_entry`, entries C12

## Case 26: Right

**Right answer (B03):** The F06 sale made on 2026-11-02 was entered twice. Reverse the second entry.

**Claude:** The left-over difference of -83 units in F06 is most likely a duplicate trade: the manager has two identical sell entries (M2 and M3, each -83 units and 8172.18 USD) on 2026-11-02, while the custodian has only one (C2). The same 8172.18 USD appears in the left-over cash difference. The F08 difference of -58 units is waiting to settle (M4 settles 2026-11-04) and leaves nothing over.

Cause `duplicate_trade`, fund `F06`, action `reverse_extra_entry`, entries M2, M3, C2

## Case 27: Right

**Right answer (B01):** The F06 dividend of $561.60 is missing from the manager's books. Record the dividend.

**Claude:** The cash difference of -9589.50 splits into two parts. The -9027.90 from manager entry M4 (the 18-unit F02 buy, settling 2026-11-09) is waiting to settle, and the same buy explains the 18-unit F02 units difference. What is left over, -561.60, most likely means the manager did not record the F06 dividend of 561.60 that the custodian booked as C5.

Cause `missed_dividend`, fund `F06`, action `record_missing_entry`, entries C5

## Case 28: Right

**Right answer (B06):** The manager used the exchange rate from 2026-11-19. Correct the 2026-11-20 rate to 1.3805 and convert every fund again.

**Claude:** The only difference is the exchange rate: the manager used 1.3761 and the custodian used 1.3805 on 2026-11-20, a gap of -0.0044 that is left over because no rate-related trade is waiting to settle. The manager's 2026-11-20 balances all use 1.3761, so the rate applied to every fund is most likely the cause. Correcting the manager's rate to 1.3805 should clear the difference.

Cause `wrong_rate`, fund `none`, action `correct_exchange_rate`, entries none

## Case 29: Right

**Right answer (B04):** The F01 purchase settled on 2026-11-23 was never entered in the manager's books. Enter the trade with its original date, 2026-11-20.

**Claude:** The custodian shows a buy of 30 F01 units (C12, cash -14427.60) traded 2026-11-20 and settling 2026-11-23, which the manager has not recorded. The manager's sell of 10 F01 units (M12, cash 4798.60, traded 2026-11-23) is waiting to settle and accounts for the rest of the 40-unit gap. After the waiting trade is removed, the 30 units and 14427.60 in cash left over match C12, so the manager most likely missed this trade.

Cause `missing_trade`, fund `F01`, action `record_missing_entry`, entries C12

## Case 30: Right

**Right answer (B07):** The custodian's monthly fee of $111.48 is missing from the manager's books. Record the fee as an expense.

**Claude:** The cash difference is 111.48 (manager minus custodian), and it is left over after trades waiting to settle are removed. The custodian recorded a fee of -111.48 on 2026-11-30 (C17), which has no matching manager entry, so the manager most likely did not record this fee.

Cause `missed_fee`, fund `none`, action `record_missing_entry`, entries C17

## Case 31: Right

**Right answer (B06):** The manager used the exchange rate from 2026-11-03. Correct the 2026-11-04 rate to 1.3717 and convert every fund again.

**Claude:** The only item left over after trades waiting to settle is the exchange rate: the manager used 1.3716 on 2026-11-04 while the custodian used 1.3717, a difference of -0.0001. The cash difference of 4898.11 equals the sum of sells M2 (1702.89) and M3 (3195.22), which settle on 2026-11-05, and the F04 and F08 unit differences match those same sells, so they are waiting to settle. The wrong rate is most likely the cause of the leftover difference.

Cause `wrong_rate`, fund `none`, action `correct_exchange_rate`, entries none

## Case 32: Right

**Right answer (B05):** The manager's F06 price was not updated and is still the price from 2026-11-25. Load the 2026-11-26 price of $99.18 and value the holding again.

**Claude:** The only difference on 2026-11-26 is the F06 price: the manager has 99.69 and the custodian has 99.18, so the difference is 0.51 per unit and nothing is waiting to settle for F06. The manager's F06 price is unchanged from 2026-11-25 (99.69), so the manager most likely used the earlier day's price.

Cause `old_price`, fund `F06`, action `correct_price`, entries none

## Case 34: Right

**Right answer (B09):** The F07 sale made on 2026-11-11 was booked to F04. Move the trade from F04 to F07. Cash is already right.

**Claude:** The manager booked trade M8, a sale of 40 units, to F04 on 2026-11-11, while the custodian booked the same sale (C8) to F07. That leaves F04 at -40 and F07 at +40 (manager minus custodian), and neither difference is a waiting-to-settle item since the trade settled on 2026-11-12. The records most likely point to a wrong-fund booking, with the trade belonging to F07.

Cause `wrong_fund`, fund `F07`, action `move_trade_to_right_fund`, entries M8, C8

## Case 36: Right

**Right answer (B08):** The F06 opening balance was most likely typed as 2,800 in place of 2,080. Confirm against the source document, then correct the balance.

**Claude:** The F06 opening units differ by 720, with the manager at 2800 and the custodian at 2080, and there are no trade entries on either side to explain it. The manager's figure is the custodian's figure with its last two digits swapped, so the manager's opening balance was most likely typed with swapped digits.

Cause `swapped_digits`, fund `F06`, action `confirm_and_correct_opening_balance`, entries none

## Case 37: Right

**Right answer (B07):** The custodian's monthly fee of $115.62 is missing from the manager's books. Record the fee as an expense.

**Claude:** Manager cash is 115.62 higher than custodian cash, and nothing is left over after trades waiting to settle are removed. The custodian recorded a fee of -115.62 on 2026-11-30 (C17), and the manager has no matching fee entry, so the manager most likely missed this fee.

Cause `missed_fee`, fund `none`, action `record_missing_entry`, entries C17

## Case 38: Right

**Right answer (B05):** The manager's F07 price was not updated and is still the price from 2026-11-23. Load the 2026-11-24 price of $90.39 and value the holding again.

**Claude:** The only difference is the F07 price on 2026-11-24, where the manager is 90.12 and the custodian is 90.39, a difference of -0.27 with nothing left over after waiting-to-settle trades are removed. The manager's F07 price is unchanged from 2026-11-23 (90.12), which suggests it used the earlier day's price, so this is most likely old_price. No F07 entry is involved, so no entry IDs are cited.

Cause `old_price`, fund `F07`, action `correct_price`, entries none

## Case 40: Right

**Right answer (B09):** The F04 purchase made on 2026-11-19 was booked to F08. Move the trade from F08 to F04. Cash is already right.

**Claude:** The difference is manager minus custodian: F04 is -21 units and F08 is +21 units, with nothing left over after trades waiting to settle are removed. The manager's entry M13 buys 21 units in F08 on 2026-11-19, while the custodian's C13 records the same 21-unit buy in F04 with the same cash amount, settling 2026-11-20. This most likely means the trade was booked to the wrong fund, with F04 as the fund it should have been booked to.

Cause `wrong_fund`, fund `F04`, action `move_trade_to_right_fund`, entries M13, C13
