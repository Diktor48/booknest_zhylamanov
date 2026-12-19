import { z } from 'zod';
import { booknest } from './client';
import { booksPath, bookSchema, edition } from './books';

const authorsPath = '/api/v1/authors';
const author = z.object({ id: z.number(), name: z.string(), bio: z.string().nullable() });
export type Author = z.infer<typeof author>;

async function all<T>(path: string, schema: z.ZodType<T>, signal: AbortSignal) {
  const rows: T[] = [];
  const pageSchema = z.object({ items: schema.array(), total: z.number() });
  for (let page = 1; ; page++) {
    const result = pageSchema.parse(await booknest(path + '?size=100&page=' + page, { signal }));
    rows.push(...result.items);
    if (!result.items.length || rows.length >= result.total) return rows;
  }
}

export const authors = (signal: AbortSignal) => all(authorsPath, author, signal);
export const inventory = (signal: AbortSignal) => all(booksPath, bookSchema, signal);

export async function editorData(id: string | undefined, signal: AbortSignal) {
  const [writers, book] = await Promise.all([authors(signal), id ? edition(id, signal) : null]);
  return { writers, book };
}

function save(path: string, id: number | undefined, values: unknown) {
  return booknest(id ? path + '/' + id : path, {
    method: id ? 'PATCH' : 'POST', body: JSON.stringify(values),
  });
}

export async function saveBook(id: number | undefined, values: unknown) {
  return bookSchema.parse(await save(booksPath, id, values));
}

export function saveAuthor(id: number | undefined, values: Omit<Author, 'id'>) {
  return save(authorsPath, id, values);
}

export function removeRecord(resource: 'books' | 'authors', id: number) {
  return booknest('/api/v1/' + resource + '/' + id, { method: 'DELETE' });
}
