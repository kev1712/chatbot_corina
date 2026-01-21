# app.py – WhatsApp-Terminplaner mit PostgreSQL
import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
import os
from sqlalchemy import create_engine, text
import threading
from whatsapp_terminplaner_final import terminplanung_durchführen

# ==================== DATENBANK SETUP ====================
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://crewai:changeme123@postgres:5432/crewai_db")
engine = create_engine(DATABASE_URL)

def get_db_connection():
    """Hilfsfunktion für DB-Verbindung"""
    return engine.connect()

def hole_alle_termine():
    """Holt alle Termine aus der DB"""
    query = """
        SELECT 
            k.name,
            k.telefon,
            t.termin_zeit,
            t.status,
            t.notizen,
            t.erstellt_am
        FROM termine t
        JOIN kunden k ON t.kunde_id = k.id
        ORDER BY t.termin_zeit
    """
    with get_db_connection() as conn:
        df = pd.read_sql(query, conn)
    return df

def hole_wochenkalender():
    """Generiert Wochenkalender aus DB-Daten"""
    heute = datetime.now()
    montag = heute - timedelta(days=heute.weekday())
    freitag = montag + timedelta(days=4)
    
    query = """
        SELECT 
            k.name,
            t.termin_zeit
        FROM termine t
        JOIN kunden k ON t.kunde_id = k.id
        WHERE t.termin_zeit::date BETWEEN :start AND :end
        AND t.status = 'gebucht'
        ORDER BY t.termin_zeit
    """
    
    with get_db_connection() as conn:
        df = pd.read_sql(query, conn, params={
            "start": montag.date(),
            "end": freitag.date()
        })
    
    return df

def statistiken():
    """Zeigt Statistiken aus der DB"""
    with get_db_connection() as conn:
        result = conn.execute(text("""
            SELECT 
                COUNT(DISTINCT k.id) as gesamt_kunden,
                COUNT(t.id) as gesamt_termine,
                COUNT(CASE WHEN t.status = 'gebucht' THEN 1 END) as gebuchte_termine,
                COUNT(CASE WHEN t.termin_zeit > NOW() THEN 1 END) as kommende_termine
            FROM kunden k
            LEFT JOIN termine t ON k.id = t.kunde_id
        """))
        stats = result.fetchone()
    
    return {
        "kunden": stats[0],
        "termine_gesamt": stats[1],
        "gebucht": stats[2],
        "kommend": stats[3]
    }

