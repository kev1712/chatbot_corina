📋 Command Reference
Komplette Übersicht aller verfügbaren Befehle - sowohl mit Makefile als auch direkte Docker-Commands.

🚀 Grundlegende Operationen
Application starten
Mit Makefile:

bash
make up
Ohne Makefile:

bash
docker-compose up -d
Was passiert:

Startet PostgreSQL Container
Startet Streamlit Container
Führt Migrations automatisch aus
App verfügbar unter http://localhost:8501
Application stoppen
Mit Makefile:

bash
make down
Ohne Makefile:

bash
docker-compose down
Application neu starten (mit Auto-Migration)
Mit Makefile:

bash
make restart
Ohne Makefile:

bash
docker-compose restart streamlit_app
Wichtig: Migrations werden automatisch beim Restart ausgeführt!

Logs anzeigen
Mit Makefile:

bash
make logs
Ohne Makefile:

bash
docker-compose logs -f streamlit_app

# Oder beide Container:
docker-compose logs -f

# Nur PostgreSQL:
docker-compose logs -f postgres
Container neu bauen
Mit Makefile:

bash
make rebuild
Ohne Makefile:

bash
docker-compose up --build -d
🗄️ Database Migrations
Erste Migration erstellen (Initial Setup)
Mit Makefile:

bash
make init-db
Ohne Makefile:

bash
docker-compose run --rm streamlit_app alembic revision --autogenerate -m "Initial migration"
Wann: Beim allerersten Setup, wenn noch keine Migrations existieren.

Neue Migration erstellen (nach Schema-Änderung)
Mit Makefile:

bash
make new-migration
# Dann Namen eingeben, z.B.: add_email_to_customer
Ohne Makefile:

bash
docker-compose run --rm streamlit_app alembic revision --autogenerate -m "add_email_to_customer"
Workflow:

Ändere models.py (z.B. neue Spalte hinzufügen)
Führe diesen Befehl aus
Neue Migration wird in alembic/versions/ erstellt
Restart App um Migration anzuwenden
Migration Status anzeigen
Mit Makefile:

bash
make status
Ohne Makefile:

bash
# Aktuelle Version:
docker-compose run --rm streamlit_app alembic current

# Komplette History:
docker-compose run --rm streamlit_app alembic history

# Detaillierte Info:
docker-compose run --rm streamlit_app alembic show head
Migrations manuell ausführen
Mit Makefile:

bash
make migrate
Ohne Makefile:

bash
docker-compose run --rm streamlit_app alembic upgrade head

# Oder zu spezifischer Version:
docker-compose run --rm streamlit_app alembic upgrade abc123
Hinweis: Normalerweise nicht nötig, da Migrations beim App-Start automatisch laufen!

Letzte Migration rückgängig machen (Rollback)
Mit Makefile:

bash
make rollback
Ohne Makefile:

bash
# Eine Version zurück:
docker-compose run --rm streamlit_app alembic downgrade -1

# Zu spezifischer Version:
docker-compose run --rm streamlit_app alembic downgrade abc123

# Alles zurückrollen:
docker-compose run --rm streamlit_app alembic downgrade base
Datenbank komplett zurücksetzen (⚠️ LÖSCHT ALLE DATEN!)
Mit Makefile:

bash
make reset
# Bestätigung erforderlich!
Ohne Makefile:

bash
# Container stoppen und Volumes löschen:
docker-compose down -v

# Neu starten (Migrations laufen automatisch):
docker-compose up -d
Wichtig: -v Flag löscht alle Daten im PostgreSQL Volume!

🔍 Database Inspection
Tabellen anzeigen
Mit Makefile:

bash
make tables
Ohne Makefile:

bash
docker exec -it crewai_postgres psql -U crewai -d crewai_db -c "\dt"

# Mit Details:
docker exec -it crewai_postgres psql -U crewai -d crewai_db -c "\d+ customers"
PostgreSQL Shell öffnen
Mit Makefile:

bash
make db-shell
Ohne Makefile:

bash
docker exec -it crewai_postgres psql -U crewai -d crewai_db
In der Shell kannst du dann:

sql
-- Alle Tabellen zeigen
\dt

-- Tabellenstruktur anzeigen
\d customers

