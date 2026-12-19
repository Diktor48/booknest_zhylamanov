import { Link, useParams } from 'react-router';
import { useLoan } from '../../features/loans/model/useLoan';
import { ErrorBox } from '../../shared/ui/ErrorBox';

export function LoanDetailsPage() {
  const { loanId } = useParams();
  const { request, retry } = useLoan(loanId);
  const loan = request.status === 'success' ? request.data : null;
  return <main className="site-main">
    <h1 className="page-title">Выдача книги</h1>
    {request.status === 'loading' && <p role="status">Загрузка…</p>}
    {request.status === 'error' && <ErrorBox message={request.message} onRetry={retry} />}
    {loan && <section>
      <Link to={'/books/' + loan.book_id}>Книга №{loan.book_id}</Link>
      <p>Выдано {loan.issued_at} · {loan.copies} экз.</p>
      <p>{loan.returned_at ? 'Возвращено ' + loan.returned_at : 'Вернуть до ' + loan.due_date}</p>
      <p>{loan.note}</p>
    </section>}
    <Link to="/loans">К выдачам</Link>
  </main>;
}
