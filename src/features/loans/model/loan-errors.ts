import type { UseFormSetError } from 'react-hook-form';
import { ApiError, errorMessage, fieldErrors } from '../../../api/client';
import { loanSchema, type LoanValues } from './checkout';

export function setLoanError(error: unknown, setError: UseFormSetError<LoanValues>) {
  if (error instanceof ApiError && error.status === 409) {
    setError('bookId', { message: 'Не хватает свободных экземпляров. Выберите другую книгу или уменьшите количество.' });
    return;
  }
  const aliases: Record<string, string> = { book_id: 'bookId', due_date: 'dueDate', user_id: 'reader' };
  for (const [field, message] of fieldErrors(error)) {
    const name = loanSchema.keyof().safeParse(aliases[field] ?? field);
    if (name.success) setError(name.data, { message });
  }
  setError('root.server', { message: errorMessage(error) });
}
