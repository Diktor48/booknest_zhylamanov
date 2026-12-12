import { ApiError } from './client';
import type { LoanRecord, LoanValues } from '../shared/model/loans';

const records = new Map<string, LoanRecord>();

export async function readLoan(id: string, signal: AbortSignal): Promise<LoanRecord> {
  signal.throwIfAborted();
  const record = records.get(id);
  if (!record) throw new ApiError('Запись о выдаче не найдена.', 404);
  return record;
}

export async function saveLoan(values: LoanValues, id?: string): Promise<LoanRecord> {
  if (id && !records.has(id)) throw new ApiError('Запись о выдаче не найдена.', 404);
  const record = { id: id ?? `loan-${crypto.randomUUID()}`, values };
  records.set(record.id, record);
  return record;
}
