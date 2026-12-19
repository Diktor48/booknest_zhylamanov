import { z } from 'zod';
import { booknest } from './client';
import { inventory } from './library';
import type { LoanValues } from '../features/loans/model/checkout';

const endpoint = '/api/v1/loans';
const record = z.object({
  id: z.uuid(), book_id: z.number(), user_id: z.number(), copies: z.number(),
  issued_at: z.string(), due_date: z.string(), returned_at: z.string().nullable(), note: z.string().nullable(),
});

export async function listLoans(signal: AbortSignal) {
  const [rows, books] = await Promise.all([booknest(endpoint, { signal }), inventory(signal)]);
  return { records: record.array().parse(rows), books };
}

export async function readLoan(id: string, signal: AbortSignal) {
  return record.parse(await booknest(endpoint + '/' + encodeURIComponent(id), { signal }));
}

export function issueLoan(values: LoanValues, staff: boolean) {
  return booknest(endpoint, { method: 'POST', body: JSON.stringify({
    book_id: Number(values.bookId), copies: values.copies, note: values.note || null,
    due_date: values.dueDate, user_id: staff && values.reader ? Number(values.reader) : undefined,
  }) });
}

export function returnLoan(id: string) {
  return booknest(endpoint + '/' + encodeURIComponent(id) + '/return', { method: 'POST' });
}
