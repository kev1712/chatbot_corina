# whatsapp_scheduler_final.py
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
from sqlalchemy import create_engine, text

# ==================== CONFIGURATION ====================
os.environ["OPENAI_API_KEY"] = os.getenv("OPENAI_API_KEY", "your_openai_key")
TWILIO_SID = os.getenv("TWILIO_SID", "your_twilio_sid")
TWILIO_TOKEN = os.getenv("TWILIO_TOKEN", "your_twilio_token")
TWILIO_NUMBER = os.getenv("TWILIO_NUMBER", "whatsapp:+14155238886")

# Google Calendar Setup
SCOPES = ['https://www.googleapis.com/auth/calendar.events']
CALENDAR_ID = 'primary'

client = OpenAI()
twilio_client = Client(TWILIO_SID, TWILIO_TOKEN)

response_queues = {}
app = Flask(__name__)

# Database connection
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://crewai:changeme123@postgres:5432/crewai_db")
engine = create_engine(DATABASE_URL)

# ==================== FLASK WEBHOOK ====================
@app.route('/webhook', methods=['POST'])
def webhook():
    from_number = request.form['From']
    body = request.form['Body'].strip()
    if from_number not in response_queues:
        response_queues[from_number] = queue.Queue()
    response_queues[from_number].put(body)
    print(f"📩 [{from_number}] {body}")
    return Response('OK', status=200)

def start_webhook():
    app.run(port=5000, debug=False, use_reloader=False)

Thread(target=start_webhook, daemon=True).start()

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

# ==================== DATABASE HELPERS ====================
def save_customer_and_appointment(name: str, phone: str, appointment_time: str):
    """Saves customer and appointment to DB"""
    with engine.connect() as conn:
        # Create or update customer
        result = conn.execute(text("""
            INSERT INTO customers (name, phone) 
            VALUES (:name, :phone)
            ON CONFLICT (phone) 
            DO UPDATE SET name = :name
            RETURNING id
        """), {"name": name, "phone": phone})
        
        customer_id = result.fetchone()[0]
        
        # Save appointment
        conn.execute(text("""
            INSERT INTO appointments (customer_id, appointment_time, status)
            VALUES (:cid, :time, 'booked')
        """), {"cid": customer_id, "time": appointment_time})
        
        conn.commit()
        
    return customer_id

def log_message(customer_id: int, direction: str, message: str):
    """Logs WhatsApp messages to DB"""
    with engine.connect() as conn:
        conn.execute(text("""
            INSERT INTO message_logs (customer_id, direction, message)
            VALUES (:cid, :dir, :msg)
        """), {"cid": customer_id, "dir": direction, "msg": message})
        conn.commit()

def get_customer_id_by_phone(phone: str):
    """Gets customer ID by phone number"""
    with engine.connect() as conn:
        result = conn.execute(text("""
            SELECT id FROM customers WHERE phone = :phone
        """), {"phone": phone})
        row = result.fetchone()
        return row[0] if row else None

# ==================== LLM MATCHING ====================
def match_appointment(response: str, appointments: list[str]) -> str | None:
    if not appointments:
        return None
    appointments_text = "\n".join([f"{i+1}. {a}" for i, a in enumerate(appointments)])
    prompt = f"""
Verfügbare Termine (exakt so speichern):
{appointments_text}

Kunden-Antwort: "{response}"

Antworte NUR mit dem exakt passenden Termin (z.B. "2025-12-15 10:00") oder "NONE".
Beispiele:
- "1" oder "der erste" → {appointments[0]}
- "15.12. um 14" → 2025-12-15 14:00
- "morgen früh" → erkenne kontextuell
Nur den Termin oder "NONE"!
"""
    try:
        resp = client.chat.completions.create(
            model="gpt-4o-mini", messages=[{"role": "user", "content": prompt}],
            temperature=0, max_tokens=50
        )
        result = resp.choices[0].message.content.strip()
        return result if result in appointments else None
    except:
        return None

# ==================== WHATSAPP TOOL ====================
def send_message(to: str, body: str):
    """Sends WhatsApp message AND logs to DB"""
    twilio_client.messages.create(from_=TWILIO_NUMBER, to=to, body=body)
    
    # Log to DB
    customer_id = get_customer_id_by_phone(to)
    if customer_id:
        log_message(customer_id, 'outbound', body)

# ==================== MAIN FUNCTION ====================
def schedule_appointments(customers: list[dict], appointments: list[str], db_engine=None):
    """Main scheduling function with DB integration"""
    global engine
    if db_engine:
        engine = db_engine
    
    available = appointments.copy()
    
    print("🚀 Starte Terminplanung mit WhatsApp + PostgreSQL...")
    
    for customer in customers:
        name = customer["name"]
        phone = customer["phone"]
        
        if phone not in response_queues:
            response_queues[phone] = queue.Queue()
        
        # Clear old messages
        while not response_queues[phone].empty():
            try: response_queues[phone].get_nowait()
            except: break
        
        max_attempts = 3
        selected = None
        
        for attempt in range(1, max_attempts + 1):
            suggestions = "\n".join([f"{i+1}. {a}" for i, a in enumerate(available)])
            msg = f"Hallo {name}!\nBitte wähle einen Termin (Versuch {attempt}/{max_attempts}):\n\n{suggestions}\n\nAntworte mit Nummer oder Datum/Uhrzeit."
            send_message(phone, msg)
            
            try:
                response = response_queues[phone].get(timeout=400)
                
                # Log customer response
                customer_id = get_customer_id_by_phone(phone)
                if customer_id:
                    log_message(customer_id, 'inbound', response)
                
                selected = match_appointment(response, available)
                
                if selected:
                    # Save to DB
                    save_customer_and_appointment(name, phone, selected)
                    available.remove(selected)
                    
                    # Google Calendar entry
                    start = datetime.fromisoformat(selected.replace(" ", "T") + ":00")
                    event = {
                        'summary': f"Termin mit {name}",
                        'start': {'dateTime': start.isoformat(), 'timeZone': 'Europe/Berlin'},
                        'end': {'dateTime': (start + timedelta(hours=1)).isoformat(), 'timeZone': 'Europe/Berlin'},
                    }
                    service.events().insert(calendarId=CALENDAR_ID, body=event).execute()
                    
                    send_message(phone, f"Perfekt, {name}! Dein Termin am {selected} ist gebucht!")
                    break
                else:
                    send_message(phone, "Das war kein gültiger Termin. Bitte nochmal genau wie oben.")
            
            except queue.Empty:
                if attempt < max_attempts:
                    send_message(phone, "Keine Antwort – noch ein Versuch...")
        
        if not selected:
            send_message(phone, "Leider keine Buchung. Wir melden uns später.")
    
    print("✅ Terminplanung abgeschlossen! Alle Daten in PostgreSQL gespeichert.")

# ==================== MAIN ====================
if __name__ == "__main__":
    # Example input
    customers = [
        {"name": "Anna Müller", "phone": "whatsapp:+491234567890"},
        {"name": "Tom Schmidt", "phone": "whatsapp:+491987654321"},
        {"name": "Lena Weber", "phone": "whatsapp:+491112223344"}
    ]
    
    appointments = [
        "2025-12-15 10:00", "2025-12-15 11:00", "2025-12-15 14:00",
        "2025-12-16 10:00", "2025-12-16 15:00",
        "2025-12-17 09:00", "2025-12-17 14:00",
        "2025-12-18 11:00", "2025-12-19 10:00"
    ]
    
    schedule_appointments(customers, appointments)