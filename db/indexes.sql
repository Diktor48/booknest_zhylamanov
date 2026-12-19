CREATE INDEX loans_open_due_idx ON loans (due_date, id) WHERE returned_at IS NULL;
CREATE INDEX loans_reader_history_idx ON loans (user_id, issued_at DESC, id);
ANALYZE loans;
