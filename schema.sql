CREATE TABLE IF NOT EXISTS services (
    id SERIAL PRIMARY KEY,
    name TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS incidents (
    id SERIAL PRIMARY KEY,
    service_id INTEGER REFERENCES services(id) NOT NULL,
    title TEXT NOT NULL,
    description TEXT NOT NULL,
    severity TEXT NOT NULL,
    created_at BIGINT NOT NULL,
    resolved_at BIGINT NOT NULL
);

INSERT INTO services (id, name)
VALUES (1, 'auth-service')
ON CONFLICT (id) DO NOTHING;

INSERT INTO incidents (id, service_id, title, description, severity, created_at, resolved_at)
VALUES (1, 1, 'High latency', 'Response time greater than 2s', 'high', 1732400000, 0)
ON CONFLICT (id) DO NOTHING;