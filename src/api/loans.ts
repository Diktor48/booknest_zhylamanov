import { ApiError, requestJson } from './client';
import { loanRecordSchema, type LoanRecord, type LoanValues } from '../shared/model/loans';

function loanUrl(id?: string): URL {
  return new URL(id ? `/api/loans/${encodeURIComponent(id)}` : '/api/loans', window.location.origin);
}

function parseLoan(data: unknown): LoanRecord {
  const record = loanRecordSchema.safeParse(data);
  if (!record.success) throw new ApiError('Учебный сервер вернул некорректную запись.', 0, 'format');
  return record.data;
}

export async function readLoan(id: string, signal: AbortSignal): Promise<LoanRecord> {
  return parseLoan(await requestJson(loanUrl(id), { signal }));
}

export async function saveLoan(values: LoanValues, id?: string): Promise<LoanRecord> {
  return parseLoan(await requestJson(loanUrl(id), {
    method: id ? 'PUT' : 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(values),
  }));
}
