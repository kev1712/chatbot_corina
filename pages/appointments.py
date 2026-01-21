"""
Appointments Page - Main UI
============================
Hauptseite für Terminverwaltung.

Features:
- Termin-Formular (Erstellen/Bearbeiten)
- Termin-Liste (Tabelle)
- Kontakt-Zuweisung
- Filter & Suche
"""

import streamlit as st
from pathlib import Path
import sys
import os
from datetime import date, time

sys.path.append(str(Path(__file__).parent.parent))

from src.services.appointment_service import AppointmentService
from src.services.contact_service import ContactService
from src.database.appointment_repository import AppointmentRepository
from src.database.repository import ContactRepository
from src.database.connection import DatabaseConnection
from src.ui.components import UIComponents
from src.ui.appointment_form import create_appointment_form
from src.ui.styles import AppStyles
from src.utils.exceptions import (
    ContactValidationError,
    DatabaseError
)
from src.utils.logger import get_logger, configure_development_logging

logger = get_logger(__name__)

# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Terminverwaltung",
    page_icon="📅",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# AppStyles.inject_custom_css()


# ==========================================
# INITIALIZATION
# ==========================================

IS_PRODUCTION = os.getenv('ENVIRONMENT') == 'production'

def initialize_services_impl():
    """Service Initialisierung."""
    try:
        DatabaseConnection.initialize()
        engine = DatabaseConnection.get_engine()
        
        # Repositories
        appointment_repo = AppointmentRepository(engine=engine)
        contact_repo = ContactRepository(engine=engine)
        
        # Services
        appointment_service = AppointmentService(appointment_repo)
        contact_service = ContactService(contact_repo)
        
        logger.info("Services initialized")
        return appointment_service, contact_service
        
    except Exception as e:
        logger.error(f"Failed to initialize services: {e}", exc_info=True)
        st.error(f"❌ Initialisierungsfehler: {e}")
        st.stop()

# Conditional Caching
if IS_PRODUCTION:
    initialize_services = st.cache_resource(initialize_services_impl)
else:
    initialize_services = initialize_services_impl


# ==========================================
# SESSION STATE
# ==========================================

def initialize_session_state():
    """Initialisiert Session State."""
    if 'appointments_loaded' not in st.session_state:
        st.session_state.appointments_loaded = False


# ==========================================
# BUSINESS LOGIC HANDLERS
# ==========================================

def handle_create_appointment(
    appointment_date: date,
    appointment_time: time,
    notes: str,
    contact_id: int
):
    """Handler für Termin-Erstellung."""
    appointment_service, _ = initialize_services()
    
    try:
        appointment = appointment_service.create_appointment(
            appointment_date=appointment_date,
            appointment_time=appointment_time,
            notes=notes,
            contact_id=contact_id
        )
        
        logger.info(f"Appointment created: {appointment.id}")
        st.success(f"✅ Termin erfolgreich erstellt: {appointment.formatted_datetime}")
        
        # Reload
        st.session_state.appointments_loaded = False
        st.rerun()
        
    except ContactValidationError as e:
        logger.warning(f"Validation error: {e}")
        st.error(f"❌ Validierungsfehler: {e}")
        
    except DatabaseError as e:
        logger.error(f"Database error: {e}", exc_info=True)
        st.error(f"❌ Datenbankfehler: {e}")
        
    except Exception as e:
        logger.error(f"Unexpected error: {e}", exc_info=True)
        st.error(f"❌ Unerwarteter Fehler: {e}")


# ==========================================
# UI RENDERING
# ==========================================

def render_header():
    """Rendert Page Header."""
    st.title("📅 Terminverwaltung")
    st.markdown("---")


def render_appointment_form():
    """Rendert Appointment Form."""
    appointment_service, contact_service = initialize_services()
    
    try:
        # Lade Kontakte für Selection
        with UIComponents.create_loading_spinner("Lade Kontakte..."):
            contacts = contact_service.get_all_contacts()
        
        logger.debug(f"Loaded {len(contacts)} contacts for form")
        
        # Appointment Form
        form = create_appointment_form(
            contacts=contacts,
            on_submit=handle_create_appointment,
            key="main_appointment_form"
        )
        
        form.render()
        
    except Exception as e:
        logger.error(f"Error rendering appointment form: {e}", exc_info=True)
        UIComponents.show_error_message(f"Fehler beim Laden: {e}")


