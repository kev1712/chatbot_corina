"""
Appointment Form Component
===========================
Professional form component for creating/editing appointments.

Features:
- Date picker for appointment date
- Time input for appointment time
- Contact selection (optional)
- Notes textarea
- Validation feedback
- Success/Error messages
"""

import streamlit as st
from datetime import date, time, datetime
from typing import List, Optional, Callable

# from ..models.contact import Contact
from models import Customer as Contact 
# from ..models.appointment import Appointment
from models import Appointment 
from ..utils.logger import get_logger

logger = get_logger(__name__)


class AppointmentForm:
    """
    Professional Appointment Form Component.
    
    Handles appointment creation/editing with validation.
    """
    
    def __init__(
        self,
        contacts: List[Contact],
        on_submit: Callable,
        appointment: Optional[Appointment] = None,
        key: str = "appointment_form"
    ):
        """
        Initialisiert Appointment Form.
        
        Args:
            contacts: Liste aller Kontakte für Selection
            on_submit: Callback bei Submit (appointment_date, appointment_time, notes, contact_id)
            appointment: Bestehender Appointment für Edit-Modus (optional)
            key: Unique Streamlit Key
        """
        self.contacts = contacts
        self.on_submit = on_submit
        self.appointment = appointment
        self.key = key
        self.is_edit_mode = appointment is not None
        
        logger.debug(
            f"AppointmentForm initialized: "
            f"edit_mode={self.is_edit_mode}, key={self.key}"
        )
    
    def render(self) -> None:
        """Rendert Appointment Form."""
        logger.debug(f"Rendering AppointmentForm (key={self.key})")
        
        # Form Header
        if self.is_edit_mode:
            st.subheader("✏️ Termin bearbeiten")
        else:
            st.subheader("➕ Neuer Termin")
        
        # Form
        with st.form(key=f"{self.key}_form", clear_on_submit=not self.is_edit_mode):
            # Datum und Uhrzeit
            col1, col2 = st.columns(2)
            
            with col1:
                appointment_date = st.date_input(
                    "Termin-Datum *",
                    value=self.appointment.appointment_date if self.is_edit_mode else date.today(),
                    min_value=date.today(),
                    help="Wähle das Datum für den Termin",
                    key=f"{self.key}_date"
                )
            
            with col2:
                # Default time
                default_time = (
                    self.appointment.appointment_time if self.is_edit_mode
                    else time(9, 0)  # 09:00 default
                )
                
                appointment_time = st.time_input(
                    "Termin-Uhrzeit *",
                    value=default_time,
                    help="Wähle die Uhrzeit für den Termin",
                    key=f"{self.key}_time"
                )
            
            st.divider()
            
            # Kontakt-Auswahl (Optional)
            contact_options = ["Nicht zugewiesen"] + [
                f"{contact.name} ({contact.phone})"
                for contact in self.contacts
            ]
            
            # Default Index
            default_contact_index = 0
            if self.is_edit_mode and self.appointment.contact_id:
                # Finde Index des aktuellen Kontakts
                for idx, contact in enumerate(self.contacts):
                    if contact.id == self.appointment.contact_id:
                        default_contact_index = idx + 1  # +1 wegen "Nicht zugewiesen"
                        break
            
            selected_contact_option = st.selectbox(
                "Kontakt zuweisen (optional)",
                options=contact_options,
                index=default_contact_index,
                help="Weise den Termin einem Kontakt zu (kann auch später erfolgen)",
                key=f"{self.key}_contact"
            )
            
            # Map Selection zu Contact ID
            contact_id = None
            if selected_contact_option != "Nicht zugewiesen":
                # Finde Contact ID
                for contact in self.contacts:
                    if f"{contact.name} ({contact.phone})" == selected_contact_option:
                        contact_id = contact.id
                        break
            
            st.divider()
            
            # Notizen
            default_notes = self.appointment.notes if self.is_edit_mode else ""
            
            notes = st.text_area(
                "Notizen (optional)",
                value=default_notes or "",
                max_chars=1000,
                height=150,
                placeholder="Zusätzliche Informationen zum Termin...",
                help="Notizen zum Termin (max. 1000 Zeichen)",
                key=f"{self.key}_notes"
            )
            
            # Info Box
            st.info("""
            **ℹ️ Hinweise:**
            - Felder mit * sind Pflichtfelder
            - Kontakt kann auch später zugewiesen werden
            - Notizen sind optional
            """)
            
            # Submit Buttons
            col1, col2, col3 = st.columns([2, 1, 1])
            
            with col2:
                cancel_btn = st.form_submit_button(
                    "❌ Abbrechen",
                    use_container_width=True
                )
            
            with col3:
                submit_btn = st.form_submit_button(
                    "💾 Speichern" if self.is_edit_mode else "➕ Erstellen",
                    type="primary",
                    use_container_width=True
                )
        
        # Handle Submit
        if submit_btn:
            self._handle_submit(
                appointment_date,
                appointment_time,
                notes if notes.strip() else None,
                contact_id
            )
        
        # Handle Cancel
        if cancel_btn:
            self._handle_cancel()
    
    def _handle_submit(
        self,
        appointment_date: date,
        appointment_time: time,
        notes: Optional[str],
        contact_id: Optional[int]
    ) -> None:
        """Handled Form Submit."""
        logger.info(
            f"Form submitted: date={appointment_date}, "
            f"time={appointment_time}, contact_id={contact_id}"
        )
        
        try:
            # Call Callback
            self.on_submit(
                appointment_date,
                appointment_time,
                notes,
                contact_id
            )
            
        except Exception as e:
            logger.error(f"Error in submit callback: {e}", exc_info=True)
            st.error(f"❌ Fehler: {e}")
    
    def _handle_cancel(self) -> None:
        """Handled Cancel Button."""
        logger.info("Form cancelled")
        st.info("ℹ️ Vorgang abgebrochen")


def create_appointment_form(
    contacts: List[Contact],
    on_submit: Callable,
    appointment: Optional[Appointment] = None,
    key: str = "appointment_form"
) -> AppointmentForm:
    """
    Factory Function: Erstellt AppointmentForm.
    
    Args:
        contacts: Liste aller Kontakte
        on_submit: Submit Callback
        appointment: Appointment für Edit-Modus (optional)
        key: Unique Key
        
    Returns:
        AppointmentForm Instanz
    """
    return AppointmentForm(
        contacts=contacts,
        on_submit=on_submit,
        appointment=appointment,
        key=key
    )