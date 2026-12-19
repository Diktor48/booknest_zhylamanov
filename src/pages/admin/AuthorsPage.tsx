import { useState } from 'react';
import { Link } from 'react-router';
import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { z } from 'zod';
import { authors, removeRecord, saveAuthor, type Author } from '../../api/library';
import { ApiError, errorMessage, fieldErrors } from '../../api/client';
import { useFetch } from '../../shared/lib/useFetch';
import { Button } from '../../shared/ui/Button';
import { ErrorBox } from '../../shared/ui/ErrorBox';
import { LoanField } from '../../features/loans/ui/LoanField';

const schema = z.object({
  name: z.string().trim().min(1, 'Введите имя автора.').max(160, 'До 160 символов.'),
  bio: z.string().trim().max(2000, 'До 2000 символов.'),
});

export function AuthorsPage() {
  const { request, retry } = useFetch(authors, { describeError: errorMessage });
  const [selected, select] = useState<Author | null>(null);
  const { register, handleSubmit, reset, setError, formState: { errors, isSubmitting } } =
    useForm<z.infer<typeof schema>>({ resolver: zodResolver(schema) });
  function edit(item: Author | null) {
    select(item);
    reset({ name: item?.name ?? '', bio: item?.bio ?? '' });
  }
  const submit = handleSubmit(async values => {
    try {
      await saveAuthor(selected?.id, { ...values, bio: values.bio || null });
      edit(null);
      retry();
    } catch (err) {
      setError('root', { message: errorMessage(err) });
      for (const [field, message] of fieldErrors(err)) {
        if (field === 'name' || field === 'bio') setError(field, { message });
      }
    }
  });
  async function remove(item: Author) {
    if (!window.confirm('Удалить автора «' + item.name + '»?')) return;
    try {
      await removeRecord('authors', item.id);
      edit(null);
      retry();
    } catch (err) {
      setError('root', { message: err instanceof ApiError && err.status === 409
        ? 'Сначала перенесите или удалите книги автора.' : errorMessage(err) });
    }
  }
  return <main className="site-main loan-desk">
    <h1 className="page-title">Авторы</h1>
    <form className="form" onSubmit={submit}>
      <LoanField name="name" label="Имя автора" error={errors.name?.message}>
        {props => <input className="form__input" {...props} {...register('name')} />}
      </LoanField>
      <LoanField name="bio" label="Биография" error={errors.bio?.message}>
        {props => <textarea className="form__textarea" {...props} {...register('bio')} />}
      </LoanField>
      {errors.root && <p role="alert" className="form__error">{errors.root.message}</p>}
      <div className="form__actions">
        <Button variant="primary" type="submit" disabled={isSubmitting}>{selected ? 'Сохранить автора' : 'Добавить автора'}</Button>
        {selected && <Button onClick={() => edit(null)}>Отмена</Button>}
        <Link to="/books/new">Добавить книгу</Link>
      </div>
    </form>
    {request.status === 'loading' && <p role="status">Загрузка авторов…</p>}
    {request.status === 'error' && <ErrorBox message={request.message} onRetry={retry} />}
    {request.status === 'success' && (request.data.length ? request.data.map(item =>
      <article key={item.id} className="desk-row">
        <strong>{item.name}</strong>
        <div className="form__actions">
          <Button onClick={() => edit(item)}>Изменить</Button>
          <Button onClick={() => remove(item)}>Удалить</Button>
        </div>
      </article>) : <p>Авторов пока нет.</p>)}
  </main>;
}
