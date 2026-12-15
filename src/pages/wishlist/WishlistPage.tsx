import type { Book } from '../../shared/model/books';
import { Wishlist } from '../../features/books/ui/Wishlist';

export function WishlistPage({ books, onToggle }: { books: Book[]; onToggle: (book: Book) => void }) {
  return <main className="site-main">
    <h1 className="page-title">Мой список</h1>
    <Wishlist books={books} onToggle={onToggle} />
  </main>;
}
