-- Database schema for Expense Tracker (ANSI SQL compliant)

-- Create users table
CREATE TABLE users (
  id SERIAL PRIMARY KEY,
  email VARCHAR(255) UNIQUE NOT NULL,
  hashed_password VARCHAR(255) NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create expenses table
CREATE TABLE expenses (
  id SERIAL PRIMARY KEY,
  owner_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
  amount NUMERIC(12,2) NOT NULL,
  category VARCHAR(100),
  description TEXT,
  date DATE NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create indexes for better query performance
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_expenses_owner_id ON expenses(owner_id);
CREATE INDEX idx_expenses_category ON expenses(category);
CREATE INDEX idx_expenses_date ON expenses(date);

-- Sample data (optional - for testing)
-- INSERT INTO users (email, hashed_password) VALUES ('demo@example.com', '$2b$12$fakehashfordemopurposes');
-- INSERT INTO expenses (owner_id, amount, category, description, date) VALUES (1, 250.00, 'Food', 'Lunch at downtown restaurant', '2025-11-01');
-- INSERT INTO expenses (owner_id, amount, category, description, date) VALUES (1, 50.00, 'Transport', 'Uber ride', '2025-11-02');
-- INSERT INTO expenses (owner_id, amount, category, description, date) VALUES (1, 120.00, 'Shopping', 'Groceries', '2025-11-03');
