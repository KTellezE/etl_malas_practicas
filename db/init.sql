-- Init schema for ETL workshop
DROP TABLE IF EXISTS raw_customers;
DROP TABLE IF EXISTS customers;

CREATE TABLE raw_customers (
  id TEXT,
  first_name TEXT,
  last_name TEXT,
  email TEXT,
  birth_date TEXT,
  country TEXT,
  signup_date TEXT,
  amount_spent TEXT
);

CREATE TABLE customers (
  customer_id INT PRIMARY KEY,
  full_name TEXT,
  email TEXT,
  birth_date DATE,
  country TEXT,
  signup_date TIMESTAMP,
  amount_spent NUMERIC
);
