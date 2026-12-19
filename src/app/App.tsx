import { LoansPage } from '../pages/loan/LoansPage';
import { useAuth } from '../features/auth/model/auth-context';
import { useEffect, useState } from 'react';
import { Navigate, Route, Routes, Outlet } from 'react-router';
import { readSaved, saveCurrent, STORAGE_KEY, type SavedState } from '../features/books/model/storage';
import type { Book } from '../shared/model/books';
import { Layout } from './ui/Layout';
import { CatalogPage } from '../pages/catalog/CatalogPage';
import { BookDetails } from '../pages/book/BookDetails';
import { LoanPage } from '../pages/loan/LoanPage';
import { LoanDetailsPage } from '../pages/loan/LoanDetailsPage';
import { WishlistPage } from '../pages/wishlist/WishlistPage';
import { LoginPage } from '../pages/auth/LoginPage';
import { NotFoundPage } from '../pages/not-found/NotFoundPage';
import { RequireAuth } from './ui/RequireAuth';
import { AuthorsPage } from '../pages/admin/AuthorsPage';
import { BookEditor } from '../pages/admin/BookEditor';

function Librarian() {
  const { user } = useAuth();
  return user?.role === 'librarian' ? <Outlet /> : <Navigate to="/books" replace />;
}

export default function App() {
  const [saved, setSaved] = useState<SavedState>(readSaved);

  useEffect(() => {
    function synchronize(event: StorageEvent) {
      if (event.key !== STORAGE_KEY && event.key !== null) return;
      const updated = readSaved();
      setSaved(current => ({ ...current, wishlist: updated.wishlist, storageError: updated.storageError }));
    }
    window.addEventListener('storage', synchronize);
    return () => window.removeEventListener('storage', synchronize);
  }, []);

  function toggleBook(book: Book) {
    const wishlist = saved.wishlist.some(item => item.id === book.id)
      ? saved.wishlist.filter(item => item.id !== book.id) : [...saved.wishlist, book];
    const next = { ...saved, wishlist };
    setSaved({ ...next, storageError: saveCurrent(next) });
  }

  return <Routes>
    <Route element={<Layout wishlistCount={saved.wishlist.length} storageError={saved.storageError} />}>
      <Route index element={<Navigate to="/books" replace />} />
      <Route path="books" element={<CatalogPage wishlist={saved.wishlist} onToggle={toggleBook} />} />
      <Route path="books/:bookId" element={<BookDetails wishlist={saved.wishlist} onToggle={toggleBook} />} />
      <Route path="login" element={<LoginPage />} />
      <Route path="register" element={<LoginPage signup />} />
      <Route element={<RequireAuth />}>
        <Route path="loans" element={<LoansPage />} />
        <Route path="loans/new" element={<LoanPage />} />
        <Route path="loans/:loanId" element={<LoanDetailsPage />} />
        <Route element={<Librarian />}>
          <Route path="authors" element={<AuthorsPage />} />
          <Route path="books/new" element={<BookEditor />} />
          <Route path="books/:bookId/edit" element={<BookEditor />} />
        </Route>
        <Route path="wishlist" element={<WishlistPage books={saved.wishlist} onToggle={toggleBook} />} />
      </Route>
      <Route path="*" element={<NotFoundPage />} />
    </Route>
  </Routes>;
}
