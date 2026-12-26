-- Compare the manager's books with the custodian's records, for every case.
--
-- The rule:  break = (manager - custodian) - trades waiting to settle

-- STEP 1. Load the files. The * reads every case at once. The case number and
-- the side come from the last two folders in the file's path.
CREATE TABLE cash AS
SELECT
    regexp_extract(filename, '(case_[0-9]+)/(manager|custodian)/', 1) AS case_id,
    regexp_extract(filename, '(case_[0-9]+)/(manager|custodian)/', 2) AS side,
    date,
    cash_usd
FROM read_csv(
    getvariable('cases') || '/*/*/cash.csv',
    filename = true,
    columns = {'date': 'DATE', 'cash_usd': 'DECIMAL(18,4)'}
);

CREATE TABLE positions AS
SELECT
    regexp_extract(filename, '(case_[0-9]+)/(manager|custodian)/', 1) AS case_id,
    regexp_extract(filename, '(case_[0-9]+)/(manager|custodian)/', 2) AS side,
    date,
    fund,
    units,
    price_usd,
    usd_to_cad
FROM read_csv(
    getvariable('cases') || '/*/*/positions.csv',
    filename = true,
    columns = {
        'date': 'DATE', 'fund': 'VARCHAR', 'units': 'DECIMAL(18,4)',
        'price_usd': 'DECIMAL(18,4)', 'value_usd': 'DECIMAL(18,4)',
        'usd_to_cad': 'DECIMAL(18,4)', 'value_cad': 'DECIMAL(18,4)'
    }
);

CREATE TABLE manager_entries AS
SELECT
    regexp_extract(filename, '(case_[0-9]+)/(manager|custodian)/', 1) AS case_id,
    trade_date,
    settle_date,
    fund,
    units,
    cash_usd
FROM read_csv(
    getvariable('cases') || '/*/manager/entries.csv',
    filename = true,
    columns = {
        'entry': 'INTEGER', 'kind': 'VARCHAR', 'trade_date': 'DATE', 'settle_date': 'DATE',
        'fund': 'VARCHAR', 'units': 'DECIMAL(18,4)', 'cash_usd': 'DECIMAL(18,4)'
    }
);

-- STEP 2. For each day, list the trades the manager has made that have not
-- reached their settlement date.
CREATE TABLE waiting AS
SELECT
    days.case_id,
    days.date,
    e.fund,
    e.units,
    e.cash_usd
FROM (SELECT DISTINCT case_id, date FROM cash) AS days
JOIN manager_entries AS e
    ON e.case_id = days.case_id
    AND e.trade_date <= days.date
    AND days.date < e.settle_date;

-- STEP 3. Put the two sides next to each other: one row for each day and each
-- thing we compare.
CREATE TABLE daily AS
WITH both_positions AS (
    SELECT
        m.case_id,
        m.date,
        m.fund,
        m.units AS manager_units,
        c.units AS custodian_units,
        m.price_usd AS manager_price,
        c.price_usd AS custodian_price,
        m.usd_to_cad AS manager_rate,
        c.usd_to_cad AS custodian_rate
    FROM positions AS m
    JOIN positions AS c USING (case_id, date, fund)
    WHERE m.side = 'manager' AND c.side = 'custodian'
),

compared AS (
    SELECT
        case_id, date, 'units' AS field, fund,
        manager_units AS manager, custodian_units AS custodian
    FROM both_positions

    UNION ALL
    SELECT case_id, date, 'price', fund, manager_price, custodian_price
    FROM both_positions

    -- Each side uses one rate a day, so DISTINCT keeps one row instead of ten.
    UNION ALL
    SELECT DISTINCT case_id, date, 'rate', '', manager_rate, custodian_rate
    FROM both_positions

    UNION ALL
    SELECT m.case_id, m.date, 'cash', '', m.cash_usd, c.cash_usd
    FROM cash AS m
    JOIN cash AS c USING (case_id, date)
    WHERE m.side = 'manager' AND c.side = 'custodian'
),

waiting_totals AS (
    SELECT case_id, date, 'units' AS field, fund, sum(units) AS waiting
    FROM waiting
    GROUP BY case_id, date, fund

    UNION ALL
    SELECT case_id, date, 'cash', '', sum(cash_usd)
    FROM waiting
    GROUP BY case_id, date
)

SELECT
    case_id,
    date,
    field,
    fund,
    manager,
    custodian,
    manager - custodian AS difference,
    coalesce(waiting, 0) AS waiting,
    manager - custodian - coalesce(waiting, 0) AS break_amount
FROM compared
LEFT JOIN waiting_totals USING (case_id, date, field, fund);

-- STEP 4. A break shows up again every day until it is fixed. Group those days
-- so that each break is one line, with the day it was first seen.
CREATE TABLE breaks AS
SELECT
    case_id,
    field,
    fund,
    break_amount AS amount,
    min(date) AS first_seen,
    max(date) AS last_seen,
    count(*) AS days_open
FROM daily
WHERE break_amount <> 0
GROUP BY case_id, field, fund, break_amount;
