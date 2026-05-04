CREATE TABLE IF NOT EXISTS activity_log (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 timestamp DATETIME NOT NULL,
 lead_id TEXT NOT NULL,
 lead_ref TEXT NOT NULL,
 lead_name TEXT,
 email_display TEXT,
 event_type TEXT NOT NULL,
 actor TEXT NOT NULL,
 event_detail TEXT NOT NULL,
 previous_value TEXT,
 new_value TEXT
);
