import { useMemo } from 'react';
import { useSearchParams } from 'react-router';
import type { Book } from '../../shared/model/books';
import { catalogParams, readCatalogParams } from '../../features/books/model/catalog-params';
import { FiltersPanel } from '../../features/books/ui/FiltersPanel';
import { SearchResults } from '../../features/books/ui/SearchResults';

interface CatalogPageProps {
  wishlist: Book[];
  onToggle: (book: Book) => void;
}

export function CatalogPage({ wishlist, onToggle }: CatalogPageProps) {
  const [params, setParams] = useSearchParams();
  const { filters, page } = useMemo(() => readCatalogParams(params), [params]);

  return <main className="site-main catalog-page">
    <h1 className="page-title">Каталог книг</h1>
    <FiltersPanel filters={filters} onChange={next => setParams(catalogParams(next))} />
    <SearchResults filters={filters} page={page} wishlist={wishlist}
      onPageChange={next => setParams(catalogParams(filters, next))} onToggle={onToggle} />
  </main>;
}
