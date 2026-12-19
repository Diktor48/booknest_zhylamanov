import type { Book } from '../../../shared/model/books';

const PLACEHOLDER_COVER = `${import.meta.env.BASE_URL}img/cover-placeholder.svg`;

interface BookCoverProps { book: Book; className?: string }

export function BookCover({ book, className = 'book-card__cover' }: BookCoverProps) {
  return <img className={className} alt={`Обложка книги «${book.title}»`}
    src={PLACEHOLDER_COVER}
    width={150} height={225} loading="lazy"
    onError={event => {
      const image = event.currentTarget;
      if (!image.src.endsWith('cover-placeholder.svg')) image.src = PLACEHOLDER_COVER;
    }} />;
}
