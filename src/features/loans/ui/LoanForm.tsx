import { useRef, type FormEvent } from 'react';
import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { loanSchema, type LoanValues } from '../model/checkout';
import { Button } from '../../../shared/ui/Button';
import { useAuth } from '../../auth/model/auth-context';
import { day } from '../model/checkout';
import { setLoanError } from '../model/loan-errors';
import { LoanField } from './LoanField';

interface LoanFormProps {
  initialValues: LoanValues;
  books: { id: number; title: string }[];
  onSave: (values: LoanValues) => Promise<void>;
}

export function LoanForm({ initialValues, books, onSave }: LoanFormProps) {
  const { user } = useAuth();
  const submitting = useRef(false);
  const { register, handleSubmit, setError, formState: { errors, isSubmitting } } = useForm<LoanValues>({
    defaultValues: initialValues, resolver: zodResolver(loanSchema), mode: 'onBlur',
  });
  const submit = handleSubmit(async values => {
    try {
      await onSave(values);
    } catch (error) {
      setLoanError(error, setError);
    }
  });

  async function handleFormSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (submitting.current) return;
    submitting.current = true;
    try {
      await submit(event);
    } finally {
      submitting.current = false;
    }
  }

  return <form className="form" noValidate onSubmit={handleFormSubmit} aria-busy={isSubmitting}>
    <fieldset className="form__group">
      <legend className="form__legend">Данные читателя</legend>
      <p>{user?.email}</p>
      {user?.role === 'librarian' && <LoanField name="reader" label="ID читателя" error={errors.reader?.message}>
        {props => <input {...props} {...register('reader')} className="form__input" placeholder="По умолчанию — себе" />}
      </LoanField>}
    </fieldset>
    <fieldset className="form__group">
      <legend className="form__legend">Параметры выдачи</legend>
      <LoanField name="bookId" label="Книга *" error={errors.bookId?.message}>
        {props => <select {...props} {...register('bookId')} className="form__select">
          <option value="">Выберите книгу</option>
          {books.map(book => <option key={book.id} value={book.id}>{book.title}</option>)}
        </select>}
      </LoanField>

      <LoanField name="dueDate" label="Дата возврата *" error={errors.dueDate?.message}>
        {props => <input {...props} {...register('dueDate')} className="form__input" type="date" min={day(1)} />}
      </LoanField>
      <LoanField name="copies" label="Количество экземпляров *" error={errors.copies?.message}>
        {props => <input {...props} {...register('copies', { valueAsNumber: true })} className="form__input" type="number" min="1" max="3" />}
      </LoanField>
      <LoanField name="note" label="Примечание" error={errors.note?.message}>
        {props => <textarea {...props} {...register('note')} className="form__textarea" rows={3} />}
      </LoanField>
    </fieldset>
    <LoanField name="agree" label="Обязуюсь вернуть книгу в срок *" error={errors.agree?.message} checkbox>
      {props => <input {...props} {...register('agree')} className="form__check" type="checkbox" />}
    </LoanField>
    {errors.root?.server && <p className="form__error" role="alert">{errors.root.server.message}</p>}
    <Button type="submit" variant="primary" disabled={isSubmitting}>
      {isSubmitting ? 'Сохраняем…' : 'Оформить выдачу'}
    </Button>
  </form>;
}