-- Daten abfragen
SELECT * FROM customers;

-- Anzahl Einträge
SELECT COUNT(*) FROM appointments;

-- Shell verlassen
\q
SQL-Query direkt ausführen
Ohne Makefile:

bash
# Einfache Query:
docker exec -it crewai_postgres psql -U crewai -d crewai_db -c "SELECT COUNT(*) FROM customers;"

# Formatierte Ausgabe:
docker exec -it crewai_postgres psql -U crewai -d crewai_db -c "SELECT * FROM customers LIMIT 5;"
🔧 Container Management
Container Status prüfen
bash
# Alle laufenden Container:
docker-compose ps

# Oder mit Docker direkt:
docker ps

# Nur gestoppte Container:
docker ps -a
In Container einloggen (Shell)
bash
# Streamlit Container:
docker exec -it crewai_streamlit bash

# PostgreSQL Container:
docker exec -it crewai_postgres bash

# Mit sh statt bash (Alpine Linux):
docker exec -it crewai_postgres sh
Container-Logs in Datei speichern
bash
# Streamlit Logs:
docker-compose logs streamlit_app > streamlit.log

# Alle Logs:
docker-compose logs > all_logs.log

# PostgreSQL Logs:
docker-compose logs postgres > postgres.log
Ressourcen-Nutzung anzeigen
bash
# CPU/Memory Usage:
docker stats

# Nur für bestimmten Container:
docker stats crewai_streamlit

# Disk Usage:
docker system df
💾 Backup & Restore
Datenbank Backup erstellen
bash
# Backup in Datei:
docker exec crewai_postgres pg_dump -U crewai crewai_db > backup_$(date +%Y%m%d_%H%M%S).sql

# Komprimiertes Backup:
docker exec crewai_postgres pg_dump -U crewai crewai_db | gzip > backup.sql.gz

# Nur Schema (ohne Daten):
docker exec crewai_postgres pg_dump -U crewai --schema-only crewai_db > schema.sql
Datenbank Restore
bash
# Aus SQL-Datei:
docker exec -i crewai_postgres psql -U crewai crewai_db < backup.sql

# Aus komprimierter Datei:
gunzip -c backup.sql.gz | docker exec -i crewai_postgres psql -U crewai crewai_db

# Vorher DB leeren (optional):
docker exec -it crewai_postgres psql -U crewai -d crewai_db -c "DROP SCHEMA public CASCADE; CREATE SCHEMA public;"
🧪 Testing & Debugging
Testdaten in DB einfügen
bash
docker exec -it crewai_postgres psql -U crewai -d crewai_db -c "
INSERT INTO customers (name, phone) VALUES 
('Test User 1', 'whatsapp:+491111111111'),
('Test User 2', 'whatsapp:+492222222222');
"
Migration-Script testen (Dry-Run)
bash
# Zeigt SQL ohne auszuführen:
docker-compose run --rm streamlit_app alembic upgrade head --sql

# Für Rollback:
docker-compose run --rm streamlit_app alembic downgrade -1 --sql
Python-Code in Container ausführen
bash
# Direkt Python Shell:
docker exec -it crewai_streamlit python

# Script ausführen:
docker exec -it crewai_streamlit python -c "from models import Customer; print(Customer.__tablename__)"

# Interaktive IPython Shell (falls installiert):
docker exec -it crewai_streamlit ipython
🌐 Network & Ports
Ports prüfen
bash
# Welche Ports sind exposed:
docker-compose ps

# Oder direkt:
docker port crewai_streamlit
docker port crewai_postgres
Netzwerk inspizieren
bash
# Alle Docker Networks:
docker network ls

# Details zum crewai_network:
docker network inspect crewai_network

# Welche Container sind im Network:
docker network inspect crewai_network --format '{{range .Containers}}{{.Name}} {{end}}'
🗂️ Volume Management
Volumes anzeigen
bash
# Alle Volumes:
docker volume ls

# Details zum postgres_data Volume:
docker volume inspect crewai_postgres_data
Volume Backup
bash
# PostgreSQL Daten sichern:
docker run --rm \
  -v crewai_postgres_data:/data \
  -v $(pwd):/backup \
  alpine tar czf /backup/postgres_backup.tar.gz /data
