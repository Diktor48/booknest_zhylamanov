import type { Book, Filters } from '../../../shared/model/books';
import { MIN_QUERY_LENGTH } from '../../../shared/model/filters';
import { useBooks } from '../model/useBooks';
import { BookList } from './BookList';
import { Pagination } from './Pagination';
import { Spinner } from '../../../shared/ui/Spinner';
import { EmptyState } from '../../../shared/ui/EmptyState';
import { ErrorBox } from '../../../shared/ui/ErrorBox';

interface SearchResultsProps {
  filters: Filters; page: number; wishlist: Book[];
  onPageChange: (page: number) => void; onToggle: (book: Book) => void;
}

export function SearchResults({ filters, page, wishlist, onPageChange, onToggle }: SearchResultsProps) {
  const { request, retry, canSearch } = useBooks(filters, page);
  return <section className="catalog" aria-labelledby="list-title" aria-busy={request.status === 'loading'} data-status={request.status}>
    <h2 className="section-title" id="list-title" aria-live="polite">
      {request.status === 'success' ? `Найдено книг: ${request.data.total}` : 'Результаты поиска'}
    </h2>
    {request.status === 'loading' && <Spinner message="Загрузка книг из Open Library…" />}
    {request.status === 'error' && <ErrorBox message={request.message} onRetry={retry} />}
    {request.status === 'empty' && <EmptyState message={canSearch ? 'Книги не найдены. Измените запрос или сбросьте фильтры.'
      : `Введите не менее ${MIN_QUERY_LENGTH} символов для поиска в Open Library.`} />}
    {request.status === 'success' && <div className="api-panel">
      <BookList books={request.data.books} wishlist={wishlist} onToggle={onToggle} />
      <Pagination page={page} total={request.data.total} onPageChange={onPageChange} />
    </div>}
  </section>;
}
