import { isRecord } from '../shared/lib/isRecord';

type ErrorKind = 'http' | 'network' | 'timeout' | 'format';

export const API_BASE_URL = 'https://openlibrary.org';

export class ApiError extends Error {
  status: number;
  kind: ErrorKind;
  detail: unknown;
  code: string;
  requestId?: string;

  constructor(message: string, status = 0, kind: ErrorKind = 'http', detail?: unknown, code = 'HTTP_ERROR', requestId?: string) {
    super(message);
    this.name = 'ApiError';
    this.status = status;
    this.kind = kind;
    this.detail = detail;
    this.code = code;
    this.requestId = requestId;
  }
}

export function getJson(path: string, params: Record<string, string | number> = {}, signal?: AbortSignal): Promise<unknown> {
  const url = new URL(path, API_BASE_URL);
  url.search = new URLSearchParams(Object.entries(params).map(([key, value]) => [key, String(value)])).toString();
  return requestJson(url, { signal });
}

export async function requestJson(url: URL, options: RequestInit = {}): Promise<unknown> {
  const { signal } = options;
  const controller = new AbortController();
  const cancel = () => controller.abort();
  let timedOut = false;
  if (signal?.aborted) controller.abort();
  signal?.addEventListener('abort', cancel, { once: true });
  const timer = setTimeout(() => { timedOut = true; controller.abort(); }, 20000);
  try {
    const response = await fetch(url, { ...options, signal: controller.signal });
    if (!response.ok) {
      const body: unknown = await response.json().catch(() => null);
      const info = isRecord(body) ? body : {};
      throw new ApiError(typeof info.message === 'string' ? info.message : 'Ошибка сервера',
        response.status, 'http', info.details ?? info.detail,
        typeof info.code === 'string' ? info.code : 'HTTP_ERROR',
        response.headers.get('X-Request-ID') ?? undefined);
    }
    if (response.status === 204) return null;
    const data: unknown = await response.json();
    return data;
  } catch (error) {
    if (signal?.aborted) throw new DOMException('Запрос отменён', 'AbortError');
    if (timedOut) throw new ApiError('Сервер не ответил за 20 секунд.', 0, 'timeout');
    if (error instanceof ApiError) throw error;
    if (error instanceof SyntaxError) throw new ApiError('Сервер вернул некорректный JSON.', 0, 'format');
    throw new ApiError('Не удалось связаться с сервером.', 0, 'network');
  } finally {
    clearTimeout(timer);
    signal?.removeEventListener('abort', cancel);
  }
}

export function errorMessage(error: unknown): string {
  if (!(error instanceof ApiError)) return 'Не удалось прочитать данные. Повторите попытку.';
  if (error.kind === 'timeout') return error.message;
  if (!error.status || error.status >= 500) return 'Сервер BookNest недоступен. Повторите попытку.';
  const messages: Record<number, string> = {
    401: 'Войдите снова.', 403: 'Недостаточно прав.', 404: 'Запись не найдена.',
    409: 'Операция невозможна. Проверьте актуальность данных.', 422: 'Проверьте введённые данные.',
  };
  return messages[error.status] ?? 'Не удалось выполнить запрос.';
}

export function fieldErrors(error: unknown) {
  const result = new Map<string, string>();
  if (error instanceof ApiError && Array.isArray(error.detail)) {
    for (const entry of error.detail as unknown[]) {
      if (!isRecord(entry) || !Array.isArray(entry.loc)) continue;
      const field: unknown = entry.loc.at(-1);
      if (typeof field === 'string') result.set(field, 'Проверьте значение поля.');
    }
  }
  return result;
}

const backend = window.location.origin;
interface Session {
  access: string;
  refresh: string;
  renewing?: Promise<void>;
}

let session: Session | null = null;

export function setSession(value: Session | null) {
  session = value;
}

function expire(current: Session) {
  if (current !== session) return;
  setSession(null);
  window.dispatchEvent(new Event('booknest:expired'));
}

async function renew(current: Session) {
  try {
    const data = await requestJson(new URL('/auth/refresh', backend), {
      method: 'POST', redirect: 'error', credentials: 'omit',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ refresh_token: current.refresh }),
    });
    if (!isRecord(data) || typeof data.access_token !== 'string') {
      throw new ApiError('Недействительная сессия.', 401);
    }
    current.access = data.access_token;
  } catch (error) {
    if (error instanceof ApiError && [401, 403, 422].includes(error.status)) expire(current);
    throw error;
  } finally {
    current.renewing = undefined;
  }
}

export async function booknest(path: string, options: RequestInit = {}): Promise<unknown> {
  const url = new URL(path, backend);
  if (url.origin !== backend || !/^\/(auth|api\/v1)\//.test(url.pathname)) {
    throw new Error('Недопустимый адрес API');
  }
  const current = url.pathname.startsWith('/auth/') && url.pathname !== '/auth/me' ? null : session;
  const send = () => {
    const headers = new Headers(options.headers);
    if (current) headers.set('Authorization', 'Bearer ' + current.access);
    if (typeof options.body === 'string') headers.set('Content-Type', 'application/json');
    return requestJson(url, { ...options, headers, credentials: 'omit', redirect: 'error' });
  };
  const original = current?.access;
  try {
    return await send();
  } catch (error) {
    if (!current || current !== session || !(error instanceof ApiError) || error.status !== 401) throw error;
    // A delayed 401 may already have been handled by another request.
    if (current.access === original) await (current.renewing ??= renew(current));
    if (current !== session || options.signal?.aborted) throw error;
    try {
      return await send();
    } catch (retryError) {
      if (retryError instanceof ApiError && retryError.status === 401) expire(current);
      throw retryError;
    }
  }
}
