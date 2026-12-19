import { useNavigate, useParams, useSearchParams } from 'react-router';
import { isWorkId } from '../../api/books';
import { ApiError } from '../../api/client';
import { saveLoan } from '../../api/loans';
import { loanBookOptions } from '../../features/loans/model/book-options';
import { useLoan } from '../../features/loans/model/useLoan';
import { LoanForm } from '../../features/loans/ui/LoanForm';
import type { Book } from '../../shared/model/books';
import type { LoanValues } from '../../shared/model/loans';
import { ErrorBox } from '../../shared/ui/ErrorBox';
import { Spinner } from '../../shared/ui/Spinner';
import { NotFoundPage } from '../not-found/NotFoundPage';

interface LoanPageProps {
  mode: 'create' | 'edit';
  wishlist: Book[];
}

export function LoanPage({ mode, wishlist }: LoanPageProps) {
  const { bookId } = useParams();
  const [params] = useSearchParams();
  const navigate = useNavigate();
  const edit = mode === 'edit';
  const { request, retry } = useLoan(edit ? bookId : undefined);
  const requestedBook = params.get('bookId');
  const initial: LoanValues = {
    readerName: '', email: '', phone: '', bookId: isWorkId(requestedBook) ? requestedBook : '',
    issuedAt: '', dueDate: '', copies: 1, note: '', agree: false,
  };
  if (edit && (request.status === 'empty' ||
    (request.status === 'error' && request.error instanceof ApiError && request.error.status === 404))) {
    return <NotFoundPage message="Запись о выдаче не найдена." />;
  }

  const record = request.status === 'success' ? request.data : null;
  const values = record?.values ?? initial;
  const books = loanBookOptions(wishlist, values.bookId);
  async function handleSave(next: LoanValues) {
    const saved = await saveLoan(next, record?.id);
    navigate(`/books/${saved.id}`, { replace: true });
  }

  return <main className="site-main loan-page">
    <h1 className="page-title">{edit ? 'Редактирование выдачи' : 'Выдача книги'}</h1>
    {edit && request.status === 'loading' && <Spinner message="Загрузка записи…" />}
    {edit && request.status === 'error' && <ErrorBox message={request.message} onRetry={retry} />}
    {(!edit || record) && <LoanForm key={record?.id ?? values.bookId} mode={mode} initialValues={values} books={books} onSave={handleSave} />}
  </main>;
}
