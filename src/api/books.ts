import { z } from 'zod';
import { ApiError, booknest } from './client';
import { genres } from '../shared/model/filters';
import type { BookDetails, Filters, SearchResult } from '../shared/model/books';

export const PAGE_SIZE = 20;
export const booksPath = '/api/v1/books';
export const bookSchema = z.object({
  id: z.number().int().positive(), title: z.string(), author_id: z.number(), author_name: z.string(),
  available: z.boolean(), enabled: z.boolean(), isbn: z.string(), genre: z.string(), genres: z.array(z.string()),
  year: z.number().nullable(), rating: z.number().nullable(), description: z.string().nullable(),
});
export type Edition = z.infer<typeof bookSchema>;

export function isWorkId(value: unknown): value is string {
  return typeof value === 'string' && /^[1-9]\d*$/.test(value) && Number(value) <= 2147483647;
}

function normalize(row: Edition): BookDetails {
  return {
    id: String(row.id), title: row.title, author: row.author_name, isbn: row.isbn,
    year: row.year, rating: row.rating, available: row.available, accessKnown: true, coverId: null,
    description: row.description ?? 'Описание пока не добавлено.',
    subjects: row.genres.map(code => genres.find(item => item.value === code)?.label ?? code),
  };
}

export async function searchBooks(filters: Filters, page: number, signal: AbortSignal): Promise<SearchResult> {
  const params = new URLSearchParams({
    page: String(page), size: String(PAGE_SIZE), q: filters.query.trim(),
    sort: filters.sort === 'relevance' ? 'id' : filters.sort, available_only: String(filters.available),
  });
  if (filters.genre !== 'all') params.set('genre', filters.genre);
  const result = z.object({ items: bookSchema.array(), total: z.number() })
    .parse(await booknest(booksPath + '?' + params, { signal }));
  return { books: result.items.map(normalize), total: result.total };
}

export async function edition(id: string, signal: AbortSignal) {
  if (!isWorkId(id)) throw new ApiError('Некорректный номер книги.', 404);
  return bookSchema.parse(await booknest(booksPath + '/' + id, { signal }));
}

export async function getBook(id: string, signal: AbortSignal) {
  return normalize(await edition(id, signal));
}
