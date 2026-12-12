import type { Book, Filters } from '../../shared/model/books';
import { FiltersPanel } from '../../features/books/ui/FiltersPanel';
import { SearchResults } from '../../features/books/ui/SearchResults';
import { Wishlist } from '../../features/books/ui/Wishlist';

interface CatalogPageProps {
  filters: Filters; page: number; wishlist: Book[];
  onFiltersChange: (filters: Filters) => void; onPageChange: (page: number) => void; onToggle: (book: Book) => void;
}

export function CatalogPage({ filters, page, wishlist, onFiltersChange, onPageChange, onToggle }: CatalogPageProps) {
  return <main className="site-main catalog-page">
    <h1 className="page-title">Каталог книг</h1>
    <FiltersPanel filters={filters} onChange={onFiltersChange} />
    <SearchResults filters={filters} page={page} wishlist={wishlist} onPageChange={onPageChange} onToggle={onToggle} />
    <Wishlist books={wishlist} onToggle={onToggle} />
  </main>;
}
