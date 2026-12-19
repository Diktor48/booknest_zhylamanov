GRANT USAGE ON SCHEMA public TO booknest_api;
GRANT SELECT, INSERT, UPDATE, DELETE ON books, authors, book_genres TO booknest_api;
GRANT SELECT ON genres, users TO booknest_api;
GRANT SELECT, INSERT ON loans TO booknest_api;
GRANT USAGE ON SEQUENCE books_id_seq, authors_id_seq TO booknest_api;
