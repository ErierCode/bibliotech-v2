CREATE TABLE IF NOT EXISTS books (
  id SERIAL PRIMARY KEY,
  title VARCHAR(255) NOT NULL,
  author VARCHAR(255) NOT NULL,
  code VARCHAR(50) NOT NULL UNIQUE,
  status VARCHAR(20) NOT NULL DEFAULT 'Disponible',
  CONSTRAINT books_status_check CHECK (status IN ('Disponible', 'Prestado'))
);

CREATE TABLE IF NOT EXISTS users (
  id SERIAL PRIMARY KEY,
  name VARCHAR(255) NOT NULL,
  identifier VARCHAR(50) NOT NULL UNIQUE,
  contact TEXT
);

CREATE TABLE IF NOT EXISTS loans (
  id SERIAL PRIMARY KEY,
  user_id INT NOT NULL REFERENCES users(id) ON DELETE RESTRICT,
  book_id INT NOT NULL REFERENCES books(id) ON DELETE RESTRICT,
  loan_date TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  due_date TIMESTAMPTZ NOT NULL,
  return_date TIMESTAMPTZ,
  status VARCHAR(20) NOT NULL DEFAULT 'Activo',
  CONSTRAINT loans_status_check CHECK (status IN ('Activo', 'Devuelto'))
);

CREATE UNIQUE INDEX IF NOT EXISTS idx_one_active_loan_per_book
  ON loans (book_id)
  WHERE status = 'Activo';

CREATE INDEX IF NOT EXISTS idx_loans_user_id ON loans (user_id);
CREATE INDEX IF NOT EXISTS idx_loans_status ON loans (status);
