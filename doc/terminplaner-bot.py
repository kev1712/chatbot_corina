import os
import time
from crewai import Agent, Task, Crew, Process
from crewai_tools import BaseTool
from twilio.rest import Client
from flask import Flask, request, Response
from threading import Thread
import queue  # Für die Warteschlange der Antworten

# === KONFIGURATION ===
# Setze deine Twilio-Credentials (aus twilio.com/console)
os.environ["TWILIO_ACCOUNT_SID"] = "dein_twilio_account_sid"
os.environ["TWILIO_AUTH_TOKEN"] = "dein_twilio_auth_token"
os.environ["TWILIO_WHATSAPP_NUMBER"] = "whatsapp:+14155238886"  # Deine Twilio-WhatsApp-Nummer

# OpenAI API-Key für CrewAI
os.environ["OPENAI_API_KEY"] = "dein_openai_api_key"

# Globale Variablen für Antworten (Warteschlange pro Kunde)
antwort_queues = {}  # Dict: Telefonnummer -> Queue für Antwort

# Flask-App für Webhooks (Twilio sendet Antworten hierher)
app = Flask(__name__)

@app.route('/webhook', methods=['POST'])
def webhook():
    from_number = request.form['From']  # Kunden-Nummer
    nachricht = request.form['Body'].strip()  # Antwort des Kunden
    
    if from_number in antwort_queues:
        antwort_queues[from_number].put(nachricht)
        print(f"Empfangen von {from_number}: {nachricht}")
    
    return Response('OK', status=200)

# Starte Flask in einem separaten Thread
def starte_flask():
    app.run(port=5000, debug=False, use_reloader=False)

flask_thread = Thread(target=starte_flask)
flask_thread.daemon = True
flask_thread.start()

# === CUSTOM TOOL: WhatsApp-Nachricht senden ===
class SendeWhatsAppTool(BaseTool):
    name: str = "Sende WhatsApp Nachricht"
    description: str = "Sende eine WhatsApp-Nachricht an einen Kunden mit Terminvorschlägen."

    def _run(self, telefonnummer: str, nachricht: str):
        client = Client(os.environ["TWILIO_ACCOUNT_SID"], os.environ["TWILIO_AUTH_TOKEN"])
        message = client.messages.create(
            from_=os.environ["TWILIO_WHATSAPP_NUMBER"],
            body=nachricht,
            to=telefonnummer  # Format: 'whatsapp:+49123456789'
        )
        print(f"Nachricht gesendet an {telefonnummer}: {nachricht}")
        return f"Nachricht gesendet: {message.sid}"

# === AGENT: Terminplaner ===
terminplaner = Agent(
    role="Terminplaner",
    goal="Plane Termine mit Kunden über WhatsApp, vermeide Kollisionen und erstelle einen Kalender.",
    backstory="Du bist ein effizienter Scheduler, der nacheinander Kunden kontaktiert, auf Antworten wartet und Termine abstimmt.",
    tools=[SendeWhatsAppTool()],
    verbose=True,
    allow_delegation=False
)

# === TASK: Terminplanung durchführen ===
def terminplanung_task(kunden, termine):
    # kunden: Liste von Dicts, z.B. [{"name": "Kunde1", "telefon": "whatsapp:+49123456789"}]
    # termine: Liste verfügbarer Termine, z.B. ["2025-12-15 10:00", "2025-12-15 11:00", ...]
    
    vereinbarte_termine = {}  # Dict: Kunde -> Termin
    verfuegbare_termine = termine.copy()  # Kopie, um zu modifizieren
    
    for kunde in kunden:
        name = kunde["name"]
        telefon = kunde["telefon"]
        
        # Baue Nachricht mit verfügbaren Terminen
        vorschlaege = "\n".join([f"- {t}" for t in verfuegbare_termine])
        nachricht = f"Hallo {name}, bitte wähle einen Termin aus:\n{vorschlaege}\nAntworte mit dem genauen Termin."
        
        # # Sende Nachricht
        # SendeWhatsAppTool().run(telefon, nachricht)
        
        # # Warte auf Antwort (bis zu 5 Minuten, oder passe an)
        # antwort_queues[telefon] = queue.Queue()
        # try:
        #     antwort = antwort_queues[telefon].get(timeout=300)  # Warte 5 Min.
        #     # Überprüfe, ob Termin verfügbar
        #     if antwort in verfuegbare_termine:
        #         vereinbarte_termine[name] = antwort
        #         verfuegbare_termine.remove(antwort)  # Blocke für nächste
        #         print(f"Termin für {name}: {antwort}")
        #     else:
        #         # Fehlerbehandlung: Ungültiger Termin
        #         SendeWhatsAppTool().run(telefon, "Ungültiger Termin. Bitte neu wählen.")
        #         # Hier könnte man rekurrieren, aber für Einfachheit: Überspringen
        # except queue.Empty:
        #     print(f"Keine Antwort von {name} innerhalb der Zeit.")
        #     continue  # Nächster Kunde

        # Option 1: Wiederholung bei ausbleibender Antwort (max. 3 Versuche)
        versuche = 0
        while versuche < 3:
            SendeWhatsAppTool().run(telefon, nachricht)
            try:
                antwort = antwort_queues[telefon].get(timeout=600)  # 10 Min.
                # gültig? → raus aus Schleife
                break
            except queue.Empty:
                versuche += 1
                if versuche < 3:
                    SendeWhatsAppTool().run(telefon, "Erinnerung: Bitte wähle einen Termin!")
    
    # Erstelle Kalender-Übersicht als Markdown
    kalender = "# Terminkalender\n"
    for name, termin in vereinbarte_termine.items():
        kalender += f"- {name}: {termin}\n"
    
    with open("terminkalender.md", "w") as f:
        f.write(kalender)
    
    return kalender

# === CREW ZUSAMMENSTELLEN ===
task = Task(
    description="Führe die Terminplanung aus mit den gegebenen Kunden und Terminen.",
    expected_output="Ein Markdown-Terminkalender mit vereinbarten Terminen.",
    agent=terminplaner,
    # Hier die Funktion als Kontext, aber in CrewAI Tasks ist es deklarativ; wir rufen es manuell
)

crew = Crew(
    agents=[terminplaner],
    tasks=[task],
    process=Process.sequential,
    verbose=2
)

# === AUSFÜHRUNG ===
if __name__ == "__main__":
    # Beispiel-Eingabe
    kunden = [
        {"name": "Kunde A", "telefon": "whatsapp:+49123456789"},  # Ersetze mit realen
        {"name": "Kunde B", "telefon": "whatsapp:+49987654321"}
    ]
    termine = ["2025-12-15 10:00", "2025-12-15 11:00", "2025-12-15 14:00", "2025-12-15 15:00"]
    
    # Starte den Prozess (manuell, da interaktiv)
    print("Starte Terminplanung...")
    kalender = terminplanung_task(kunden, termine)
    print(kalender)
    print("Kalender gespeichert als 'terminkalender.md'")