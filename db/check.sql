SELECT (SELECT count(*) FROM authors) AS authors, (SELECT count(*) FROM books) AS books,
       (SELECT count(*) FROM genres) AS genres, (SELECT count(*) FROM book_genres) AS book_genres,
       (SELECT count(*) FROM users) AS users, (SELECT count(*) FROM profiles) AS profiles,
       (SELECT count(*) FROM loans) AS loans;

SELECT count(*) FILTER (WHERE returned_at IS NOT NULL) AS returned,
       count(*) FILTER (WHERE returned_at IS NULL) AS active,
       count(*) FILTER (WHERE returned_at IS NULL AND due_date < CURRENT_DATE) AS overdue
FROM loans;

-- All counters below must be zero.
SELECT count(*) FILTER (WHERE NOT EXISTS
           (SELECT FROM book_genres WHERE book_id = b.id AND is_primary)) AS missing_genre,
       count(*) FILTER (WHERE total_copies < (SELECT sum(copies) FROM loans
           WHERE book_id = b.id AND returned_at IS NULL)) AS overbooked,
       count(*) FILTER (WHERE (SELECT sum(substr(isbn,i,1)::int *
           CASE WHEN i % 2 = 1 THEN 1 ELSE 3 END) FROM generate_series(1,13) i) % 10 <> 0) AS bad_isbn
FROM books b;
