"""
Main Application Entry Point
=============================
Haupt-Einstiegspunkt der Streamlit App.

Verantwortlichkeiten:
- App-Konfiguration
- Navigation Setup
- Logging Initialisierung
- Database Setup
"""

from src.database.connection import DatabaseConnection
from src.utils.logger import configure_development_logging, get_logger

# app.py – WhatsApp Appointment Scheduler with PostgreSQL
import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
import os
from sqlalchemy import create_engine, text
import threading
# from whatsapp_scheduler import schedule_appointments
import models

# Initialize Logging
configure_development_logging()
logger = get_logger(__name__)

# ==========================================
# DATABASE INITIALIZATION
# ==========================================

@st.cache_resource
def initialize_database():
    """Initialisiert Database Connection."""
    try:
        DatabaseConnection.initialize()
        logger.info("Database initialized")
    except Exception as e:
        logger.error(f"Database initialization failed: {e}", exc_info=True)
        st.error(f"❌ Datenbankfehler: {e}")
        st.stop()

# ==========================================
# MAIN APP
# ==========================================

def main():
    """Main Application."""
    
    # Initialize Database
    initialize_database()
    
    # # Main Page
    # st.title("🏢 CRM System")
    # st.markdown("---")
    
    # st.markdown("""
    # ### Willkommen im CRM System
    
    # Navigiere über die Sidebar zu:
    # - **📇 Kontakte** - Kontaktverwaltung
    
    # """)
    
    # # Info Box
    # st.info("""
    # ℹ️ **Tipp:** 
    # - Verwende die Sidebar für Navigation
    # - Alle Änderungen werden automatisch in der Datenbank gespeichert
    # """)

    dashboard_page = st.Page("pages/dashboard.py", title="Dashboard")  # Oder eine andere Hauptseite
    customers_page = st.Page("pages/customers.py", title="Kontakte verwalten")
    appointment_page = st.Page("pages/appointments.py", title="Termine verwalten")  # Oder eine andere Hauptseite
    calendar_page = st.Page("pages/calendar.py", title="Kalendar verwalten")  # Oder eine andere Hauptseite


    pg = st.navigation([dashboard_page, customers_page, appointment_page, calendar_page])
    pg.run()


if __name__ == "__main__":
    logger.info("Starting application...")
    main()

# ==================== DATABASE SETUP ====================
# DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://crewai:secret123@db:5432/crewai")
# engine = create_engine(DATABASE_URL)

# def get_db_connection():
#     """Helper function for DB connection"""
#     return engine.connect()

# # Datenbank initialisieren
# @st.cache_resource
# def init_db():
#     # PostgreSQL Connection String
#     # Format: postgresql://username:password@host:port/database
#     DATABASE_URL = "postgresql://crewai:secret123@db:5432/crewai"
    
#     engine = create_engine(DATABASE_URL, echo=False)
#     Base.metadata.create_all(engine)
#     Session = sessionmaker(bind=engine)
#     return engine, Session

# engine, Session = init_db()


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

# ==================== TITLE ====================
# header_col1, header_col2 = st.columns([1, 4])
# with header_col1:
#     st.image("https://em-content.zobj.net/source/telegram/358/calendar_1f4c5.webp", width=100)
# with header_col2:
#     st.markdown('<p class="big-font">WhatsApp Terminplaner Pro</p>', unsafe_allow_html=True)

# st.markdown("**Plane Termine mit Kunden per WhatsApp – vollautomatisch mit PostgreSQL Backend**")

# ==================== STATISTICS ====================
# statistics = get_statistics()
# metric_col1, metric_col2, metric_col3, metric_col4 = st.columns(4)

# with metric_col1:
#     st.metric("👥 Kunden", statistics["total_customers"])
# with metric_col2:
#     st.metric("📅 Termine gesamt", statistics["total_appointments"])
# with metric_col3:
#     st.metric("✅ Gebucht", statistics["booked_appointments"])
# with metric_col4:
#     st.metric("⏰ Kommend", statistics["upcoming_appointments"])





# ==================== SIDEBAR – INPUT ====================
with st.sidebar:

    st.info(st.__version__)

    # st.write("hello world")
    st.header("🚀 Neue Terminrunde starten")
    st.info("Trage Kunden & Termine ein – dann klick auf Start!")

    customer_input = st.text_area(
        "Kunden (Name, WhatsApp-Nummer pro Zeile)",
        height=200,
        placeholder="Anna Müller, whatsapp:+491234567890\nTom Schmidt, whatsapp:+491987654321"
    )

    appointment_input = st.text_area(
        "Verfügbare Termine (einer pro Zeile)",
        height=200,
        placeholder="2025-12-15 10:00\n2025-12-15 11:00\n2025-12-15 14:00"
    )

    if st.button("📲 Terminplanung starten", type="primary", use_container_width=True):
        if not customer_input.strip() or not appointment_input.strip():
            st.error("⚠️ Bitte Kunden und Termine eingeben!")
        else:
            with st.spinner("📱 Kontaktiere Kunden per WhatsApp..."):
                customer_list = []
                for input_line in customer_input.split("\n"):
                    if "," in input_line:
                        customer_name, customer_phone = input_line.split(",", 1)
                        customer_list.append({
                            "name": customer_name.strip(), 
                            "phone": customer_phone.strip()
                        })

                appointment_list = [
                    appointment.strip() 
                    for appointment in appointment_input.split("\n") 
                    if appointment.strip()
                ]

                # Start in separate thread
                threading.Thread(
                    target=schedule_appointments,
                    args=(customer_list, appointment_list, engine),
                    daemon=True
                ).start()

                st.success("✅ Terminplanung gestartet! Kunden werden nacheinander angeschrieben.")
                st.balloons()



# header = st.container()
# with header:
#     col1, col2 = st.columns([3, 1])
#     with col1:
#         st.title("Dashboard")
#     with col2:
#         st.selectbox("Sprache", ["DE", "EN"])

# st.divider()  # Trennlinie
# st.write("Hauptinhalt hier...")

# col1, col2, col3 = st.columns([3, 1, 1])

# with col1:
#     st.title("Meine App")

# with col2:
#     st.write("Benutzer: Max")

# with col3:
#     if st.button("Logout"):
#         st.write("Ausgeloggt")