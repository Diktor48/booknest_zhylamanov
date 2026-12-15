import { z } from 'zod';

const recordIdPattern = /^loan-[0-9a-f-]{36}$/;

export function isLoanId(value: unknown): value is string {
  return typeof value === 'string' && recordIdPattern.test(value);
}

export const loanSchema = z.object({
  readerName: z.string().trim()
    .min(2, 'Введите не менее двух символов.')
    .max(80, 'Введите не более 80 символов.'),
  email: z.string().trim().pipe(z.email('Введите корректный адрес электронной почты.')),
  phone: z.string().trim().regex(/^(?:\+?[0-9]{10,15})?$/, 'Введите от 10 до 15 цифр. В начале можно указать плюс.'),
  bookId: z.string().regex(/^(?:OL\d+W|local-\d+)$/, 'Выберите книгу.'),
  issuedAt: z.iso.date('Введите корректную дату выдачи.'),
  dueDate: z.iso.date('Введите корректную дату возврата.'),
  copies: z.number('Укажите количество экземпляров.').int('Введите целое число.')
    .min(1, 'Укажите от одного до трёх экземпляров.').max(3, 'Укажите от одного до трёх экземпляров.'),
  note: z.string().trim().max(300, 'Введите не более 300 символов.').optional(),
  agree: z.boolean().refine(value => value, 'Подтвердите обязательство вернуть книгу в срок.'),
}).refine(values => values.dueDate > values.issuedAt, {
  path: ['dueDate'],
  message: 'Дата возврата должна быть позже даты выдачи.',
});

export const loanRecordSchema = z.object({
  id: z.string().regex(recordIdPattern),
  values: loanSchema,
});

export type LoanValues = z.infer<typeof loanSchema>;
export type LoanRecord = z.infer<typeof loanRecordSchema>;
