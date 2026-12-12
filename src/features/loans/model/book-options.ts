import type { Book } from '../../../shared/model/books';
import { legacyBooks } from '../../../shared/model/legacy-books';

export interface BookOption {
  id: string;
  title: string;
}

const demoBooks = legacyBooks.filter(book => ['local-1', 'local-2', 'local-3', 'local-5', 'local-6'].includes(book.id));

export function loanBookOptions(wishlist: Book[], currentId: string): BookOption[] {
  const options = new Map<string, BookOption>();
  for (const { id, title } of [...demoBooks, ...wishlist]) options.set(id, { id, title });
  if (currentId && !options.has(currentId)) options.set(currentId, { id: currentId, title: currentId });
  return [...options.values()];
}
