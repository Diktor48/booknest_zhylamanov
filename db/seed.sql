-- Run once on a fresh schema. ISBNs are synthetic, with valid ISBN-13 checksums.
BEGIN;
INSERT INTO authors (name, bio) VALUES
    ('H. G. Wells', 'English novelist and historian.'),
    ('Charles Dickens', 'Victorian novelist.'),
    ('William Shakespeare', 'English poet and playwright.'),
    ('Isaac Asimov', 'American science fiction writer.'),
    ('Donald Knuth', 'Computer scientist and creator of TeX.');

INSERT INTO genres (code, name) VALUES
    ('scifi', 'Science fiction'), ('history', 'History'), ('poetry', 'Poetry'),
    ('cs', 'Computer science'), ('classic', 'Classics');

INSERT INTO books (author_id, title, isbn, year, rating, total_copies) VALUES
    (1, 'The Time Machine', '9780000081018', 1895, 3.8, 1),
    (1, 'The War of the Worlds', '9780000081025', 1898, 3.9, 2),
    (1, 'The Invisible Man', '9780000081032', 1897, 4.0, 3),
    (1, 'The Island of Doctor Moreau', '9780000081049', 1896, 4.1, 4),
    (1, 'The First Men in the Moon', '9780000081056', 1901, 4.2, 5),
    (1, 'The Outline of History', '9780000081063', 1920, 4.3, 1),
    (2, 'Oliver Twist', '9780000081070', 1838, 4.4, 2),
    (2, 'David Copperfield', '9780000081087', 1850, 4.5, 3),
    (2, 'Great Expectations', '9780000081094', 1861, 4.6, 4),
    (2, 'A Tale of Two Cities', '9780000081100', 1859, 4.7, 5),
    (2, 'Bleak House', '9780000081117', 1853, 4.8, 1),
    (2, 'Hard Times', '9780000081124', 1854, 4.9, 2),
    (3, 'Sonnets', '9780000081131', 1609, 3.8, 3),
    (3, 'Venus and Adonis', '9780000081148', 1593, 3.9, 4),
    (3, 'The Rape of Lucrece', '9780000081155', 1594, 4.0, 5),
    (3, 'Hamlet', '9780000081162', 1603, 4.1, 1),
    (3, 'Henry V', '9780000081179', 1600, 4.2, 2),
    (3, 'Richard III', '9780000081186', 1597, 4.3, 3),
    (4, 'Foundation', '9780000081193', 1951, 4.4, 4),
    (4, 'Foundation and Empire', '9780000081209', 1952, 4.5, 5),
    (4, 'Second Foundation', '9780000081216', 1953, 4.6, 1),
    (4, 'I, Robot', '9780000081223', 1950, 4.7, 2),
    (4, 'The Caves of Steel', '9780000081230', 1954, 4.8, 3),
    (4, 'The Robots of Dawn', '9780000081247', 1983, 4.9, 4),
    (5, 'Fundamental Algorithms', '9780000081254', 1968, 3.8, 5),
    (5, 'Seminumerical Algorithms', '9780000081261', 1969, 3.9, 1),
    (5, 'Sorting and Searching', '9780000081278', 1973, 4.0, 2),
    (5, 'The TeXbook', '9780000081285', 1984, 4.1, 3),
    (5, 'The METAFONTbook', '9780000081292', 1986, 4.2, 4),
    (5, 'Literate Programming', '9780000081308', 1992, NULL, 5);

INSERT INTO book_genres (book_id, genre_id, is_primary)
SELECT id, CASE WHEN id = 6 THEN 2 WHEN id BETWEEN 13 AND 15 THEN 3
                WHEN author_id IN (1,4) THEN 1 WHEN author_id = 5 THEN 4 ELSE 5 END, true
FROM books;

INSERT INTO book_genres (book_id, genre_id) VALUES
    (1,5), (2,5), (10,2), (13,5), (17,2), (18,2), (19,5);

INSERT INTO users (email, role)
SELECT 'member' || n || '@example.org',
       CASE n WHEN 10 THEN 'admin' WHEN 9 THEN 'librarian' ELSE 'reader' END
FROM generate_series(1,10) AS s(n) ORDER BY n;

INSERT INTO profiles (user_id, reader_name) VALUES
    (1,'Ada Vale'), (2,'Max Reed'), (3,'Dana Lake'), (4,'Leo Ash'), (5,'Mira Moss'),
    (6,'Eli Pine'), (7,'Ari Moon'), (8,'Nora Blue'), (9,'Sam Field'), (10,'Alex West');

INSERT INTO loans (user_id, book_id, issued_at, due_date, returned_at, copies)
SELECT reader, book, CURRENT_DATE - age_days, CURRENT_DATE - age_days + 14,
       CURRENT_DATE - back_days, qty
FROM (VALUES
    (1,1,60,52,1), (2,2,57,40,1), (3,7,54,45,2), (4,10,50,39,1),
    (5,13,45,40,1), (6,19,43,30,2), (7,25,42,27,1), (1,19,38,29,1),
    (2,22,33,20,1), (3,28,30,24,1), (4,1,26,17,1), (5,8,24,13,1),
    (1,1,21,NULL,1), (2,7,19,NULL,2), (3,19,16,NULL,1), (4,25,14,NULL,3),
    (5,2,11,NULL,1), (6,13,8,NULL,1), (7,19,5,NULL,2), (1,30,2,NULL,1)
) AS sample(reader, book, age_days, back_days, qty);
COMMIT;
