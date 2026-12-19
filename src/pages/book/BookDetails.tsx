import { useAuth } from '../../features/auth/model/auth-context';
import { ApiError } from '../../api/client';
import { useBookDetails } from '../../features/books/model/useBookDetails';
import type { Book } from '../../shared/model/books';
import { Badge } from '../../shared/ui/Badge';
import { BookCover } from '../../features/books/ui/BookCover';
import { Button } from '../../shared/ui/Button';
import { ErrorBox } from '../../shared/ui/ErrorBox';
import { Spinner } from '../../shared/ui/Spinner';
import { NotFoundPage } from '../not-found/NotFoundPage';

interface BookDetailsProps { wishlist: Book[]; onToggle: (book: Book) => void }

export function BookDetails({ wishlist, onToggle }: BookDetailsProps) {
  const { user } = useAuth();
  const { bookId: id } = useParams();
  const { request, retry } = useBookDetails(id ?? null);
  if (request.status === 'empty' ||
    (request.status === 'error' && request.error instanceof ApiError && request.error.status === 404)) {
    return <NotFoundPage message="Книга не найдена. Проверьте адрес или выберите другое произведение в каталоге." />;
  }
  const book = request.status === 'success' ? request.data : null;
  const selected = wishlist.some(item => item.id === id);
  return <main className="site-main book-page">
    <nav className="breadcrumbs" aria-label="Хлебные крошки"><ol className="breadcrumbs__list">
      <li className="breadcrumbs__item"><Link to="/books">Каталог</Link></li>
      <li className="breadcrumbs__item" aria-current="page">{book?.title ?? 'Карточка книги'}</li>
    </ol></nav>
    <h1 className="page-title">{book?.title ?? 'Карточка книги'}</h1>
    <section aria-label="Данные книги" aria-busy={request.status === 'loading'} data-status={request.status}>
      {request.status === 'loading' && <Spinner message="Загрузка книги…" />}
      {request.status === 'error' && <ErrorBox message={request.message} onRetry={retry} />}
      {book && <article className="book">
        <figure className="book__cover"><BookCover book={book} className="book__cover-img" />
          <figcaption className="book__caption">ISBN {book.isbn}</figcaption>
        </figure>
        <section className="book__specs" aria-labelledby="specs-title">
          <h2 className="section-title" id="specs-title">Характеристики</h2>
          <dl className="specs">
            <dt className="specs__term">Автор</dt><dd className="specs__value">{book.author}</dd>
            <dt className="specs__term">Первое издание</dt><dd className="specs__value">{book.year ?? 'Не указан'}</dd>
            <dt className="specs__term">Рейтинг</dt><dd className="specs__value">{book.rating === null ? 'Не указан' : `${book.rating.toFixed(1)} из 5`}</dd>
            <dt className="specs__term">Выдача</dt><dd className="specs__value"><Badge tone={book.available ? 'positive' : 'normal'}>
              {!book.accessKnown ? 'Доступность не указана' : book.available ? 'Доступна для выдачи' : 'Сейчас недоступна'}
            </Badge></dd>
            <dt className="specs__term">Жанры</dt><dd className="specs__value">{book.subjects.join(', ') || 'Не указаны'}</dd>
          </dl>
          <Button className="book-card__wish" aria-pressed={selected} onClick={() => onToggle(book)}>{selected ? 'В моём списке' : 'Хочу прочитать'}</Button>
          {book.available && <p><Link to={`/loans/new?bookId=${book.id}`}>Оформить выдачу</Link></p>}
          {user?.role === 'librarian' && <p><Link to={`/books/${book.id}/edit`}>Редактировать книгу</Link></p>}
        </section>
        <section className="book__description" aria-labelledby="desc-title">
          <h2 className="section-title" id="desc-title">Описание</h2>
          <p className="book__description-text">{book.description}</p>
        </section>
      </article>}
      {request.status !== 'success' && <p><Link to="/books">Вернуться в каталог</Link></p>}
    </section>
  </main>;
}
import { Link, useParams } from 'react-router';
