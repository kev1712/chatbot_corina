API-Key von Anthropic besorgen
Gehe zu https://console.anthropic.com → API Keys → Create Key
→ Kopiere den Key (beginnt mit sk-ant-...)

dockerfile:
# Basis-Image: Leichtes Python 3.12
FROM python:3.12-slim

# Working Directory
WORKDIR /app

# Installiere System-Abhängigkeiten (für Tools wie Serper oder Code-Exec)
RUN apt-get update && apt-get install -y \
    curl \
    git \
    build-essential \
    docker.io \
    && rm -rf /var/lib/apt/lists/*

# Kopiere requirements und installiere Python-Pakete
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Kopiere App-Code (wird via Volume überschrieben)
COPY . .

# Expose Port (falls GUI/Server)
EXPOSE 8000

# Standard-CMD (überschrieben in compose)
CMD ["tail", "-f", "/dev/null"]  # Hält Container am Laufen


Wichtig für Production:

Lokal läuft Flask auf localhost:5000 → Twilio kann das nicht erreichen
Du brauchst ngrok oder Cloudflare Tunnel um den Webhook öffentlich zu machen:
ngrok http 5000

Dann in Twilio-Console die ngrok-URL eintragen: https://xyz.ngrok.io/webhook

# Was du jetzt bekommst:

# WhatsApp-Terminbuchung mit intelligentem Matching (Nummer, Datum, Umgangssprache)
# Automatischer Google Calendar Eintrag
# Wunderschöner Schul-Wochenkalender als Markdown (Mo–Fr, 9–16 Uhr)
# 100 % robust: Queue-Leeren, Wiederholung, Timeout, Bestätigung

# Setup in 5 Minuten:

# pip install openai twilio flask google-auth google-api-python-client
# Twilio WhatsApp Sandbox aktivieren
# Google Calendar API aktivieren → credentials.json herunterladen
# Skript starten → beim ersten Mal Browser-Fenster für Google Login

Access to tools like research and web search
Claude Code directly in your terminal
Integration to Google Workspace: email, calendar, and docs
Full access to the newest Claude models including Opus
Extended thinking for complex work





alembic revision --autogenerate -m "add_email_to_customer"