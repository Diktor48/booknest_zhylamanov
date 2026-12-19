import { LoansPage } from '../pages/loan/LoansPage';
import { useAuth } from '../features/auth/model/auth-context';
import { useEffect, useState } from 'react';
import { Navigate, Route, Routes, useParams } from 'react-router';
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
import { isLoanId } from '../shared/model/loans';

function BookRoute({ wishlist, onToggle }: { wishlist: Book[]; onToggle: (book: Book) => void }) {
  const { bookId } = useParams();
  const { user } = useAuth();
  if (isLoanId(bookId) && !user) return <Navigate to="/login" state={'/books/' + bookId} replace />;
  return isLoanId(bookId) ? <LoanDetailsPage /> : <BookDetails wishlist={wishlist} onToggle={onToggle} />;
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
      <Route path="books/:bookId" element={<BookRoute wishlist={saved.wishlist} onToggle={toggleBook} />} />
      <Route path="login" element={<LoginPage />} />
      <Route path="register" element={<LoginPage signup />} />
      <Route element={<RequireAuth />}>
        <Route path="loans" element={<LoansPage />} />
        <Route path="books/new" element={<LoanPage mode="create" wishlist={saved.wishlist} />} />
        <Route path="books/:bookId/edit" element={<LoanPage mode="edit" wishlist={saved.wishlist} />} />
        <Route path="wishlist" element={<WishlistPage books={saved.wishlist} onToggle={toggleBook} />} />
      </Route>
      <Route path="*" element={<NotFoundPage />} />
    </Route>
  </Routes>;
}