Volume Restore
bash
# Daten wiederherstellen:
docker run --rm \
  -v crewai_postgres_data:/data \
  -v $(pwd):/backup \
  alpine tar xzf /backup/postgres_backup.tar.gz -C /
🔐 Environment & Secrets
Environment Variablen prüfen
bash
# Alle Env Vars im Container:
docker exec crewai_streamlit env

# Spezifische Variable:
docker exec crewai_streamlit printenv DATABASE_URL

# Aus docker-compose:
docker-compose config
.env Datei neu laden
bash
# Nach Änderungen in .env:
docker-compose down
docker-compose up -d

# Oder nur Neustart:
docker-compose restart
🚨 Troubleshooting
Probleme mit Migrations
bash
# 1. Aktuellen Status prüfen
docker-compose run --rm streamlit_app alembic current

# 2. Logs ansehen
docker-compose logs streamlit_app | grep -i migration

# 3. Manuell migrieren
docker-compose run --rm streamlit_app alembic upgrade head

# 4. Bei Fehlern: Letzte Migration rollback
docker-compose run --rm streamlit_app alembic downgrade -1
PostgreSQL verbindet nicht
bash
# 1. Container läuft?
docker ps | grep postgres

# 2. Health check:
docker exec crewai_postgres pg_isready -U crewai

# 3. Logs prüfen:
docker-compose logs postgres

# 4. Manuell verbinden testen:
docker exec -it crewai_postgres psql -U crewai -d crewai_db -c "SELECT 1;"
Container crasht beim Start
bash
# 1. Logs ansehen:
docker-compose logs streamlit_app

# 2. Letzten Exit-Code:
docker inspect crewai_streamlit --format='{{.State.ExitCode}}'

# 3. Container im Debug-Modus starten:
docker-compose run --rm streamlit_app bash

# 4. Komplett neu bauen:
docker-compose down
docker-compose build --no-cache
docker-compose up -d
Ports bereits belegt
bash
# Welcher Prozess nutzt Port 5432?
lsof -i :5432

# Oder mit netstat:
netstat -tuln | grep 5432

# Process killen (macOS/Linux):
kill -9 $(lsof -ti:5432)
Disk Space Probleme
bash
# Docker aufräumen:
docker system prune -a

# Volumes aufräumen (⚠️ Vorsicht!):
docker volume prune

# Nur alte/ungenutzte Images:
docker image prune -a

# Alles aufräumen (⚠️ ALLES löschen!):
docker system prune -a --volumes
📊 Monitoring & Performance
Resource Limits setzen
In docker-compose.yml:

yaml
streamlit_app:
  deploy:
    resources:
      limits:
        cpus: '2'
        memory: 2G
      reservations:
        memory: 512M
Query Performance testen
bash
# EXPLAIN für Query:
docker exec -it crewai_postgres psql -U crewai -d crewai_db -c "
EXPLAIN ANALYZE SELECT * FROM appointments WHERE customer_id = 1;
"

# Slow Query Log aktivieren:
docker exec -it crewai_postgres psql -U crewai -d crewai_db -c "
ALTER SYSTEM SET log_min_duration_statement = 1000;
SELECT pg_reload_conf();
"
🎯 Quick Reference
Häufigste Commands
bash
# Starten
docker-compose up -d

# Stoppen
docker-compose down

# Logs
docker-compose logs -f streamlit_app

# Neue Migration
docker-compose run --rm streamlit_app alembic revision --autogenerate -m "name"

# DB Shell
docker exec -it crewai_postgres psql -U crewai -d crewai_db

# Neustart
docker-compose restart streamlit_app

# Reset (⚠️)
docker-compose down -v && docker-compose up -d
📚 Weitere Ressourcen
Docker Compose Docs: https://docs.docker.com/compose/
Alembic Docs: https://alembic.sqlalchemy.org/
PostgreSQL Docs: https://www.postgresql.org/docs/
Streamlit Docs: https://docs.streamlit.io/
💡 Tipp: Für die meisten Operationen kannst du einfach die Makefile-Commands nutzen (make <command>). Diese Übersicht zeigt dir die darunterliegenden Docker-Befehle für mehr Kontrolle und Verständnis.

