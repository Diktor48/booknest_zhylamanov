import { useCallback } from 'react';
import { searchBooks } from '../../../api/books';
import { errorMessage } from '../../../api/client';
import { useFetch } from '../../../shared/lib/useFetch';
import type { Filters, SearchResult } from '../../../shared/model/books';
import { MIN_QUERY_LENGTH } from '../../../shared/model/filters';

function hasNoBooks(result: SearchResult): boolean {
  return result.books.length === 0;
}

export function useBooks(filters: Filters, page: number) {
  const load = useCallback((signal: AbortSignal) => searchBooks(filters, page, signal), [filters, page]);
  const canSearch = !filters.query.trim() || filters.query.trim().length >= MIN_QUERY_LENGTH;
  const result = useFetch(load, {
    enabled: canSearch,
    delay: 350,
    isEmpty: hasNoBooks,
    describeError: errorMessage,
  });
  return { ...result, canSearch };
}
