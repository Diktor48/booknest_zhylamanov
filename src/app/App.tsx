import { useEffect, useState } from 'react';
import { Navigate, Route, Routes } from 'react-router';
import { readSaved, saveCurrent, STORAGE_KEY, type SavedState } from '../features/books/model/storage';
import type { Book, Filters } from '../shared/model/books';
import { Layout } from './ui/Layout';
import { CatalogPage } from '../pages/catalog/CatalogPage';
import { BookDetails } from '../pages/book/BookDetails';
import { LoanPage } from '../pages/loan/LoanPage';
import { WishlistPage } from '../pages/wishlist/WishlistPage';
import { LoginPage } from '../pages/auth/LoginPage';
import { NotFoundPage } from '../pages/not-found/NotFoundPage';
import { RequireAuth } from './ui/RequireAuth';

export default function App() {
  const [saved, setSaved] = useState<SavedState>(readSaved);
  const [page, setPage] = useState(1);

  useEffect(() => {
    function synchronize(event: StorageEvent) {
      if (event.key !== STORAGE_KEY && event.key !== null) return;
      const updated = readSaved();
      setSaved(current => ({ ...current, wishlist: updated.wishlist, storageError: updated.storageError }));
    }
    window.addEventListener('storage', synchronize);
    return () => window.removeEventListener('storage', synchronize);
  }, []);

  function changeFilters(filters: Filters) {
    const next = { ...saved, filters };
    setSaved({ ...next, storageError: saveCurrent(next) });
    setPage(1);
  }

  function toggleBook(book: Book) {
    const wishlist = saved.wishlist.some(item => item.id === book.id)
      ? saved.wishlist.filter(item => item.id !== book.id) : [...saved.wishlist, book];
    const next = { ...saved, wishlist };
    setSaved({ ...next, storageError: saveCurrent(next) });
  }

  return <Routes>
    <Route element={<Layout wishlistCount={saved.wishlist.length} storageError={saved.storageError} />}>
      <Route index element={<Navigate to="/books" replace />} />
      <Route path="books" element={<CatalogPage filters={saved.filters} page={page} wishlist={saved.wishlist}
        onFiltersChange={changeFilters} onPageChange={setPage} onToggle={toggleBook} />} />
      <Route path="books/:bookId" element={<BookDetails wishlist={saved.wishlist} onToggle={toggleBook} />} />
      <Route path="books/new" element={<LoanPage />} />
      <Route path="books/:bookId/edit" element={<LoanPage mode="edit" />} />
      <Route path="login" element={<LoginPage />} />
      <Route element={<RequireAuth />}>
        <Route path="wishlist" element={<WishlistPage books={saved.wishlist} onToggle={toggleBook} />} />
      </Route>
      <Route path="*" element={<NotFoundPage />} />
    </Route>
  </Routes>;
}
