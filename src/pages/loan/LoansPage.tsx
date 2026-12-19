import { useEffect, useState, type FormEvent } from 'react';
import { z } from 'zod';
import { ApiError, booknest } from '../../api/client';
import { useAuth } from '../../features/auth/model/auth-context';
import { Button } from '../../shared/ui/Button';

const loans = z.array(z.object({
  id: z.uuid(), book_id: z.number(), user_id: z.number(), copies: z.number(),
  due_date: z.string(), returned_at: z.string().nullable(),
}));
const catalog = z.object({ items: z.array(z.object({
  id: z.number(), title: z.string(), available: z.boolean(),
})) });
const endpoint = '/api/v1/loans';

async function load() {
  const [records, books] = await Promise.all([booknest(endpoint), booknest('/api/v1/books?size=100')]);
  return { records: loans.parse(records), books: catalog.parse(books).items };
}

export function LoansPage() {
  const { user } = useAuth();
  const staff = user?.role === 'librarian';
  const [data, setData] = useState<Awaited<ReturnType<typeof load>>>();
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    let current = true;
    load().then(result => { if (current) setData(result); })
      .catch(() => { if (current) setError('Не удалось получить выдачи.'); });
    return () => { current = false; };
  }, []);

  async function change(path: string, body?: string) {
    if (busy) return;
    setBusy(true);
    setError('');
    try {
      await booknest(path, { method: 'POST', body });
      setData(await load());
    } catch (err) {
      const status = err instanceof ApiError ? err.status : 0;
      setError(status === 409 ? 'Книга недоступна или уже возвращена.'
        : status === 404 ? 'Книга, выдача или читатель не найдены.'
        : status === 422 ? 'Проверьте данные выдачи.' : 'Не удалось обновить выдачи.');
    } finally {
      setBusy(false);
    }
  }

  function issue(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const fields = new FormData(event.currentTarget);
    const due = new Date();
    due.setDate(due.getDate() + 14);
    void change(endpoint, JSON.stringify({
      book_id: Number(fields.get('book')), due_date: due.toISOString().slice(0, 10),
      user_id: staff && fields.get('reader') ? Number(fields.get('reader')) : undefined,
    }));
  }

  const active = data?.records.filter(row => !row.returned_at) ?? [];
  const history = data?.records.filter(row => row.returned_at) ?? [];
  return <main className="site-main loan-desk">
    <h1 className="page-title">{staff ? 'Все выдачи' : 'Мои выдачи'}</h1>
    {error && <p role="alert" className="form__error">{error}</p>}
    {!data && !error && <p role="status">Загружаем выдачи…</p>}
    {data && <>
      <form className="desk-form" onSubmit={issue} key={data.records.length}>
        <label className="form__field"><span className="form__label">Доступные книги BookNest</span>
          <select className="form__select" name="book" required defaultValue="">
            <option value="">Выберите книгу</option>
            {data.books.filter(book => book.available).map(book =>
              <option key={book.id} value={book.id}>{book.title}</option>)}
          </select>
        </label>
        {staff && <label className="form__field"><span className="form__label">ID читателя</span>
          <input className="form__input" name="reader" type="number" min="1" placeholder="По умолчанию — себе" />
        </label>}
        <Button type="submit" variant="primary" disabled={busy}>{staff ? 'Выдать' : 'Взять'} на 14 дней</Button>
      </form>
      {[active, history].map((group, index) => <section key={index}>
        <h2 className="section-title">{index ? 'Возвращены' : 'На руках'} · {group.length}</h2>
        {group.map(row => <article key={row.id} className="desk-row">
          <div><strong>{data.books.find(book => book.id === row.book_id)?.title ?? 'Книга №' + row.book_id}</strong>
            <p>{staff && 'Читатель №' + row.user_id + ' · '}{row.copies} экз. · {row.returned_at
              ? 'Возвращено ' + row.returned_at : 'Вернуть до ' + row.due_date}</p>
          </div>
          {!row.returned_at && <Button disabled={busy} onClick={() => change(endpoint + '/' + row.id + '/return')}>
            Вернуть
          </Button>}
        </article>)}
      </section>)}
    </>}
  </main>;
}
