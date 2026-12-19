import { Link, useNavigate, useSearchParams } from 'react-router';
import { inventory } from '../../api/library';
import { issueLoan } from '../../api/loans';
import { errorMessage } from '../../api/client';
import { useAuth } from '../../features/auth/model/auth-context';
import { LoanForm } from '../../features/loans/ui/LoanForm';
import { day } from '../../features/loans/model/checkout';
import { useFetch } from '../../shared/lib/useFetch';
import { ErrorBox } from '../../shared/ui/ErrorBox';

export function LoanPage() {
  const [params] = useSearchParams();
  const { user } = useAuth();
  const navigate = useNavigate();
  const { request, retry } = useFetch(inventory, { describeError: errorMessage });
  const books = request.status === 'success' ? request.data.filter(b => b.available) : [];
  const id = params.get('bookId');
  const selected = books.find(book => String(book.id) === id);
  return <main className="site-main loan-page">
    <h1 className="page-title">Выдача книги</h1>
    {request.status === 'loading' && <p role="status">Загрузка книг…</p>}
    {request.status === 'error' && <ErrorBox message={request.message} onRetry={retry} />}
    {request.status === 'success' && <>
      {id && !selected && <p role="alert">Эта книга сейчас недоступна.</p>}
      {books.length ? <LoanForm books={books} initialValues={{
        bookId: selected ? String(selected.id) : '', dueDate: day(14), copies: 1, note: '', reader: '', agree: false,
      }} onSave={async values => {
        await issueLoan(values, user?.role === 'librarian');
        await navigate('/loans', { replace: true });
      }} /> : <p>Нет доступных книг.</p>}
    </>}
    <Link to="/books">В каталог</Link>
  </main>;
}
