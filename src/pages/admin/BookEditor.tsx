import { useCallback } from 'react';
import { Link, useNavigate, useParams } from 'react-router';
import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { z } from 'zod';
import { ApiError, errorMessage, fieldErrors } from '../../api/client';
import { editorData, removeRecord, saveBook } from '../../api/library';
import { genres } from '../../shared/model/filters';
import { useFetch } from '../../shared/lib/useFetch';
import { Button } from '../../shared/ui/Button';
import { ErrorBox } from '../../shared/ui/ErrorBox';
import { LoanField } from '../../features/loans/ui/LoanField';

const schema = z.object({
  title: z.string().trim().min(1, 'Введите название.').max(160, 'До 160 символов.'),
  isbn: z.string().trim().min(1, 'Введите ISBN.'),
  author_id: z.string().min(1, 'Выберите автора.'),
  genre: z.string().min(1, 'Выберите жанр.'),
  year: z.string().refine(v => !v || (/^\d+$/.test(v) && +v > 0 && +v <= 2100), 'Укажите год от 1 до 2100.'),
  rating: z.string().refine(v => !v || (+v >= 0 && +v <= 5), 'Рейтинг от 0 до 5.'),
  description: z.string().trim().max(2000, 'До 2000 символов.'),
  available: z.boolean(),
});

export function BookEditor() {
  const { bookId } = useParams();
  const load = useCallback((signal: AbortSignal) => editorData(bookId, signal), [bookId]);
  const { request, retry } = useFetch(load, { describeError: errorMessage });
  return <main className="site-main loan-desk">
    <h1 className="page-title">{bookId ? 'Редактирование книги' : 'Новая книга'}</h1>
    {request.status === 'loading' && <p role="status">Загрузка…</p>}
    {request.status === 'error' && <ErrorBox message={request.message} onRetry={retry} />}
    {request.status === 'success' && (request.data.writers.length
      ? <BookForm {...request.data} /> : <Link to="/authors">Сначала добавьте автора</Link>)}
  </main>;
}

function BookForm({ writers, book }: Awaited<ReturnType<typeof editorData>>) {
  const navigate = useNavigate();
  const { register, handleSubmit, setError, formState: { errors, isSubmitting } } =
    useForm<z.infer<typeof schema>>({ resolver: zodResolver(schema), defaultValues: {
      title: book?.title ?? '', isbn: book?.isbn ?? '', genre: book?.genre ?? '',
      author_id: String(book?.author_id ?? ''), description: book?.description ?? '',
      year: String(book?.year ?? ''), rating: String(book?.rating ?? ''), available: book?.enabled ?? true,
    } });
  const submit = handleSubmit(async values => {
    try {
      const result = await saveBook(book?.id, { ...values, author_id: Number(values.author_id),
        year: values.year ? Number(values.year) : null, rating: values.rating ? Number(values.rating) : null,
        description: values.description || null });
      await navigate('/books/' + result.id, { replace: true });
    } catch (err) {
      if (err instanceof ApiError && err.status === 409) {
        setError('isbn', { message: 'Книга с таким ISBN уже существует.' });
        return;
      }
      setError('root', { message: errorMessage(err) });
      for (const [field, message] of fieldErrors(err)) {
        const key = schema.keyof().safeParse(field);
        if (key.success) setError(key.data, { message: field === 'isbn' ? 'Проверьте формат и контрольную цифру ISBN.' : message });
      }
    }
  });
  async function remove() {
    if (!book || !window.confirm('Удалить книгу из каталога?')) return;
    try {
      await removeRecord('books', book.id);
      await navigate('/books', { replace: true });
    } catch (err) {
      setError('root', { message: err instanceof ApiError && err.status === 409
        ? 'Нельзя удалить книгу с историей выдач.' : errorMessage(err) });
    }
  }
  return <form className="form" noValidate onSubmit={submit}>
    <fieldset className="form__group editor-grid"><legend className="form__legend">Издание</legend>
      {(['title', 'isbn', 'year', 'rating'] as const).map((key, i) =>
        <LoanField key={key} name={key} label={['Название', 'ISBN', 'Год издания', 'Рейтинг'][i] ?? key} error={errors[key]?.message}>
          {props => <input className="form__input" {...props} {...register(key)} />}
        </LoanField>)}
      <LoanField name="author_id" label="Автор" error={errors.author_id?.message}>
        {props => <select className="form__select" {...props} {...register('author_id')}>
          <option value="">Выберите автора</option>
          {writers.map(w => <option key={w.id} value={w.id}>{w.name}</option>)}
        </select>}
      </LoanField>
      <LoanField name="genre" label="Основной жанр" error={errors.genre?.message}>
        {props => <select className="form__select" {...props} {...register('genre')}>
          <option value="">Выберите жанр</option>
          {genres.slice(1).map(g => <option key={g.value} value={g.value}>{g.label}</option>)}
        </select>}
      </LoanField>
    </fieldset>
    <LoanField name="description" label="Описание" error={errors.description?.message}>
      {props => <textarea className="form__textarea" {...props} {...register('description')} />}
    </LoanField>
    <LoanField name="available" label="Разрешить выдачу" checkbox>
      {props => <input className="form__check" type="checkbox" {...props} {...register('available')} />}
    </LoanField>
    {errors.root && <p role="alert" className="form__error">{errors.root.message}</p>}
    <div className="form__actions">
      <Button variant="primary" type="submit" disabled={isSubmitting}>{book ? 'Сохранить изменения' : 'Создать книгу'}</Button>
      {book && <Button onClick={remove} disabled={isSubmitting}>Удалить книгу</Button>}
      <Link to="/books">В каталог</Link>
    </div>
  </form>;
}
