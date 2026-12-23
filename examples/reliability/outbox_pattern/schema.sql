CREATE TABLE IF NOT EXISTS outbox_dispatches (
    event_id TEXT PRIMARY KEY,
    aggregate_id TEXT NOT NULL,
    event_type TEXT NOT NULL,
    broker_name TEXT NOT NULL,
    dispatched_at TEXT NOT NULL,
    status TEXT NOT NULL
);
