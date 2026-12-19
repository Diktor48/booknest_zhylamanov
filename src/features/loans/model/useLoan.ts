import { useCallback } from 'react';
import { readLoan } from '../../../api/loans';
import { errorMessage } from '../../../api/client';
import { useFetch } from '../../../shared/lib/useFetch';

export function useLoan(id?: string) {
  const load = useCallback((signal: AbortSignal) => readLoan(id ?? '', signal), [id]);
  return useFetch(load, { describeError: errorMessage });
}
