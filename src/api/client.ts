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
let access: string | null = null;

export function setAccess(token: string | null) {
  access = token;
}

export async function booknest(path: string, options: RequestInit = {}): Promise<unknown> {
  const url = new URL(path, backend);
  if (url.origin !== backend || !/^\/(auth|api\/v1)\//.test(url.pathname)) {
    throw new Error('Недопустимый адрес API');
  }
  const headers = new Headers(options.headers);
  const token = access;
  if (token) headers.set('Authorization', 'Bearer ' + token);
  if (typeof options.body === 'string') headers.set('Content-Type', 'application/json');
  try {
    return await requestJson(url, { ...options, headers, credentials: 'omit', redirect: 'error' });
  } catch (error) {
    if (error instanceof ApiError && error.status === 401 && token && token === access) {
      setAccess(null);
      window.dispatchEvent(new Event('booknest:expired'));
    }
    throw error;
  }
}
