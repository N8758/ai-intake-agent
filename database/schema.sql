CREATE TABLE IF NOT EXISTS records (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    source TEXT NOT NULL,
    source_id TEXT,
    first_name TEXT,
    last_name TEXT,
    full_name TEXT,
    gender TEXT,
    date_of_birth TEXT,
    phone TEXT,
    email TEXT,
    address TEXT,
    city TEXT,
    state TEXT,
    country TEXT,
    condition TEXT,
    appointment_date TEXT,
    appointment_status TEXT,
    lead_status TEXT,
    priority TEXT,
    classification TEXT,

    validation_passed BOOLEAN DEFAULT 0,
    validation_errors TEXT,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS reasoning_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    record_id INTEGER NOT NULL,
    llm_provider TEXT,
    model_name TEXT,
    reasoning TEXT NOT NULL,
    decision TEXT NOT NULL,
    confidence REAL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (record_id) REFERENCES records(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS generated_messages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    record_id INTEGER NOT NULL,
    channel TEXT,
    subject TEXT,
    message TEXT NOT NULL,
    status TEXT DEFAULT 'PENDING',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (record_id) REFERENCES records(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS crm_payloads (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    record_id INTEGER NOT NULL,
    payload TEXT NOT NULL,
    endpoint TEXT,
    response_code INTEGER,
    response_body TEXT,
    status TEXT DEFAULT 'PENDING',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (record_id) REFERENCES records(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS processing_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    record_id INTEGER,
    step_name TEXT NOT NULL,
    status TEXT NOT NULL,
    message TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (record_id) REFERENCES records(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_records_source
ON records(source);

CREATE INDEX IF NOT EXISTS idx_records_priority
ON records(priority);

CREATE INDEX IF NOT EXISTS idx_records_classification
ON records(classification);

CREATE INDEX IF NOT EXISTS idx_reasoning_record
ON reasoning_logs(record_id);

CREATE INDEX IF NOT EXISTS idx_messages_record
ON generated_messages(record_id);

CREATE INDEX IF NOT EXISTS idx_crm_record
ON crm_payloads(record_id);

CREATE INDEX IF NOT EXISTS idx_processing_record
ON processing_logs(record_id);