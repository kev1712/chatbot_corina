# whatsapp_terminplaner_final.py
import os
import queue
import time
from datetime import datetime, timedelta
from openai import OpenAI
from twilio.rest import Client
from flask import Flask, request, Response
from threading import Thread
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
import json

# ==================== KONFIGURATION ====================
os.environ["OPENAI_API_KEY"] = "dein_openai_key"
TWILIO_SID = "dein_twilio_sid"
TWILIO_TOKEN = "dein_twilio_token"
TWILIO_NUMBER = "whatsapp:+14155238886"

# Google Calendar Setup (einmalig durchlaufen → token.json wird erstellt)
SCOPES = ['https://www.googleapis.com/auth/calendar.events']
CALENDAR_ID = 'primary'  # oder deine Kalender-ID

client = OpenAI()
twilio_client = Client(TWILIO_SID, TWILIO_TOKEN)

antwort_queues = {}
app = Flask(__name__)

# ==================== FLASK WEBHOOK ====================
@app.route('/webhook', methods=['POST'])
def webhook():
    from_number = request.form['From']
    body = request.form['Body'].strip()
    if from_number not in antwort_queues:
        antwort_queues[from_number] = queue.Queue()
    antwort_queues[from_number].put(body)
    print(f"[{from_number}] {body}")
    return Response('OK', status=200)

def starte_webhook():
    app.run(port=5000, debug=False, use_reloader=False)

Thread(target=starte_webhook, daemon=True).start()

# ==================== GOOGLE CALENDAR HELPER ====================
def get_calendar_service():
    creds = None
    if os.path.exists('token.json'):
        creds = Credentials.from_authorized_user_file('token.json', SCOPES)
    if not creds or not creds.valid:
        flow = InstalledAppFlow.from_client_secrets_file('credentials.json', SCOPES)
        creds = flow.run_local_server(port=0)
        with open('token.json', 'w') as f:
            f.write(creds.to_json())
    return build('calendar', 'v3', credentials=creds)

service = get_calendar_service()

# ==================== LLM MATCHING ====================
def match_termin(antwort: str, termine: list[str]) -> str | None:
    if not termine:
        return None
    termine_text = "\n".join([f"{i+1}. {t}" for i, t in enumerate(termine)])
    prompt = f"""
Verfügbare Termine (exakt so speichern):
{termine_text}

Kunden-Antwort: "{antwort}"

Antworte NUR mit dem exakt passenden Termin (z.B. "2025-12-15 10:00") oder "KEINER".
Beispiele:
- "1" oder "der erste" → {termine[0]}
- "15.12. um 14" → 2025-12-15 14:00
- "morgen früh" → erkenne kontextuell
Nur den Termin oder "KEINER"!
"""
    try:
        resp = client.chat.completions.create(
            model="gpt-4o-mini", messages=[{"role": "user", "content": prompt}],
            temperature=0, max_tokens=50
        )
        result = resp.choices[0].message.content.strip()
        return result if result in termine else None
    except:
        return None

# ==================== WHATSAPP TOOL ====================
def sende_nachricht(to: str, body: str):
    twilio_client.messages.create(from_=TWILIO_NUMBER, to=to, body=body)

# ==================== WOCHENKALENDER REPORT ====================
def generiere_schulkalender(termine_dict: dict):
    # Finde Montag der aktuellen Woche
    heute = datetime.now()
    montag = heute - timedelta(days=heute.weekday())
    tage = [montag + timedelta(days=i) for i in range(5)]
    
    slots = ["09:00-10:00", "10:00-11:00", "11:00-12:00", "14:00-15:00", "15:00-16:00"]
    kalender = "# Schul-Wochenkalender (Termine)\n\n"
    kalender += "| Zeit        | Montag       | Dienstag     | Mittwoch     | Donnerstag   | Freitag      |\n"
    kalender += "|-------------|--------------|--------------|--------------|--------------|--------------|\n"
    
    for slot in slots:
        uhrzeit = slot.split("-")[0]
        zeile = f"| {slot} |"
        for tag in tage:
            datum = tag.strftime("%Y-%m-%d")
            key = f"{datum} {uhrzeit}"
            eintrag = next((name for name, t in termine_dict.items() if t.startswith(key)), "-")
            zeile += f" {eintrag} |"
        kalender += zeile + "\n"
    kalender += "\n\n**Legende:** Name = gebuchter Kunde | - = frei\n"
    
    with open("Schul_Wochenkalender.md", "w", encoding="utf-8") as f:
        f.write(kalender)
    return kalender

