import { Link, useParams } from 'react-router';
import { ApiError } from '../../api/client';
import { isWorkId } from '../../api/books';
import { loanBookOptions } from '../../features/loans/model/book-options';
import { useLoan } from '../../features/loans/model/useLoan';
import { ErrorBox } from '../../shared/ui/ErrorBox';
import { Spinner } from '../../shared/ui/Spinner';
import { NotFoundPage } from '../not-found/NotFoundPage';

export function LoanDetailsPage() {
  const { bookId } = useParams();
  const { request, retry } = useLoan(bookId);
  if (request.status === 'empty' ||
    (request.status === 'error' && request.error instanceof ApiError && request.error.status === 404)) {
    return <NotFoundPage message="Запись о выдаче не найдена." />;
  }

  const record = request.status === 'success' ? request.data : null;
  const book = record && loanBookOptions([], record.values.bookId).find(option => option.id === record.values.bookId);
  return <main className="site-main loan-page">
    <h1 className="page-title">Запись о выдаче</h1>
    {request.status === 'loading' && <Spinner message="Загрузка записи…" />}
    {request.status === 'error' && <ErrorBox message={request.message} onRetry={retry} />}
    {record && <section className="book__specs" aria-label="Данные выдачи">
      <dl className="specs">
        <dt className="specs__term">Читатель</dt><dd className="specs__value">{record.values.readerName}</dd>
        <dt className="specs__term">Книга</dt><dd className="specs__value">
          {isWorkId(record.values.bookId) ? <Link to={`/books/${record.values.bookId}`}>{book?.title}</Link> : book?.title}
        </dd>
        <dt className="specs__term">Дата выдачи</dt><dd className="specs__value">{record.values.issuedAt}</dd>
        <dt className="specs__term">Дата возврата</dt><dd className="specs__value">{record.values.dueDate}</dd>
        <dt className="specs__term">Экземпляры</dt><dd className="specs__value">{record.values.copies}</dd>
        {record.values.note && <><dt className="specs__term">Примечание</dt><dd className="specs__value">{record.values.note}</dd></>}
      </dl>
      <p><Link to={`/books/${record.id}/edit`}>Редактировать запись</Link></p>
    </section>}
    <p><Link to="/books">Вернуться в каталог</Link></p>
  </main>;
}
