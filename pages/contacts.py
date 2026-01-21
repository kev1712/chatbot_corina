"""
Customers Page - Main UI
=========================
Hauptseite für Kontaktverwaltung.

Integration:
- Service Layer für Business Logic
- UI Components für wiederverwendbare Elemente
- Error Handling
- State Management
"""

import streamlit as st
from pathlib import Path
import sys

# Path Setup für Imports
sys.path.append(str(Path(__file__).parent.parent))

from src.services.contact_service import ContactService
from src.database.repository import ContactRepository
from src.database.connection import DatabaseConnection
from src.ui.components import UIComponents
from src.ui.styles import AppStyles
from src.utils.exceptions import (
    ContactValidationError,
    DuplicateContactError,
    DatabaseError
)
from src.utils.logger import get_logger, configure_development_logging

# Logger
logger = get_logger(__name__)

# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Kontaktverwaltung",
    page_icon="📇",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Inject Custom CSS
AppStyles.inject_custom_css()


# ==========================================
# INITIALIZATION
# ==========================================

@st.cache_resource
def initialize_service() -> ContactService:
    """
    Initialisiert Service Layer.
    
    Cached für Performance (nur einmal pro App-Session).
    
    Returns:
        ContactService Instanz
    """
    try:
        # Initialisiere Database Connection
        DatabaseConnection.initialize()
        
        # Erstelle Repository
        repository = ContactRepository(
            DatabaseConnection.get_engine()
        )
        
        # Erstelle Service
        service = ContactService(repository)
        
        logger.info("ContactService initialized successfully")
        return service
        
    except Exception as e:
        logger.error(f"Failed to initialize service: {e}", exc_info=True)
        st.error(f"❌ Initialisierungsfehler: {e}")
        st.stop()


# ==========================================
# SESSION STATE MANAGEMENT
# ==========================================

def initialize_session_state():
    """Initialisiert Session State Variablen."""
    
    if 'contacts_loaded' not in st.session_state:
        st.session_state.contacts_loaded = False
    
    if 'show_delete_confirmation' not in st.session_state:
        st.session_state.show_delete_confirmation = False
    
    if 'contact_to_delete' not in st.session_state:
        st.session_state.contact_to_delete = None
    
    if 'search_query' not in st.session_state:
        st.session_state.search_query = ""


# ==========================================
# BUSINESS LOGIC HANDLERS
# ==========================================

def handle_create_contact(name: str, phone: str):
    """
    Handler für Kontakt-Erstellung.
    
    Args:
        name: Kontaktname
        phone: Telefonnummer
    """
    service = initialize_service()
    
    try:
        with UIComponents.create_loading_spinner("Speichere Kontakt..."):
            contact = service.create_contact(name, phone)
        
        UIComponents.show_success_message(
            f"Kontakt '{contact.name}' erfolgreich erstellt!"
        )
        
        # Refresh Contacts
        st.session_state.contacts_loaded = False
        st.rerun()
        
    except ContactValidationError as e:
        UIComponents.show_error_message(f"Validierungsfehler: {e}")
        
    except DuplicateContactError as e:
        UIComponents.show_error_message(str(e))
        
    except DatabaseError as e:
        UIComponents.show_error_message(f"Datenbankfehler: {e}")
        logger.error(f"Database error: {e}", exc_info=True)
        
    except Exception as e:
        UIComponents.show_error_message(f"Unerwarteter Fehler: {e}")
        logger.error(f"Unexpected error: {e}", exc_info=True)


def handle_delete_contact(contact_id: int):
    """
    Handler für Kontakt-Löschung.
    
    Args:
        contact_id: ID des zu löschenden Kontakts
    """
    # Zeige Confirmation Dialog
    st.session_state.show_delete_confirmation = True
    st.session_state.contact_to_delete = contact_id


def confirm_delete_contact():
    """Bestätigt und führt Löschung aus."""
    service = initialize_service()
    contact_id = st.session_state.contact_to_delete
    
    try:
        with UIComponents.create_loading_spinner("Lösche Kontakt..."):
            success = service.delete_contact(contact_id)
        
        if success:
            UIComponents.show_success_message("Kontakt erfolgreich gelöscht!")
            st.session_state.contacts_loaded = False
        else:
            UIComponents.show_warning_message("Kontakt nicht gefunden")
        
        # Reset State
        st.session_state.show_delete_confirmation = False
        st.session_state.contact_to_delete = None
        
        st.rerun()
        
    except Exception as e:
        UIComponents.show_error_message(f"Fehler beim Löschen: {e}")
        logger.error(f"Delete error: {e}", exc_info=True)


def cancel_delete():
    """Bricht Löschung ab."""
    st.session_state.show_delete_confirmation = False
    st.session_state.contact_to_delete = None
    st.rerun()


# ==========================================
# UI RENDERING
# ==========================================

def render_header():
    """Rendert Page Header."""
    st.title("📇 Kontaktverwaltung")
    st.markdown("---")


def render_contact_form():
    """Rendert Kontakt-Eingabeformular."""
    st.subheader("➕ Neuen Kontakt hinzufügen")
    
    UIComponents.create_contact_form(
        on_submit=handle_create_contact,
        form_key="add_contact_form"
    )


def render_contact_list():
    """Rendert Kontakt-Liste."""
    service = initialize_service()
    
    st.divider()
    st.subheader("📋 Kontakte")
    
    try:
        # Lade Kontakte
        with UIComponents.create_loading_spinner("Lade Kontakte..."):
            contacts = service.get_all_contacts()
        
        # Statistiken
        UIComponents.create_stats_cards({
            "Gesamt Kontakte": len(contacts),
            "Diese Woche": 0,  # TODO: Implementieren
            "Heute": 0  # TODO: Implementieren
        })
        
        st.divider()
        
        # Such-Box
        search_query = UIComponents.create_search_box(
            placeholder="Name oder Telefonnummer suchen..."
        )
        
        # Filtere Kontakte
        if search_query:
            filtered_contacts = [
                c for c in contacts
                if search_query.lower() in c.name.lower()
                or search_query in c.phone
            ]
            
            if not filtered_contacts:
                UIComponents.show_info_message(
                    f"Keine Kontakte gefunden für '{search_query}'"
                )
                return
        else:
            filtered_contacts = contacts
        
        # Zeige Kontakte
        UIComponents.create_contact_table(
            contacts=filtered_contacts,
            on_delete=handle_delete_contact,
            show_actions=True
        )
        
    except Exception as e:
        UIComponents.show_error_message(f"Fehler beim Laden: {e}")
        logger.error(f"Load error: {e}", exc_info=True)


def render_delete_confirmation():
    """Rendert Delete Confirmation Dialog."""
    if st.session_state.show_delete_confirmation:
        UIComponents.create_confirmation_dialog(
            title="Kontakt wirklich löschen?",
            message="Diese Aktion kann nicht rückgängig gemacht werden.",
            on_confirm=confirm_delete_contact,
            on_cancel=cancel_delete,
            confirm_label="Ja, löschen",
            cancel_label="Abbrechen"
        )


# ==========================================
# MAIN APP
# ==========================================

def main():
    """Main Application Entry Point."""
    
    # Initialize
    initialize_session_state()
    
    # Render UI
    render_header()
    render_contact_form()
    render_contact_list()
    render_delete_confirmation()


if __name__ == "__main__":
    # Configure Logging
    configure_development_logging()
    
    # Run App
    main()