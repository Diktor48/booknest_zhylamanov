import { z } from 'zod';

export function day(offset = 0) {
  const date = new Date();
  date.setDate(date.getDate() + offset);
  return [date.getFullYear(), String(date.getMonth() + 1).padStart(2, '0'), String(date.getDate()).padStart(2, '0')].join('-');
}

export const loanSchema = z.object({
  bookId: z.string().regex(/^[1-9]\d*$/, 'Выберите книгу.'),
  dueDate: z.iso.date('Укажите дату возврата.').refine(value => value > day(), 'Выберите дату позднее сегодняшней.'),
  copies: z.number().int().min(1, 'Минимум один экземпляр.').max(3, 'Максимум три экземпляра.'),
  note: z.string().trim().max(300, 'До 300 символов.'),
  reader: z.string().regex(/^(?:[1-9]\d*)?$/, 'Укажите номер читателя.'),
  agree: z.boolean().refine(Boolean, 'Подтвердите обязательство вернуть книгу.'),
});
export type LoanValues = z.infer<typeof loanSchema>;
