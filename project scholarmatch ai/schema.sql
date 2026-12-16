CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    language TEXT NOT NULL DEFAULT 'en',
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS profiles (
    user_id INTEGER PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
    phone TEXT, dob TEXT, gender TEXT, state TEXT, category TEXT,
    education_level TEXT, stream TEXT, course TEXT, institution TEXT,
    year_of_study TEXT, percentage REAL, family_income INTEGER
);

CREATE TABLE IF NOT EXISTS scholarships (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL, provider TEXT NOT NULL, kind TEXT NOT NULL,
    levels TEXT NOT NULL, streams TEXT NOT NULL,
    min_percentage REAL NOT NULL DEFAULT 0,
    max_income INTEGER NOT NULL DEFAULT 0,
    categories TEXT NOT NULL DEFAULT 'ALL',
    gender TEXT NOT NULL DEFAULT 'any',
    states TEXT NOT NULL DEFAULT 'ALL',
    amount TEXT NOT NULL, deadline TEXT NOT NULL,
    apply_url TEXT NOT NULL, portal TEXT NOT NULL,
    description TEXT NOT NULL,
    documents TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS documents (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    doc_type TEXT NOT NULL, original_name TEXT NOT NULL,
    stored_name TEXT NOT NULL, size INTEGER NOT NULL,
    uploaded_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (user_id, doc_type)
);

CREATE TABLE IF NOT EXISTS applications (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    scholarship_id INTEGER NOT NULL REFERENCES scholarships(id) ON DELETE CASCADE,
    status TEXT NOT NULL DEFAULT 'saved',
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (user_id, scholarship_id)
);
