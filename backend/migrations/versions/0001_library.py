"""Create the seven BookNest tables and enforce primary genres."""

from alembic import op

revision = "0001"
down_revision = None


def upgrade():
    op.execute("""
CREATE TABLE authors (
    id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name varchar(160) NOT NULL CONSTRAINT authors_name_present CHECK (btrim(name) <> ''),
    bio varchar(2000) CONSTRAINT authors_bio_present CHECK (btrim(bio) <> '')
)
""")
    op.execute("""
CREATE TABLE books (
    id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    author_id integer NOT NULL CONSTRAINT books_author_fk REFERENCES authors ON DELETE RESTRICT,
    title varchar(160) NOT NULL CONSTRAINT books_title_present CHECK (btrim(title) <> ''),
    isbn varchar(13) NOT NULL UNIQUE
        CONSTRAINT books_isbn_format CHECK (isbn ~ '^97[89][0-9]{10}$'),
    year smallint CONSTRAINT books_year_range CHECK (year BETWEEN 1 AND 2100),
    rating numeric CONSTRAINT books_rating_range CHECK (rating BETWEEN 0 AND 5),
    description varchar(2000) CONSTRAINT books_description_present CHECK (btrim(description) <> ''),
    total_copies integer NOT NULL DEFAULT 1
        CONSTRAINT books_stock_nonnegative CHECK (total_copies >= 0),
    enabled boolean NOT NULL DEFAULT true
)
""")
    op.execute("""
CREATE TABLE genres (
    id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    code varchar(10) NOT NULL UNIQUE
        CONSTRAINT genres_api_code CHECK (code IN ('scifi', 'history', 'poetry', 'cs', 'classic')),
    name text NOT NULL UNIQUE CONSTRAINT genres_name_present CHECK (btrim(name) <> '')
)
""")
    op.execute("""
CREATE TABLE book_genres (
    book_id integer CONSTRAINT book_genres_book_fk REFERENCES books ON DELETE CASCADE,
    genre_id integer CONSTRAINT book_genres_genre_fk REFERENCES genres ON DELETE RESTRICT,
    is_primary boolean NOT NULL DEFAULT false,
    PRIMARY KEY (book_id, genre_id)
)
""")
    op.execute("""
CREATE UNIQUE INDEX book_genres_one_primary ON book_genres (book_id) WHERE is_primary
""")
    op.execute("""
CREATE TABLE users (
    id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    email text NOT NULL UNIQUE CONSTRAINT users_email_canonical CHECK (
        email = lower(email) AND email ~ '^[^@[:space:]]+@[^@[:space:]]+[.][^@[:space:]]+$'
    ),
    role text NOT NULL DEFAULT 'reader'
        CONSTRAINT users_role_allowed CHECK (role IN ('reader', 'librarian', 'admin'))
)
""")
    op.execute("""
CREATE TABLE profiles (
    user_id integer PRIMARY KEY CONSTRAINT profiles_user_fk REFERENCES users ON DELETE CASCADE,
    reader_name varchar(80) NOT NULL
        CONSTRAINT profiles_name_length CHECK (length(btrim(reader_name)) >= 2),
    phone varchar(16) CONSTRAINT profiles_phone_format CHECK (phone ~ '^[+]?[0-9]{10,15}$')
)
""")
    op.execute("""
CREATE TABLE loans (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id integer NOT NULL CONSTRAINT loans_user_fk REFERENCES users ON DELETE RESTRICT,
    book_id integer NOT NULL CONSTRAINT loans_book_fk REFERENCES books ON DELETE RESTRICT,
    issued_at date NOT NULL DEFAULT CURRENT_DATE,
    due_date date NOT NULL,
    returned_at date,
    copies smallint NOT NULL DEFAULT 1 CONSTRAINT loans_copies_range CHECK (copies BETWEEN 1 AND 3),
    note varchar(300),
    CONSTRAINT loans_due_after_issue CHECK (due_date > issued_at),
    CONSTRAINT loans_return_order CHECK (returned_at >= issued_at)
)
""")


def downgrade():
    for table in ("loans", "profiles", "users", "book_genres", "genres", "books", "authors"):
        op.drop_table(table)
