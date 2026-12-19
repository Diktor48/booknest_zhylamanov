import { useCallback } from 'react';
import { getBook, isWorkId } from '../../api/books';
import { errorMessage, ApiError } from '../../api/client';
import type { Book } from '../../shared/model/books';
import { Wishlist } from '../../features/books/ui/Wishlist';
import { useFetch } from '../../shared/lib/useFetch';
import { ErrorBox } from '../../shared/ui/ErrorBox';

export function WishlistPage({ books, onToggle }: { books: Book[]; onToggle: (book: Book) => void }) {
  const load = useCallback((signal: AbortSignal) => Promise.all(books.map(async saved => {
    if (!isWorkId(saved.id)) return saved;
    try {
      return await getBook(saved.id, signal);
    } catch (error) {
      if (!(error instanceof ApiError && error.status === 404)) throw error;
      return { ...saved, available: false, accessKnown: false };
    }
  })), [books]);
  const { request, retry } = useFetch(load, { describeError: errorMessage });
  return <main className="site-main">
    <h1 className="page-title">Мой список</h1>
    {request.status === 'loading' && <p role="status">Обновляем список…</p>}
    {request.status === 'error' && <ErrorBox message={request.message} onRetry={retry} />}
    {request.status === 'success' && <Wishlist books={request.data} onToggle={onToggle} />}
  </main>;
}
