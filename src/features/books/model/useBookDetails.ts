import { useCallback } from 'react';
import { getBook, isWorkId } from '../../../api/books';
import { errorMessage } from '../../../api/client';
import { useFetch } from '../../../shared/lib/useFetch';

export function useBookDetails(id: string | null) {
  const load = useCallback((signal: AbortSignal) => getBook(id ?? '', signal), [id]);
  return useFetch(load, { enabled: isWorkId(id), describeError: errorMessage });
}
