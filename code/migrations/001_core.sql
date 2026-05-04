CREATE TABLE IF NOT EXISTS clients (
 id UUID PRIMARY KEY,
 license_key_hash VARCHAR(64) UNIQUE NOT NULL,
 client_id VARCHAR(20) NOT NULL,
 platform VARCHAR(12) NOT NULL,
 plan_state VARCHAR(20) NOT NULL,
 trial_start TIMESTAMP NOT NULL,
 trial_end TIMESTAMP NOT NULL,
 license_status VARCHAR(20) DEFAULT 'trial',
 last_active_at TIMESTAMP,
 instance_status VARCHAR(20) DEFAULT 'active',
 created_at TIMESTAMP DEFAULT NOW(),
 updated_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS leads (
 id UUID PRIMARY KEY,
 client_id VARCHAR(20) NOT NULL,
 lead_ref VARCHAR(64) NOT NULL,
 lead_id_sheet VARCHAR(20),
 sequence_state VARCHAR(30) DEFAULT 'NEW',
 score INTEGER DEFAULT 0,
 is_active BOOLEAN DEFAULT TRUE,
 source_tag VARCHAR(30),
 lead_intent VARCHAR(10),
 unsub_at TIMESTAMP,
 bounce_at TIMESTAMP,
 archived_at TIMESTAMP,
 created_at TIMESTAMP DEFAULT NOW(),
 updated_at TIMESTAMP DEFAULT NOW(),
 UNIQUE (client_id, lead_ref)
);

CREATE TABLE IF NOT EXISTS events (
 id UUID PRIMARY KEY,
 client_id VARCHAR(20) NOT NULL,
 lead_ref VARCHAR(64) NOT NULL,
 event_type VARCHAR(40) NOT NULL,
 points_applied INTEGER DEFAULT 0,
 score_after INTEGER,
 metadata JSONB,
 created_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS templates (
 id UUID PRIMARY KEY,
 client_id VARCHAR(20) NOT NULL,
 template_id VARCHAR(10) NOT NULL,
 email_position VARCHAR(5) NOT NULL,
 status VARCHAR(10) DEFAULT 'active',
 unsub_count INTEGER DEFAULT 0,
 bounce_count INTEGER DEFAULT 0,
 times_used INTEGER DEFAULT 0,
 health_score DECIMAL(5,2),
 created_at TIMESTAMP DEFAULT NOW(),
 updated_at TIMESTAMP DEFAULT NOW(),
 UNIQUE (client_id, template_id)
);

CREATE TABLE IF NOT EXISTS audit_log (
 id UUID PRIMARY KEY,
 client_id VARCHAR(20) NOT NULL,
 action VARCHAR(50) NOT NULL,
 actor VARCHAR(20),
 details JSONB,
 ip_address VARCHAR(45),
 created_at TIMESTAMP DEFAULT NOW()
);

ALTER TABLE leads ENABLE ROW LEVEL SECURITY;
ALTER TABLE events ENABLE ROW LEVEL SECURITY;
ALTER TABLE templates ENABLE ROW LEVEL SECURITY;
