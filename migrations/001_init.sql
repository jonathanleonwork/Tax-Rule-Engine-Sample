CREATE TABLE IF NOT EXISTS rules (
  id SERIAL PRIMARY KEY,
  name VARCHAR(128) NOT NULL UNIQUE,
  country VARCHAR(32),
  current_version_id INT NULL,
  created_at TIMESTAMP NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS rule_versions (
  id SERIAL PRIMARY KEY,
  rule_id INT NOT NULL REFERENCES rules(id),
  sha VARCHAR(64) NOT NULL,
  payload JSONB NOT NULL,
  created_by VARCHAR(64),
  created_at TIMESTAMP NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS execution_logs (
  id SERIAL PRIMARY KEY,
  rule_id INT NOT NULL REFERENCES rules(id),
  rule_version_id INT NOT NULL REFERENCES rule_versions(id),
  rule_sha VARCHAR(64) NOT NULL,
  input_facts JSONB NOT NULL,
  trace JSONB NOT NULL,
  result JSONB,
  correlation_id VARCHAR(64),
  created_at TIMESTAMP NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_rule_versions_sha ON rule_versions (sha);
CREATE INDEX IF NOT EXISTS idx_rule_versions_payload_country ON rule_versions ((payload->>'country'));
CREATE INDEX IF NOT EXISTS idx_execution_logs_rule_id ON execution_logs (rule_id);
CREATE INDEX IF NOT EXISTS idx_execution_logs_created_at ON execution_logs (created_at);
