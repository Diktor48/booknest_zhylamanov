GRANT USAGE ON SCHEMA public TO booknest9_api;
GRANT SELECT, INSERT, UPDATE, DELETE ON books, authors, book_genres TO booknest9_api;
GRANT SELECT ON genres, users TO booknest9_api;
GRANT INSERT (email, password_hash, is_active) ON users TO booknest9_api;
GRANT SELECT, INSERT, UPDATE (returned_at) ON loans TO booknest9_api;
GRANT USAGE ON SEQUENCE books_id_seq, authors_id_seq, users_id_seq TO booknest9_api;
