import { randomUUID } from 'node:crypto';
import type { IncomingMessage, ServerResponse } from 'node:http';
import { setTimeout } from 'node:timers/promises';
import type { Plugin } from 'vite';
import { isLoanId, loanSchema, type LoanRecord } from '../src/shared/model/loans.ts';

const MAX_BODY_BYTES = 16_384;

function sendJson(response: ServerResponse, status: number, data: unknown): void {
  response.writeHead(status, { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'no-store' });
  response.end(JSON.stringify(data));
}

async function readBody(request: IncomingMessage): Promise<unknown> {
  request.setEncoding('utf8');
  let data = '';
  let bytes = 0;
  for await (const chunk of request) {
    if (typeof chunk !== 'string') continue;
    bytes += Buffer.byteLength(chunk);
    if (bytes <= MAX_BODY_BYTES) data += chunk;
  }
  if (bytes > MAX_BODY_BYTES) throw new RangeError('Запрос слишком большой.');
  return JSON.parse(data) as unknown;
}

function loansHandler() {
  const records = new Map<string, LoanRecord>();
  return async function handle(request: IncomingMessage, response: ServerResponse) {
    const pathname = (request.url ?? '/').split('?')[0] ?? '/';
    const id = pathname.slice(1);
    if (id && !isLoanId(id)) {
      sendJson(response, 404, { detail: 'Запись о выдаче не найдена.' });
      return;
    }
    const existing = records.get(id);
    if (id && !existing) {
      sendJson(response, 404, { detail: 'Запись о выдаче не найдена.' });
      return;
    }
    if (request.method === 'GET' && existing) {
      sendJson(response, 200, existing);
      return;
    }
    if ((!id && request.method !== 'POST') || (id && request.method !== 'PUT')) {
      response.setHeader('Allow', id ? 'GET, PUT' : 'POST');
      sendJson(response, 405, { detail: 'Метод не поддерживается.' });
      return;
    }

    let input: unknown;
    try {
      input = await readBody(request);
    } catch (error) {
      sendJson(response, error instanceof RangeError ? 413 : 400, { detail: 'Некорректное тело запроса.' });
      return;
    }
    // Задержка нужна для демонстрации состояния отправки.
    await setTimeout(550);
    const parsed = loanSchema.safeParse(input);
    if (!parsed.success) {
      sendJson(response, 422, { detail: parsed.error.issues.map(issue => ({ loc: ['body', ...issue.path], msg: issue.message })) });
      return;
    }
    const values = parsed.data;
    switch (values.email.toLowerCase()) {
      case 'validation@booknest.test':
        sendJson(response, 422, { detail: [
          { loc: ['body', 'email'], msg: 'Этот адрес недоступен для уведомлений.' },
          { loc: ['body', 'readerName'], msg: 'Уточните имя читателя.' },
        ] });
        return;
      case 'server@booknest.test':
        sendJson(response, 500, { detail: 'Учебный сбой сервера.' });
        return;
    }
    // Проверка занятости и запись выполняются без асинхронной паузы между ними.
    for (const record of records.values()) {
      if (record.id !== id && record.values.bookId === values.bookId) {
        sendJson(response, 409, { detail: 'Книга уже выдана.' });
        return;
      }
    }
    const record = { id: id || `loan-${randomUUID()}`, values };
    records.set(record.id, record);
    sendJson(response, id ? 200 : 201, record);
  };
}

export function mockLoans(): Plugin {
  const handle = loansHandler();
  return {
    name: 'booknest-mock-loans',
    configureServer(server) {
      server.middlewares.use('/api/loans', (request, response, next) => {
        void handle(request, response).catch(next);
      });
    },
    configurePreviewServer(server) {
      server.middlewares.use('/api/loans', (request, response, next) => {
        void handle(request, response).catch(next);
      });
    },
  };
}