def render_appointments_list():
    """Rendert Appointments Liste."""
    appointment_service, _ = initialize_services()
    
    try:
        # Lade Appointments
        with UIComponents.create_loading_spinner("Lade Termine..."):
            appointments = appointment_service.get_all_appointments()
        
        logger.debug(f"Loaded {len(appointments)} appointments")
        
        st.subheader("📋 Termine")
        
        # Statistiken
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Gesamt Termine", len(appointments))
        
        with col2:
            unassigned = [a for a in appointments if a.contact_id is None]
            st.metric("Nicht zugewiesen", len(unassigned))
        
        with col3:
            assigned = [a for a in appointments if a.contact_id is not None]
            st.metric("Zugewiesen", len(assigned))
        
        st.divider()
        
        if not appointments:
            st.info("ℹ️ Noch keine Termine vorhanden")
            return
        
        # Zeige Appointments in Expandern
        for appointment in appointments:
            # Icon basierend auf Zuweisung
            icon = "✅" if appointment.contact_id else "⏳"
            
            with st.expander(
                f"{icon} {appointment.formatted_datetime} - {appointment.contact_name}"
            ):
                col1, col2 = st.columns(2)
                
                with col1:
                    st.write(f"**📅 Datum:** {appointment.appointment_date.strftime('%d.%m.%Y')}")
                    st.write(f"**🕐 Uhrzeit:** {appointment.appointment_time.strftime('%H:%M')}")
                    st.write(f"**🆔 ID:** {appointment.id}")
                
                with col2:
                    st.write(f"**👤 Kontakt:** {appointment.contact_name}")
                    
                    if appointment.notes:
                        st.write(f"**📝 Notizen:**")
                        st.text_area(
                            "Notizen",
                            value=appointment.notes,
                            disabled=True,
                            key=f"notes_{appointment.id}",
                            label_visibility="collapsed",
                            height=100
                        )
                
                # Actions
                st.divider()
                
                action_col1, action_col2, action_col3 = st.columns(3)
                
                with action_col1:
                    if st.button(
                        "✏️ Bearbeiten",
                        key=f"edit_{appointment.id}",
                        use_container_width=True
                    ):
                        st.info("🚧 Bearbeiten-Funktion kommt bald!")
                
                with action_col2:
                    if appointment.contact_id:
                        if st.button(
                            "🔗 Zuweisung entfernen",
                            key=f"unassign_{appointment.id}",
                            use_container_width=True
                        ):
                            try:
                                appointment_service.unassign_contact(appointment.id)
                                st.success("✅ Zuweisung entfernt!")
                                st.rerun()
                            except Exception as e:
                                st.error(f"❌ Fehler: {e}")
                    else:
                        if st.button(
                            "🔗 Kontakt zuweisen",
                            key=f"assign_{appointment.id}",
                            use_container_width=True
                        ):
                            st.info("🚧 Zuweisung-Funktion kommt bald!")
                
                with action_col3:
                    if st.button(
                        "🗑️ Löschen",
                        key=f"delete_{appointment.id}",
                        type="secondary",
                        use_container_width=True
                    ):
                        try:
                            appointment_service.delete_appointment(appointment.id)
                            st.success("✅ Termin gelöscht!")
                            st.rerun()
                        except Exception as e:
                            st.error(f"❌ Fehler: {e}")
        
    except Exception as e:
        logger.error(f"Error rendering appointments list: {e}", exc_info=True)
        UIComponents.show_error_message(f"Fehler beim Laden: {e}")


# ==========================================
# MAIN APP
# ==========================================

def main():
    """Main Application Entry Point."""
    
    # Initialize
    initialize_session_state()
    
    # Render UI
    render_header()
    
    # Layout: Form + List
    col1, col2 = st.columns([1, 1])
    
    with col1:
        render_appointment_form()
    
    with col2:
        render_appointments_list()


if __name__ == "__main__":
    # Configure Logging
    configure_development_logging()
    
    # Run App
    main()