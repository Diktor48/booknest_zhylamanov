import { useParams } from 'react-router';

export function LoanPage({ mode = 'create' }: { mode?: 'create' | 'edit' }) {
  const { bookId } = useParams();
  const isEdit = mode === 'edit';
  return <main className="site-main loan-page">
    <h1 className="page-title">{isEdit ? 'Редактирование выдачи' : 'Выдача книги'}</h1>
    <p className="page-lead">Заполните форму, чтобы взять книгу из каталога. Поля, отмеченные звёздочкой, обязательны.</p>

    <form className="form" action="/api/loans" method="post">
      <fieldset className="form__group">
        <legend className="form__legend">Данные читателя</legend>
        <p className="form__field">
          <label className="form__label" htmlFor="reader">Имя и фамилия *</label>
          <input className="form__input" id="reader" name="reader_name" type="text" required minLength={2} maxLength={80} autoComplete="name" />
        </p>
        <p className="form__field">
          <label className="form__label" htmlFor="email">E-mail для напоминаний *</label>
          <input className="form__input" id="email" name="email" type="email" required placeholder="student@university.kz" autoComplete="email" />
        </p>
        <p className="form__field">
          <label className="form__label" htmlFor="phone">Телефон</label>
          <input className="form__input" id="phone" name="phone" type="tel" pattern="\+?[0-9]{10,15}" title="От 10 до 15 цифр, можно с плюсом в начале" autoComplete="tel" />
        </p>
      </fieldset>

      <fieldset className="form__group">
        <legend className="form__legend">Параметры выдачи</legend>
        <p className="form__field">
          <label className="form__label" htmlFor="book">Книга *</label>
          <select className="form__select" id="book" name="book_id" defaultValue={bookId ?? ''} required>
            <option value="">Выберите книгу</option>
            <option value="1">Солярис</option>
            <option value="2">Пикник на обочине</option>
            <option value="3">Чистый код</option>
            <option value="5">Евгений Онегин</option>
            <option value="6">SPQR. История Древнего Рима</option>
            {bookId && <option value={bookId}>{bookId}</option>}
          </select>
        </p>
        <p className="form__field">
          <label className="form__label" htmlFor="due">Вернуть до *</label>
          <input className="form__input" id="due" name="due_date" type="date" required min="2026-10-04" />
        </p>
        <p className="form__field">
          <label className="form__label" htmlFor="copies">Количество экземпляров</label>
          <input className="form__input" id="copies" name="copies" type="number" defaultValue="1" min="1" max="3" />
        </p>
        <p className="form__field">
          <label className="form__label" htmlFor="note">Примечание</label>
          <textarea className="form__textarea" id="note" name="note" rows={3} maxLength={300}></textarea>
        </p>
      </fieldset>

      <p className="form__field form__field--check">
        <input className="form__check" id="agree" name="agree" type="checkbox" value="1" required />
        <label className="form__label form__label--inline" htmlFor="agree">Обязуюсь вернуть книгу в срок *</label>
      </p>
        <button className="btn btn--primary" type="submit">{isEdit ? 'Сохранить изменения' : 'Выдать книгу'}</button>
    </form>
  </main>;
}
