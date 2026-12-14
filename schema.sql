CREATE TABLE IF NOT EXISTS dim_date (
    date_key INTEGER PRIMARY KEY,
    full_date DATE NOT NULL UNIQUE,
    year INTEGER NOT NULL,
    month INTEGER NOT NULL CHECK (month BETWEEN 1 AND 12),
    day INTEGER NOT NULL CHECK (day BETWEEN 1 AND 31),
    month_name VARCHAR NOT NULL,
    day_of_week VARCHAR NOT NULL
);

CREATE TABLE IF NOT EXISTS dim_person (
    person_sk INTEGER PRIMARY KEY,
    person_id INTEGER NOT NULL,
    name VARCHAR NOT NULL,
    branch VARCHAR NOT NULL,
    plan VARCHAR NOT NULL CHECK (plan IN ('standart', 'premium')),
    valid_from DATE NOT NULL,
    valid_to DATE,
    is_current BOOLEAN NOT NULL DEFAULT TRUE
);

CREATE TABLE IF NOT EXISTS dim_item (
    item_id INTEGER PRIMARY KEY,
    title VARCHAR NOT NULL,
    category VARCHAR NOT NULL CHECK (category IN ('A', 'B', 'C', 'D')),
    price DOUBLE NOT NULL CHECK (price > 0)
);

CREATE TABLE IF NOT EXISTS fact_events (
    event_id INTEGER PRIMARY KEY,
    person_sk INTEGER NOT NULL REFERENCES dim_person(person_sk),
    person_id INTEGER NOT NULL,
    item_id INTEGER NOT NULL REFERENCES dim_item(item_id),
    date_key INTEGER NOT NULL REFERENCES dim_date(date_key),
    branch VARCHAR NOT NULL,
    event_date DATE NOT NULL,
    quantity INTEGER NOT NULL CHECK (quantity > 0),
    line_amount DOUBLE NOT NULL CHECK (line_amount >= 0)
);
