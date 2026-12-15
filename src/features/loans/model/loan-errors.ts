import type { UseFormSetError } from 'react-hook-form';
import { ApiError } from '../../../api/client';
import { isRecord } from '../../../shared/lib/isRecord';
import { loanSchema, type LoanValues } from '../../../shared/model/loans';

function isLoanField(value: unknown): value is keyof LoanValues {
  return typeof value === 'string' && Object.hasOwn(loanSchema.shape, value);
}

export function setLoanError(error: unknown, setError: UseFormSetError<LoanValues>): void {
  if (error instanceof ApiError && error.status === 409) {
    setError('bookId', { type: 'server', message: 'Книга уже выдана.' }, { shouldFocus: true });
    return;
  }
  if (error instanceof ApiError && error.status === 422 && Array.isArray(error.detail)) {
    let matched = false;
    for (const issue of error.detail as unknown[]) {
      if (!isRecord(issue) || !Array.isArray(issue.loc) || typeof issue.msg !== 'string') continue;
      const field: unknown = issue.loc.at(-1);
      if (!isLoanField(field)) continue;
      setError(field, { type: 'server', message: issue.msg }, { shouldFocus: !matched });
      matched = true;
    }
    if (matched) return;
  }
  setError('root.server', { type: 'server', message: 'Не удалось сохранить запись. Попробуйте ещё раз.' });
}
