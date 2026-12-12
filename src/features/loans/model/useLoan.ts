import { useCallback } from 'react';
import { readLoan } from '../../../api/loans';
import { useFetch } from '../../../shared/lib/useFetch';
import { isLoanId } from '../../../shared/model/loans';

export function useLoan(id: string | undefined) {
  const load = useCallback((signal: AbortSignal) => readLoan(id ?? '', signal), [id]);
  return useFetch(load, { enabled: isLoanId(id) });
}
