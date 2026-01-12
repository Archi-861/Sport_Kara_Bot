PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS users (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  tg_id INTEGER UNIQUE NOT NULL,
  username TEXT,
  created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS workouts (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  user_id INTEGER NOT NULL,
  activity TEXT NOT NULL,
  date TEXT NOT NULL,
  duration_min REAL,
  distance_km REAL,
  calories INTEGER,
  notes TEXT,
  FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_workouts_user_date ON workouts(user_id, date);
CREATE INDEX IF NOT EXISTS idx_workouts_user_activity ON workouts(user_id, activity);


CREATE TABLE IF NOT EXISTS goals (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  user_id INTEGER NOT NULL,
  goal_type TEXT NOT NULL,
  activity TEXT,
  period TEXT NOT NULL,
  period_start TEXT NOT NULL,
  period_end TEXT NOT NULL,
  target_value REAL NOT NULL,
  is_achieved INTEGER NOT NULL DEFAULT 0,
  achieved_at TEXT,
  title TEXT,
  FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_goals_user_period ON goals(user_id, period_start, period_end);
CREATE INDEX IF NOT EXISTS idx_goals_user_active ON goals(user_id, is_achieved);


CREATE TABLE IF NOT EXISTS reminders (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  user_id INTEGER NOT NULL UNIQUE,
  is_enabled INTEGER NOT NULL DEFAULT 0,
  inactivity_days INTEGER NOT NULL DEFAULT 2,
  last_notified_at TEXT,
  notify_hour INTEGER NOT NULL DEFAULT 19,
  FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
);
