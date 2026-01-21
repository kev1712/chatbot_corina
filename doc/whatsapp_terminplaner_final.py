# Füge diese Funktionen zu whatsapp_terminplaner_final.py hinzu

from sqlalchemy import create_engine, text
import os

# DB Connection
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://crewai:secret123@db:5432/crewai")
engine = create_engine(DATABASE_URL)

def speichere_kunde_und_termin(name: str, telefon: str, termin_zeit: str):
    """Speichert Kunde und Termin in der DB"""
    with engine.connect() as conn:
        # Kunde anlegen oder aktualisieren
        result = conn.execute(text("""
            INSERT INTO kunden (name, telefon) 
            VALUES (:name, :tel)
            ON CONFLICT (telefon) 
            DO UPDATE SET name = :name
            RETURNING id
        """), {"name": name, "tel": telefon})
        
        kunde_id = result.fetchone()[0]
        
        # Termin speichern
        conn.execute(text("""
            INSERT INTO termine (kunde_id, termin_zeit, status)
            VALUES (:kid, :zeit, 'gebucht')
            ON CONFLICT (kunde_id, termin_zeit) DO NOTHING
        """), {"kid": kunde_id, "zeit": termin_zeit})
        
        conn.commit()
        
    return kunde_id

def log_nachricht(kunde_id: int, richtung: str, nachricht: str):
    """Loggt WhatsApp-Nachrichten in die DB"""
    with engine.connect() as conn:
        conn.execute(text("""
            INSERT INTO nachrichten_log (kunde_id, richtung, nachricht)
            VALUES (:kid, :richtung, :msg)
        """), {"kid": kunde_id, "richtung": richtung, "msg": nachricht})
        conn.commit()

def hole_kunde_id_von_telefon(telefon: str):
    """Holt Kunden-ID anhand der Telefonnummer"""
    with engine.connect() as conn:
        result = conn.execute(text("""
            SELECT id FROM kunden WHERE telefon = :tel
        """), {"tel": telefon})
        row = result.fetchone()
        return row[0] if row else None

# ==================== ANGEPASSTE FUNKTIONEN ====================

def sende_nachricht(to: str, body: str):
    """Sendet WhatsApp-Nachricht UND loggt in DB"""
    twilio_client.messages.create(from_=TWILIO_NUMBER, to=to, body=body)
    
    # Log in DB
    kunde_id = hole_kunde_id_von_telefon(to)
    if kunde_id:
        log_nachricht(kunde_id, 'outbound', body)

def terminplanung_durchführen(kunden: list[dict], termine: list[str], db_engine=None):
    """Hauptfunktion mit DB-Integration"""
    global engine
    if db_engine:
        engine = db_engine
    
    verfügbar = termine.copy()
    
    print("Starte Terminplanung mit WhatsApp + PostgreSQL...")
    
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
                antwort = antwort_queues[telefon].get(timeout=400)
                
                # Log Kundenantwort
                kunde_id = hole_kunde_id_von_telefon(telefon)
                if kunde_id:
                    log_nachricht(kunde_id, 'inbound', antwort)
                
                gewaehlt = match_termin(antwort, verfügbar)
                
                if gewaehlt:
                    # Speichere in DB statt JSON
                    speichere_kunde_und_termin(name, telefon, gewaehlt)
                    verfügbar.remove(gewaehlt)
                    
                    # Google Calendar Eintrag (wie bisher)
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
    
    print("Terminplanung abgeschlossen! Alle Daten in PostgreSQL gespeichert.")