# ==================== STREAMLIT DESIGN ====================
st.set_page_config(
    page_title="WhatsApp Terminplaner Pro",
    page_icon="📅",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .big-font {font-size:50px !important; font-weight:bold; text-align:center; color:#1E90FF;}
    .metric-card {padding: 20px; border-radius: 10px; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; text-align: center;}
    .stat-number {font-size: 40px; font-weight: bold;}
    .stat-label {font-size: 14px; opacity: 0.9;}
</style>
""", unsafe_allow_html=True)

# ==================== TITEL ====================
col1, col2 = st.columns([1, 4])
with col1:
    st.image("https://em-content.zobj.net/source/telegram/358/calendar_1f4c5.webp", width=100)
with col2:
    st.markdown('<p class="big-font">WhatsApp Terminplaner Pro</p>', unsafe_allow_html=True)

st.markdown("**Plane Termine mit Kunden per WhatsApp – vollautomatisch mit PostgreSQL Backend**")

# ==================== STATISTIKEN ====================
stats = statistiken()
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("👥 Kunden", stats["kunden"])
with col2:
    st.metric("📅 Termine gesamt", stats["termine_gesamt"])
with col3:
    st.metric("✅ Gebucht", stats["gebucht"])
with col4:
    st.metric("⏰ Kommend", stats["kommend"])

# ==================== SIDEBAR – EINGABE ====================
with st.sidebar:
    st.header("🚀 Neue Terminrunde starten")
    st.info("Trage Kunden & Termine ein – dann klick auf Start!")

    kunden_input = st.text_area(
        "Kunden (Name, WhatsApp-Nummer pro Zeile)",
        height=200,
        placeholder="Anna Müller, whatsapp:+491234567890\nTom Schmidt, whatsapp:+491987654321"
    )

    termine_input = st.text_area(
        "Verfügbare Termine (einer pro Zeile)",
        height=200,
        placeholder="2025-12-15 10:00\n2025-12-15 11:00\n2025-12-15 14:00"
    )

    if st.button("📲 Terminplanung starten", type="primary", use_container_width=True):
        if not kunden_input.strip() or not termine_input.strip():
            st.error("⚠️ Bitte Kunden und Termine eingeben!")
        else:
            with st.spinner("📱 Kontaktiere Kunden per WhatsApp..."):
                kunden = []
                for line in kunden_input.split("\n"):
                    if "," in line:
                        name, tel = line.split(",", 1)
                        kunden.append({"name": name.strip(), "telefon": tel.strip()})

                termine = [t.strip() for t in termine_input.split("\n") if t.strip()]

                # Starte in separatem Thread
                threading.Thread(
                    target=terminplanung_durchführen,
                    args=(kunden, termine, engine),
                    daemon=True
                ).start()

                st.success("✅ Terminplanung gestartet! Kunden werden nacheinander angeschrieben.")
                st.balloons()

# ==================== TABS ====================
tab1, tab2, tab3 = st.tabs(["📅 Wochenkalender", "📋 Alle Termine", "📊 Nachrichtenlog"])

with tab1:
    st.header("Wochenkalender (Mo–Fr)")
    
    if st.button("🔄 Aktualisieren"):
        st.rerun()
    
    try:
        df_woche = hole_wochenkalender()
        
        if not df_woche.empty:
            # Erstelle Pivot-Tabelle für Wochenansicht
            df_woche['tag'] = pd.to_datetime(df_woche['termin_zeit']).dt.strftime('%A')
            df_woche['zeit'] = pd.to_datetime(df_woche['termin_zeit']).dt.strftime('%H:%M')
            
            pivot = df_woche.pivot_table(
                index='zeit',
                columns='tag',
                values='name',
                aggfunc='first',
                fill_value='-'
            )
            
            st.dataframe(pivot, use_container_width=True)
        else:
            st.info("📭 Noch keine Termine diese Woche – starte eine Terminrunde!")
    except Exception as e:
        st.error(f"Fehler beim Laden des Kalenders: {e}")

with tab2:
    st.header("Alle Termine")
    
    try:
        df_termine = hole_alle_termine()
        
        if not df_termine.empty:
            # Formatiere Datum
            df_termine['termin_zeit'] = pd.to_datetime(df_termine['termin_zeit']).dt.strftime('%d.%m.%Y %H:%M')
            df_termine['erstellt_am'] = pd.to_datetime(df_termine['erstellt_am']).dt.strftime('%d.%m.%Y %H:%M')
            
            # Filter nach Status
            status_filter = st.multiselect(
                "Status filtern:",
                options=['gebucht', 'storniert', 'abgeschlossen'],
                default=['gebucht']
            )
            
            df_filtered = df_termine[df_termine['status'].isin(status_filter)]
            
            st.dataframe(
                df_filtered,
                use_container_width=True,
                hide_index=True,
                column_config={
                    "name": "Kunde",
                    "telefon": "Telefon",
                    "termin_zeit": "Termin",
                    "status": "Status",
                    "notizen": "Notizen",
                    "erstellt_am": "Erstellt am"
                }
            )
            
            # Download als CSV
            csv = df_filtered.to_csv(index=False).encode('utf-8')
            st.download_button(
                "📥 Als CSV herunterladen",
                csv,
                "termine.csv",
                "text/csv"
            )
        else:
            st.info("📭 Noch keine Termine vorhanden – starte die Planung!")
    except Exception as e:
        st.error(f"Fehler beim Laden der Termine: {e}")

with tab3:
    st.header("WhatsApp Nachrichtenlog")
    
    try:
        query = """
            SELECT 
                k.name,
                n.richtung,
                n.nachricht,
                n.gesendet_am
            FROM nachrichten_log n
            JOIN kunden k ON n.kunde_id = k.id
            ORDER BY n.gesendet_am DESC
            LIMIT 100
        """
        
        with get_db_connection() as conn:
            df_nachrichten = pd.read_sql(query, conn)
        
        if not df_nachrichten.empty:
            df_nachrichten['gesendet_am'] = pd.to_datetime(df_nachrichten['gesendet_am']).dt.strftime('%d.%m.%Y %H:%M:%S')
            
            st.dataframe(
                df_nachrichten,
                use_container_width=True,
                hide_index=True,
                column_config={
                    "name": "Kunde",
                    "richtung": "Richtung",
                    "nachricht": "Nachricht",
                    "gesendet_am": "Zeitpunkt"
                }
            )
        else:
            st.info("📭 Noch keine Nachrichten geloggt")
    except Exception as e:
        st.error(f"Fehler beim Laden der Nachrichten: {e}")

# ==================== FOOTER ====================
st.markdown("---")
col1, col2, col3 = st.columns(3)
with col1:
    st.markdown("**Stack:** OpenAI • Twilio • PostgreSQL")
with col2:
    st.markdown("**Framework:** Streamlit • CrewAI")
with col3:
    st.markdown("**Version:** 2025 Pro Edition")

st.markdown("<p style='text-align: center; color: grey;'>© 2025 – Der beste WhatsApp-Terminplaner mit PostgreSQL Backend</p>", unsafe_allow_html=True)