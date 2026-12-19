ANALYZE loans;
EXPLAIN ANALYZE SELECT id, due_date FROM loans
WHERE returned_at IS NULL AND due_date < CURRENT_DATE ORDER BY due_date, id;

EXPLAIN ANALYZE SELECT id, issued_at FROM loans
WHERE user_id = 1 ORDER BY issued_at DESC, id;
