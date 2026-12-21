-- Synthetic interview exercise. Amounts in cents. Predict which error survives a totals check.
CREATE TEMP TABLE imported(store TEXT, receipt INTEGER, line INTEGER, amount INTEGER);
INSERT INTO imported VALUES ('A',11,1,700),('B',12,1,900);
CREATE TEMP TABLE live AS SELECT * FROM imported;
UPDATE live SET store = CASE store WHEN 'A' THEN 'B' ELSE 'A' END;
CREATE TEMP VIEW differences AS
WITH keys AS (SELECT store,receipt,line FROM imported UNION SELECT store,receipt,line FROM live)
SELECT k.*, i.amount AS cached, l.amount AS current_value
FROM keys k LEFT JOIN imported i USING(store,receipt,line)
LEFT JOIN live l USING(store,receipt,line)
WHERE i.amount IS NOT l.amount;
CREATE TEMP VIEW totals AS SELECT
 (SELECT sum(amount) FROM imported) AS cached_total,
 (SELECT sum(amount) FROM live) AS live_total;
SELECT '10:00 swapped stores', * FROM totals;
SELECT * FROM differences ORDER BY store,receipt,line;
-- Undo the swap. Change one amount at 10:05.
UPDATE live SET store = CASE receipt WHEN 11 THEN 'A' ELSE 'B' END;
UPDATE live SET amount=750 WHERE receipt=11;
SELECT '10:10 before refresh', * FROM totals;
SELECT * FROM differences;
DELETE FROM imported;
INSERT INTO imported SELECT * FROM live;
SELECT '10:10 after refresh', * FROM totals;
SELECT count(*) AS remaining_differences FROM differences;
