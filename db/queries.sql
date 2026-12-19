-- 1. Каталог со всеми жанрами издания.
SELECT b.id, b.title, a.name, string_agg(g.code, ', ' ORDER BY bg.is_primary DESC, g.code) AS genres
FROM books b JOIN authors a ON a.id = b.author_id
JOIN book_genres bg ON bg.book_id = b.id JOIN genres g ON g.id = bg.genre_id
GROUP BY b.id, a.id ORDER BY b.id;

-- 2. Поиск без учёта регистра по автору или заглавию.
SELECT b.title, a.name FROM books b JOIN authors a ON a.id = b.author_id
WHERE b.title ILIKE '%wells%' OR a.name ILIKE '%wells%' ORDER BY b.title, b.id;

-- 3. Книги, которые можно выдать сегодня.
SELECT b.title, b.total_copies - coalesce(sum(l.copies),0) AS free
FROM books b LEFT JOIN loans l ON l.book_id = b.id AND l.returned_at IS NULL
WHERE b.enabled GROUP BY b.id
HAVING b.total_copies > coalesce(sum(l.copies),0) ORDER BY b.id;

-- 4. Спрос на каждую книгу за всё время, включая нулевой.
SELECT b.title, count(l.id) AS loans, coalesce(sum(l.copies),0) AS copies_issued,
       count(DISTINCT l.user_id) AS readers
FROM books b LEFT JOIN loans l ON l.book_id = b.id
GROUP BY b.id ORDER BY loans DESC, b.id;

-- 5. Открытые выдачи в порядке наступления срока возврата.
SELECT u.email, b.title, l.copies, l.due_date FROM loans l
JOIN users u ON u.id = l.user_id JOIN books b ON b.id = l.book_id
WHERE l.returned_at IS NULL ORDER BY l.due_date, l.id;

-- 6. Очередь напоминаний с длительностью просрочки.
SELECT u.email, b.title, l.due_date, CURRENT_DATE - l.due_date AS days_late
FROM loans l JOIN users u ON u.id = l.user_id JOIN books b ON b.id = l.book_id
WHERE l.returned_at IS NULL AND l.due_date < CURRENT_DATE ORDER BY l.due_date, l.id;

-- 7. История читателя №1, начиная с последней выдачи.
SELECT b.title, l.issued_at, l.due_date, l.returned_at
FROM loans l JOIN books b ON b.id = l.book_id
WHERE l.user_id = 1 ORDER BY l.issued_at DESC, l.id;

-- 8. Три самых востребованных автора по числу выдач.
SELECT a.name, count(*) AS loans FROM authors a
JOIN books b ON b.author_id = a.id JOIN loans l ON l.book_id = b.id
GROUP BY a.id ORDER BY loans DESC, a.id LIMIT 3;

-- 9. Читатели, ещё не бравшие книги.
SELECT u.email, p.reader_name FROM users u LEFT JOIN profiles p ON p.user_id = u.id
LEFT JOIN loans l ON l.user_id = u.id
WHERE u.role = 'reader' AND l.id IS NULL ORDER BY u.id;

-- 10. Размер фонда и средняя оценка по жанрам.
SELECT g.code, count(b.id) AS titles, coalesce(sum(b.total_copies),0) AS stock,
       round(avg(b.rating),2) AS mean_rating
FROM genres g LEFT JOIN book_genres bg ON bg.genre_id = g.id
LEFT JOIN books b ON b.id = bg.book_id GROUP BY g.id ORDER BY g.code;

-- 11. Книги, которые выдавались как минимум дважды.
SELECT b.title, count(*) AS loans FROM books b JOIN loans l ON l.book_id = b.id
GROUP BY b.id HAVING count(*) >= 2 ORDER BY loans DESC, b.id;

-- 12. Вторая страница каталога по пять книг с разрешением совпадений названия.
SELECT id, title, year FROM books ORDER BY title, id LIMIT 5 OFFSET 5;
