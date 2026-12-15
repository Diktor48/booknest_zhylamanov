import { useRef, type FormEvent } from 'react';
import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { loanSchema, type LoanValues } from '../../../shared/model/loans';
import { Button } from '../../../shared/ui/Button';
import type { BookOption } from '../model/book-options';
import { setLoanError } from '../model/loan-errors';
import { LoanField } from './LoanField';

interface LoanFormProps {
  mode: 'create' | 'edit';
  initialValues: LoanValues;
  books: BookOption[];
  onSave: (values: LoanValues) => Promise<void>;
}

export function LoanForm({ mode, initialValues, books, onSave }: LoanFormProps) {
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
      <LoanField name="readerName" label="Имя и фамилия *" error={errors.readerName?.message}>
        {props => <input {...props} {...register('readerName')} className="form__input" autoComplete="name" />}
      </LoanField>
      <LoanField name="email" label="Электронная почта *" error={errors.email?.message}>
        {props => <input {...props} {...register('email')} className="form__input" type="email" autoComplete="email" />}
      </LoanField>
      <LoanField name="phone" label="Телефон" error={errors.phone?.message}>
        {props => <input {...props} {...register('phone')} className="form__input" type="tel" autoComplete="tel" />}
      </LoanField>
    </fieldset>
    <fieldset className="form__group">
      <legend className="form__legend">Параметры выдачи</legend>
      <LoanField name="bookId" label="Книга *" error={errors.bookId?.message}>
        {props => <select {...props} {...register('bookId')} className="form__select">
          <option value="">Выберите книгу</option>
          {books.map(book => <option key={book.id} value={book.id}>{book.title}</option>)}
        </select>}
      </LoanField>
      <LoanField name="issuedAt" label="Дата выдачи *" error={errors.issuedAt?.message}>
        {props => <input {...props} {...register('issuedAt')} className="form__input" type="date" />}
      </LoanField>
      <LoanField name="dueDate" label="Дата возврата *" error={errors.dueDate?.message}>
        {props => <input {...props} {...register('dueDate')} className="form__input" type="date" />}
      </LoanField>
      <LoanField name="copies" label="Количество экземпляров *" error={errors.copies?.message}>
        {props => <input {...props} {...register('copies', { valueAsNumber: true })} className="form__input" type="number" />}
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
      {isSubmitting ? 'Сохраняем…' : mode === 'create' ? 'Выдать книгу' : 'Сохранить изменения'}
    </Button>
  </form>;
}
