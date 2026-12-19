import { Link } from 'react-router';

export function NotFoundPage({ message = 'Такого адреса в BookNest нет.' }: { message?: string }) {
  return <main className="site-main">
    <h1 className="page-title">Страница не найдена (404)</h1>
    <p>{message}</p>
    <p><Link to="/books">Вернуться в каталог</Link></p>
  </main>;
}
