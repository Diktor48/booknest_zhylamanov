-- A temporary table shadows public.loans only for this transaction.
BEGIN;
CREATE TEMP TABLE loans (LIKE public.loans INCLUDING DEFAULTS);
ALTER TABLE pg_temp.loans ADD PRIMARY KEY (id);
INSERT INTO pg_temp.loans (user_id, book_id, issued_at, due_date, returned_at)
SELECT 1 + n % 10000, 1 + n % 30, CURRENT_DATE - (n % 365) - 10,
       CURRENT_DATE - (n % 365) + 4,
       CASE WHEN n % 100 <> 0 THEN CURRENT_DATE - (n % 365) END
FROM generate_series(1,100000) n;
\echo BEFORE
\ir plans.sql
\echo AFTER
\ir indexes.sql
\ir plans.sql
ROLLBACK;
