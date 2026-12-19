import { useCallback, useEffect, useMemo, useState } from 'react';

type RequestState<T> =
  | { status: 'loading' }
  | { status: 'success'; data: T }
  | { status: 'empty' }
  | { status: 'error'; message: string; error: unknown };

interface FetchOptions<T> {
  enabled?: boolean;
  delay?: number;
  isEmpty?: (data: T) => boolean;
  describeError?: (error: unknown) => string;
}

function defaultErrorMessage(error: unknown): string {
  return error instanceof Error ? error.message : 'Не удалось загрузить данные.';
}

export function useFetch<T>(
  load: (signal: AbortSignal) => Promise<T>,
  { enabled = true, delay = 0, isEmpty, describeError = defaultErrorMessage }: FetchOptions<T> = {},
): { request: RequestState<T>; retry: () => void } {
  const [attempt, setAttempt] = useState(0);
  const retry = useCallback(() => setAttempt(value => value + 1), []);
  // Новый запуск получает отдельный объект даже при возврате к прежним фильтрам.
  const run = useMemo(
    () => ({ load, enabled, delay, isEmpty, describeError, attempt }),
    [load, enabled, delay, isEmpty, describeError, attempt],
  );
  const [result, setResult] = useState<{ run: typeof run; value: RequestState<T> } | null>(null);

  useEffect(() => {
    if (!run.enabled) return;
    const controller = new AbortController();
    const timer = setTimeout(async () => {
      let next: RequestState<T> = { status: 'empty' };
      try {
        const data = await run.load(controller.signal);
        if (!run.isEmpty?.(data)) next = { status: 'success', data };
      } catch (error) {
        if (controller.signal.aborted) return;
        next = { status: 'error', message: run.describeError(error), error };
      } finally {
        // Только актуальный запрос завершает своё состояние загрузки.
        if (!controller.signal.aborted) setResult({ run, value: next });
      }
    }, run.delay);
    return () => { clearTimeout(timer); controller.abort(); };
  }, [run]);

  const request: RequestState<T> = !enabled ? { status: 'empty' }
    : result?.run === run ? result.value : { status: 'loading' };
  return { request, retry };
}
