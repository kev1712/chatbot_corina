-- Tabelle für Kunden
CREATE TABLE IF NOT EXISTS kunden (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    telefon VARCHAR(50) UNIQUE NOT NULL,
    erstellt_am TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Tabelle für Termine
CREATE TABLE IF NOT EXISTS termine (
    id SERIAL PRIMARY KEY,
    kunde_id INTEGER REFERENCES kunden(id) ON DELETE CASCADE,
    termin_zeit TIMESTAMP NOT NULL,
    status VARCHAR(50) DEFAULT 'gebucht',
    notizen TEXT,
    erstellt_am TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(kunde_id, termin_zeit)
);

-- Tabelle für WhatsApp Nachrichten Log
CREATE TABLE IF NOT EXISTS nachrichten_log (
    id SERIAL PRIMARY KEY,
    kunde_id INTEGER REFERENCES kunden(id) ON DELETE CASCADE,
    richtung VARCHAR(20) NOT NULL, -- 'outbound' oder 'inbound'
    nachricht TEXT NOT NULL,
    gesendet_am TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Index für schnellere Abfragen
CREATE INDEX IF NOT EXISTS idx_termine_zeit ON termine(termin_zeit);
CREATE INDEX IF NOT EXISTS idx_kunden_telefon ON kunden(telefon);

-- Beispiel-Daten (optional)
INSERT INTO kunden (name, telefon) VALUES 
    ('Test Kunde', 'whatsapp:+491234567890')
ON CONFLICT (telefon) DO NOTHING;