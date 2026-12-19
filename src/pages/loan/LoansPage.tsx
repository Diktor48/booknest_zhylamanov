import { useState } from 'react';
import { Link } from 'react-router';
import { ApiError, errorMessage } from '../../api/client';
import { listLoans, returnLoan } from '../../api/loans';
import { useFetch } from '../../shared/lib/useFetch';
import { ErrorBox } from '../../shared/ui/ErrorBox';
import { useAuth } from '../../features/auth/model/auth-context';
import { Button } from '../../shared/ui/Button';

export function LoansPage() {
  const { user } = useAuth();
  const staff = user?.role === 'librarian';
  const { request, retry } = useFetch(listLoans, { describeError: errorMessage });
  const data = request.status === 'success' ? request.data : null;
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');

  async function close(id: string) {
    if (busy) return;
    setBusy(true);
    setError('');
    try {
      await returnLoan(id);
      retry();
    } catch (err) {
      setError(err instanceof ApiError && err.status === 409 ? 'Эта книга уже возвращена.' : errorMessage(err));
    } finally {
      setBusy(false);
    }
  }

  const active = data?.records.filter(row => !row.returned_at) ?? [];
  const history = data?.records.filter(row => row.returned_at) ?? [];
  return <main className="site-main loan-desk">
    <h1 className="page-title">{staff ? 'Все выдачи' : 'Мои выдачи'}</h1>
    {error && <p role="alert" className="form__error">{error}</p>}
    <Link to="/loans/new">Оформить выдачу</Link>
    {request.status === 'loading' && <p role="status">Загрузка выдач…</p>}
    {request.status === 'error' && <ErrorBox message={request.message} onRetry={retry} />}
    {data && <>
      {!data.records.length && <p>Выдач пока нет.</p>}
      {[active, history].map((group, index) => <section key={index}>
        <h2 className="section-title">{index ? 'Возвращены' : 'На руках'} · {group.length}</h2>
        {group.map(row => <article key={row.id} className="desk-row">
          <div><strong><Link to={`/books/${row.book_id}`}>{data.books.find(book => book.id === row.book_id)?.title ?? 'Книга №' + row.book_id}</Link></strong>
            <Link to={'/loans/' + row.id}>Подробности</Link>
            <p>{staff && 'Читатель №' + row.user_id + ' · '}{row.copies} экз. · {row.returned_at
              ? 'Возвращено ' + row.returned_at : 'Вернуть до ' + row.due_date}</p>
          </div>
          {!row.returned_at && <Button disabled={busy} onClick={() => close(row.id)}>
            Вернуть
          </Button>}
        </article>)}
      </section>)}
    </>}
  </main>;
}