# ==================== HAUPTFUNKTION ====================
def terminplanung_durchführen(kunden: list[dict], termine: list[str]):
    gebuchte_termine = {}
    verfügbar = termine.copy()
    
    print("Starte Terminplanung mit WhatsApp...")
    
    for kunde in kunden:
        name = kunde["name"]
        telefon = kunde["telefon"]
        
        if telefon not in antwort_queues:
            antwort_queues[telefon] = queue.Queue()
        
        # Leere alte Nachrichten
        while not antwort_queues[telefon].empty():
            try: antwort_queues[telefon].get_nowait()
            except: break
        
        max_versuche = 3
        gewaehlt = None
        
        for versuch in range(1, max_versuche + 1):
            vorschläge = "\n".join([f"{i+1}. {t}" for i, t in enumerate(verfügbar)])
            msg = f"Hallo {name}!\nBitte wähle einen Termin (Versuch {versuch}/{max_versuche}):\n\n{vorschläge}\n\nAntworte mit Nummer oder Datum/Uhrzeit."
            sende_nachricht(telefon, msg)
            
            try:
                antwort = antwort_queues[telefon].get(timeout=400)  # 6+ Min.
                gewaehlt = match_termin(antwort, verfügbar)
                if gewaehlt:
                    gebuchte_termine[name] = gewaehlt
                    verfügbar.remove(gewaehlt)
                    
                    # Google Calendar Eintrag
                    start = datetime.fromisoformat(gewaehlt.replace(" ", "T") + ":00")
                    event = {
                        'summary': f"Termin mit {name}",
                        'start': {'dateTime': start.isoformat(), 'timeZone': 'Europe/Berlin'},
                        'end': {'dateTime': (start + timedelta(hours=1)).isoformat(), 'timeZone': 'Europe/Berlin'},
                    }
                    service.events().insert(calendarId=CALENDAR_ID, body=event).execute()
                    
                    sende_nachricht(telefon, f"Perfekt, {name}! Dein Termin am {gewaehlt} ist gebucht!")
                    break
                else:
                    sende_nachricht(telefon, "Das war kein gültiger Termin. Bitte nochmal genau wie oben.")
            except queue.Empty:
                if versuch < max_versuche:
                    sende_nachricht(telefon, "Keine Antwort – noch ein Versuch...")
        
        if not gewaehlt:
            sende_nachricht(telefon, "Leider keine Buchung. Wir melden uns später.")
    
    # Generiere Schul-Wochenkalender
    report = generiere_schulkalender(gebuchte_termine)
    print("\n" + "="*60)
    print("WOCHENKALENDER ERSTELLT:")
    print(report)
    print("Google Calendar aktualisiert + Schul_Wochenkalender.md gespeichert!")
    print("="*60)

# ==================== START ====================
if __name__ == "__main__":
    # Deine Eingabe
    kunden = [
        {"name": "Anna Müller", "telefon": "whatsapp:+491234567890"},
        {"name": "Tom Schmidt", "telefon": "whatsapp:+491987654321"},
        {"name": "Lena Weber", "telefon": "whatsapp:+491112223344"}
    ]
    
    termine = [
        "2025-12-15 10:00", "2025-12-15 11:00", "2025-12-15 14:00",
        "2025-12-16 10:00", "2025-12-16 15:00",
        "2025-12-17 09:00", "2025-12-17 14:00",
        "2025-12-18 11:00", "2025-12-19 10:00"
    ]
    
    terminplanung_durchführen(kunden, termine)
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