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

import streamlit as st
from pathlib import Path

from src.utils.logger import configure_development_logging, get_logger
from src.database.connection import DatabaseConnection
from src.ui.styles import AppStyles

# Initialize Logging
configure_development_logging()
logger = get_logger(__name__)


# ==========================================
# APP CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="CRM System",
    page_icon="📇",
    layout="wide",
    initial_sidebar_state="auto",
    menu_items={
        'Get Help': None,
        'Report a bug': None,
        'About': "# CRM System\nProfessionelle Kontaktverwaltung"
    }
)

# Inject Styles
AppStyles.inject_custom_css()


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
    
    # Main Page
    st.title("🏢 CRM System")
    st.markdown("---")
    
    st.markdown("""
    ### Willkommen im CRM System
    
    Navigiere über die Sidebar zu:
    - **📇 Kontakte** - Kontaktverwaltung
    
    """)
    
    # Info Box
    st.info("""
    ℹ️ **Tipp:** 
    - Verwende die Sidebar für Navigation
    - Alle Änderungen werden automatisch in der Datenbank gespeichert
    """)


if __name__ == "__main__":
    logger.info("Starting application...")
    main()