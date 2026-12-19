from __future__ import annotations

from datetime import date
from decimal import Decimal
from uuid import UUID

from sqlalchemy import (
    CheckConstraint,
    ForeignKey,
    Identity,
    Index,
    Numeric,
    SmallInteger,
    String,
    Text,
    text,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class Author(Base):
    __tablename__ = "authors"
    id: Mapped[int] = mapped_column(Identity(always=True), primary_key=True)
    name: Mapped[str] = mapped_column(String(160))
    bio: Mapped[str | None] = mapped_column(String(2000))
    books: Mapped[list[Book]] = relationship(back_populates="author", passive_deletes="all")
    __table_args__ = (
        CheckConstraint("btrim(name) <> ''", name="authors_name_present"),
        CheckConstraint("btrim(bio) <> ''", name="authors_bio_present"),
    )


class Book(Base):
    __tablename__ = "books"
    id: Mapped[int] = mapped_column(Identity(always=True), primary_key=True)
    author_id: Mapped[int] = mapped_column(
        ForeignKey("authors.id", name="books_author_fk", ondelete="RESTRICT")
    )
    title: Mapped[str] = mapped_column(String(160))
    isbn: Mapped[str] = mapped_column(String(13), unique=True)
    year: Mapped[int | None] = mapped_column(SmallInteger)
    rating: Mapped[Decimal | None] = mapped_column(Numeric)
    description: Mapped[str | None] = mapped_column(String(2000))
    total_copies: Mapped[int] = mapped_column(server_default=text("1"))
    enabled: Mapped[bool] = mapped_column(server_default=text("true"))
    author: Mapped[Author] = relationship(back_populates="books")
    genre_links: Mapped[list[BookGenre]] = relationship(
        back_populates="book", passive_deletes="all"
    )
    loans: Mapped[list[Loan]] = relationship(back_populates="book", passive_deletes="all")
    genres: Mapped[list[Genre]] = relationship(
        secondary="book_genres", viewonly=True, back_populates="books"
    )
    __table_args__ = (
        CheckConstraint("btrim(title) <> ''", name="books_title_present"),
        CheckConstraint("isbn ~ '^97[89][0-9]{10}$'", name="books_isbn_format"),
        CheckConstraint("year BETWEEN 1 AND 2100", name="books_year_range"),
        CheckConstraint("rating BETWEEN 0 AND 5", name="books_rating_range"),
        CheckConstraint("btrim(description) <> ''", name="books_description_present"),
        CheckConstraint("total_copies >= 0", name="books_stock_nonnegative"),
    )


class Genre(Base):
    __tablename__ = "genres"
    id: Mapped[int] = mapped_column(Identity(always=True), primary_key=True)
    code: Mapped[str] = mapped_column(String(10), unique=True)
    name: Mapped[str] = mapped_column(Text, unique=True)
    book_links: Mapped[list[BookGenre]] = relationship(
        back_populates="genre", passive_deletes="all"
    )
    books: Mapped[list[Book]] = relationship(
        secondary="book_genres", viewonly=True, back_populates="genres"
    )
    __table_args__ = (
        CheckConstraint(
            "code IN ('scifi', 'history', 'poetry', 'cs', 'classic')", name="genres_api_code"
        ),
        CheckConstraint("btrim(name) <> ''", name="genres_name_present"),
    )


class BookGenre(Base):
    __tablename__ = "book_genres"
    book_id: Mapped[int] = mapped_column(
        ForeignKey("books.id", name="book_genres_book_fk", ondelete="CASCADE"), primary_key=True
    )
    genre_id: Mapped[int] = mapped_column(
        ForeignKey("genres.id", name="book_genres_genre_fk", ondelete="RESTRICT"), primary_key=True
    )
    is_primary: Mapped[bool] = mapped_column(server_default=text("false"))
    book: Mapped[Book] = relationship(back_populates="genre_links")
    genre: Mapped[Genre] = relationship(back_populates="book_links")
    __table_args__ = (
        Index("book_genres_one_primary", book_id, unique=True, postgresql_where=text("is_primary")),
    )


class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(Identity(always=True), primary_key=True)
    email: Mapped[str] = mapped_column(Text, unique=True)
    password_hash: Mapped[str | None] = mapped_column(Text)
    is_active: Mapped[bool] = mapped_column(server_default=text("false"))
    role: Mapped[str] = mapped_column(Text, server_default=text("'member'"))
    profile: Mapped[Profile | None] = relationship(back_populates="user", passive_deletes="all")
    loans: Mapped[list[Loan]] = relationship(back_populates="user", passive_deletes="all")
    __table_args__ = (
        CheckConstraint(
            "email = lower(email) AND email ~ '^[^@[:space:]]+@[^@[:space:]]+[.][^@[:space:]]+$'",
            name="users_email_canonical",
        ),
        CheckConstraint("NOT is_active OR password_hash IS NOT NULL", name="users_active_hash"),
        CheckConstraint("role IN ('member', 'librarian')", name="users_role_allowed"),
    )


class Profile(Base):
    __tablename__ = "profiles"
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", name="profiles_user_fk", ondelete="CASCADE"), primary_key=True
    )
    reader_name: Mapped[str] = mapped_column(String(80))
    phone: Mapped[str | None] = mapped_column(String(16))
    user: Mapped[User] = relationship(back_populates="profile")
    __table_args__ = (
        CheckConstraint("length(btrim(reader_name)) >= 2", name="profiles_name_length"),
        CheckConstraint("phone ~ '^[+]?[0-9]{10,15}$'", name="profiles_phone_format"),
    )


class Loan(Base):
    __tablename__ = "loans"
    id: Mapped[UUID] = mapped_column(primary_key=True, server_default=text("gen_random_uuid()"))
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", name="loans_user_fk", ondelete="RESTRICT")
    )
    book_id: Mapped[int] = mapped_column(
        ForeignKey("books.id", name="loans_book_fk", ondelete="RESTRICT")
    )
    issued_at: Mapped[date] = mapped_column(server_default=text("CURRENT_DATE"))
    due_date: Mapped[date] = mapped_column()
    returned_at: Mapped[date | None] = mapped_column()
    copies: Mapped[int] = mapped_column(SmallInteger, server_default=text("1"))
    note: Mapped[str | None] = mapped_column(String(300))
    book: Mapped[Book] = relationship(back_populates="loans")
    user: Mapped[User] = relationship(back_populates="loans")
    __table_args__ = (
        CheckConstraint("copies BETWEEN 1 AND 3", name="loans_copies_range"),
        CheckConstraint("due_date > issued_at", name="loans_due_after_issue"),
        CheckConstraint("returned_at >= issued_at", name="loans_return_order"),
        Index("loans_open_due_idx", due_date, id, postgresql_where=text("returned_at IS NULL")),
        Index("loans_reader_history_idx", user_id, issued_at.desc(), id),
    )
