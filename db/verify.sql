-- psql: each invalid statement runs in an isolated transaction.
\set ON_ERROR_STOP off
BEGIN;
INSERT INTO users (id,email) OVERRIDING SYSTEM VALUE VALUES (-1,'member1@example.org');
\echo SQLSTATE :SQLSTATE
ROLLBACK;
BEGIN;
INSERT INTO profiles (user_id,reader_name) VALUES (-1,'Unknown Reader');
\echo SQLSTATE :SQLSTATE
ROLLBACK;
BEGIN;
INSERT INTO loans (book_id,user_id,copies,due_date) VALUES (1,1,4,CURRENT_DATE + 14);
\echo SQLSTATE :SQLSTATE
ROLLBACK;
\set ON_ERROR_STOP on
SELECT (SELECT count(*) FROM users WHERE id = -1) AS invalid_users,
       (SELECT count(*) FROM profiles WHERE user_id = -1) AS invalid_profiles,
       (SELECT count(*) FROM loans WHERE copies > 3) AS invalid_loans;

CREATE TEMP TABLE transaction_demo (value text);
BEGIN;
INSERT INTO transaction_demo VALUES ('committed');
COMMIT;
SELECT * FROM transaction_demo;
BEGIN;
INSERT INTO transaction_demo VALUES ('pending');
SELECT * FROM transaction_demo;
ROLLBACK;
SELECT * FROM transaction_demo;
DROP TABLE transaction_demo;
