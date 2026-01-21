"""
UI Components Module
====================
Wiederverwendbare Streamlit UI-Komponenten.

Design Patterns:
- Component Pattern: Kleine, wiederverwendbare UI-Teile
- Separation of Concerns: UI-Logik getrennt von Business Logic
- DRY Principle: Don't Repeat Yourself

Best Practices:
- Konsistentes Look & Feel
- Wiederverwendbarkeit
- Einfache API
- Type Hints für bessere IDE-Unterstützung
"""

import streamlit as st
import pandas as pd
from typing import Optional, Callable, Any, Dict, List
from datetime import datetime

from ..utils.logger import get_logger

logger = get_logger(__name__)

# CSS für perfektes Alignment
# st.markdown("""
#     <style>
#     /* Button-Alignment in Forms */
#     div[data-testid="stForm"] div[data-testid="stColumn"]:last-child button {
#         margin-top: 1.85rem;  /* Ausgleich für Label */
#         height: 2.5rem;       /* Gleiche Höhe wie Input */
#     }

#     /* Button volle Breite in Spalte */
#     div[data-testid="stForm"] div[data-testid="stColumn"]:last-child button {
#         width: 100%;
#     }
#     </style>
# """, unsafe_allow_html=True)


class UIComponents:
    """
    Sammlung wiederverwendbarer UI-Komponenten.
    
    Static Methods für einfache Verwendung ohne Instanziierung.
    Alle Methoden sind stateless (Functional Programming Style).
    """
    
    @staticmethod
    def show_success_message(message: str, icon: str = "✅") -> None:
        """
        Zeigt Erfolgs-Nachricht.
        
        Args:
            message: Nachricht
            icon: Icon (Default: ✅)
        """
        st.success(f"{icon} {message}")
    
    @staticmethod
    def show_error_message(message: str, icon: str = "❌") -> None:
        """
        Zeigt Fehler-Nachricht.
        
        Args:
            message: Fehlermeldung
            icon: Icon (Default: ❌)
        """
        st.error(f"{icon} {message}")
    
    @staticmethod
    def show_warning_message(message: str, icon: str = "⚠️") -> None:
        """
        Zeigt Warnung.
        
        Args:
            message: Warnung
            icon: Icon (Default: ⚠️)
        """
        st.warning(f"{icon} {message}")
    
    @staticmethod
    def show_info_message(message: str, icon: str = "ℹ️") -> None:
        """
        Zeigt Info-Nachricht.
        
        Args:
            message: Info
            icon: Icon (Default: ℹ️)
        """
        st.info(f"{icon} {message}")
    
    @staticmethod
    def show_validation_errors(errors: Dict[str, str]) -> None:
        """
        Zeigt Validierungsfehler in strukturierter Form.
        
        Args:
            errors: Dict mit Feldname -> Fehlermeldung
            
        Example:
            >>> errors = {'name': 'Zu kurz', 'phone': 'Ungültig'}
            >>> UIComponents.show_validation_errors(errors)
        """
        if not errors:
            return
        
        st.error("❌ **Validierungsfehler:**")
        
        for field, error in errors.items():
            st.markdown(f"- **{field.capitalize()}**: {error}")
    
    @staticmethod
    def create_action_buttons(
        primary_label: str,
        secondary_label: Optional[str] = None,
        primary_callback: Optional[Callable] = None,
        secondary_callback: Optional[Callable] = None,
        primary_key: str = "primary_btn",
        secondary_key: str = "secondary_btn"
    ) -> tuple:
        """
        Erstellt Action-Button-Gruppe.
        
        Args:
            primary_label: Label für Primary Button
            secondary_label: Label für Secondary Button (optional)
            primary_callback: Callback für Primary (optional)
            secondary_callback: Callback für Secondary (optional)
            primary_key: Unique Key für Primary Button
            secondary_key: Unique Key für Secondary Button
            
        Returns:
            Tuple (primary_clicked, secondary_clicked)
            
        Example:
            >>> primary, secondary = UIComponents.create_action_buttons(
            ...     "Speichern", "Abbrechen"
            ... )
            >>> if primary:
            ...     save_data()
        """
        col1, col2 = st.columns(2)
        
        with col1:
            primary_clicked = st.button(
                primary_label,
                type="primary",
                use_container_width=True,
                key=primary_key
            )
            if primary_clicked and primary_callback:
                primary_callback()
        
        secondary_clicked = False
        if secondary_label:
            with col2:
                secondary_clicked = st.button(
                    secondary_label,
                    use_container_width=True,
                    key=secondary_key
                )
                if secondary_clicked and secondary_callback:
                    secondary_callback()
        
        return primary_clicked, secondary_clicked
    
    @staticmethod
    def create_contact_form(
        on_submit: Callable[[str, str], None],
        form_key: str = "contact_form",
        clear_on_submit: bool = True
    ) -> None:
        """
        Erstellt Kontakt-Eingabeformular.
        
        Wiederverwendbares Form-Component mit Validierung.
        
        Args:
            on_submit: Callback-Funktion (name, phone) -> None
            form_key: Unique Form Key
            clear_on_submit: Form nach Submit leeren
            
        Example:
            >>> def handle_submit(name, phone):
            ...     save_contact(name, phone)
            ...
            >>> UIComponents.create_contact_form(handle_submit)
        """
        with st.form(form_key, clear_on_submit=clear_on_submit):
            col1, col2, col3 = st.columns([2, 2, 1])

            # col1.write("**Name**")
            # col2.write("**Email**")
            # col3.write("")  # Leere Spalte
            
            with col1:
                name = st.text_input(
                    "Name",
                    placeholder="Max Mustermann",
                    max_chars=100,
                    # label_visibility="collapsed"
                )
            
            with col2:
                phone = st.text_input(
                    "Telefonnummer",
                    placeholder="+43 XXX XXXXXXX",
                    max_chars=20,
                    # label_visibility="collapsed"
                )
            
            with col3:
                st.write("")
                st.text("")
                submitted = st.form_submit_button(
                    "➕ Hinzufügen",
                    type="primary",
                    use_container_width=True
                )
            
            if submitted:
                # Trim Whitespace
                name = name.strip()
                phone = phone.strip()
                
                # Client-Side Validierung
                if not name:
                    st.error("❌ Name ist erforderlich")
                    return
                
                if not phone:
                    st.error("❌ Telefonnummer ist erforderlich")
                    return
                
                # Callback aufrufen
                try:
                    on_submit(name, phone)
                except Exception as e:
                    logger.error(f"Form submit error: {e}", exc_info=True)
                    st.error(f"❌ Fehler: {str(e)}")
    
    @staticmethod
    def create_contact_table(
        contacts: List[Any],
        on_delete: Optional[Callable[[int], None]] = None,
        on_edit: Optional[Callable[[int], None]] = None,
        show_actions: bool = True
    ) -> None:
        """
        Erstellt Kontakt-Tabelle mit Actions.
        
        Args:
            contacts: Liste von Contact-Objekten
            on_delete: Delete Callback (contact_id) -> None
            on_edit: Edit Callback (contact_id) -> None
            show_actions: Zeige Action-Buttons
            
        Example:
            >>> def delete(contact_id):
            ...     service.delete_contact(contact_id)
            ...
            >>> UIComponents.create_contact_table(
            ...     contacts,
            ...     on_delete=delete
            ... )
        """
        if not contacts:
            st.info("ℹ️ Noch keine Kontakte vorhanden")
            return
        
        # Header
        if show_actions:
            header_cols = st.columns([3, 3, 2])
        else:
            header_cols = st.columns([1, 1])
        
        with header_cols[0]:
            st.markdown("**Name**")
        with header_cols[1]:
            st.markdown("**Telefonnummer**")
        if show_actions and len(header_cols) > 2:
            with header_cols[2]:
                st.markdown("**Aktionen**")
        
        st.divider()
        
        # Rows
        for contact in contacts:
            if show_actions:
                cols = st.columns([3, 3, 2])
            else:
                cols = st.columns([1, 1])
            
            with cols[0]:
                st.write(contact.name)
            
            with cols[1]:
                st.write(contact.phone)
            
            if show_actions and len(cols) > 2:
                with cols[2]:
                    action_cols = st.columns([1,4])
                    
                    # Edit Button
                    # if on_edit:
                    with action_cols[0]:
                        if st.button(
                            "✏️",
                            key=f"edit_{contact.id}",
                            help="Bearbeiten"
                        ):
                            on_edit(contact.id)
                    
                        # Delete Button
                    if on_delete:
                        with action_cols[1]:
                            if st.button(
                                "🗑️",
                                key=f"delete_{contact.id}",
                                help="Löschen"
                            ):
                                on_delete(contact.id)
    
    @staticmethod
    def create_stats_cards(stats: Dict[str, Any]) -> None:
        """
        Erstellt Statistik-Karten.
        
        Args:
            stats: Dict mit Statistiken
            
        Example:
            >>> stats = {
            ...     'Gesamt': 42,
            ...     'Heute': 5,
            ...     'Diese Woche': 12
            ... }
            >>> UIComponents.create_stats_cards(stats)
        """
        cols = st.columns(len(stats))
        
        for col, (label, value) in zip(cols, stats.items()):
            with col:
                st.metric(label=label, value=value)
    
    @staticmethod
    def create_confirmation_dialog(
        title: str,
        message: str,
        on_confirm: Callable,
        on_cancel: Optional[Callable] = None,
        confirm_label: str = "Ja, fortfahren",
        cancel_label: str = "Abbrechen"
    ) -> None:
        """
        Erstellt Bestätigungs-Dialog.
        
        Args:
            title: Dialog-Titel
            message: Nachricht
            on_confirm: Confirm Callback
            on_cancel: Cancel Callback (optional)
            confirm_label: Label für Confirm Button
            cancel_label: Label für Cancel Button
            
        Example:
            >>> def delete_all():
            ...     service.delete_all_contacts()
            ...
            >>> UIComponents.create_confirmation_dialog(
            ...     "Alle Kontakte löschen?",
            ...     "Diese Aktion kann nicht rückgängig gemacht werden.",
            ...     on_confirm=delete_all
            ... )
        """
        with st.container(border=True):
            st.warning(f"**{title}**")
            st.write(message)
            
            col1, col2, col3 = st.columns([1, 1, 2])
            
            with col1:
                if st.button(
                    confirm_label,
                    type="primary",
                    key="confirm_dialog"
                ):
                    on_confirm()
            
            with col2:
                if st.button(cancel_label, key="cancel_dialog"):
                    if on_cancel:
                        on_cancel()
                    else:
                        st.rerun()
    
    @staticmethod
    def create_search_box(
        placeholder: str = "Suchen...",
        on_search: Optional[Callable[[str], None]] = None,
        key: str = "search_box"
    ) -> str:
        """
        Erstellt Such-Box.
        
        Args:
            placeholder: Placeholder Text
            on_search: Search Callback (query) -> None
            key: Unique Key
            
        Returns:
            Such-Query als String
            
        Example:
            >>> query = UIComponents.create_search_box()
            >>> if query:
            ...     results = service.search_contacts(query)
        """
        query = st.text_input(
            "🔍 Suche",
            placeholder=placeholder,
            key=key,
            label_visibility="collapsed"
        )
        
        if query and on_search:
            on_search(query)
        
        return query
    
    @staticmethod
    def create_loading_spinner(message: str = "Lädt..."):
        """
        Erstellt Loading Spinner Context Manager.
        
        Args:
            message: Loading-Nachricht
            
        Returns:
            Context Manager
            
        Example:
            >>> with UIComponents.create_loading_spinner("Speichere..."):
            ...     time.sleep(2)
            ...     save_data()
        """
        return st.spinner(message)


class FormValidationHelper:
    """
    Helper für Client-Side Form-Validierung in Streamlit.
    
    Zeigt Echtzeit-Feedback während der Eingabe.
    """
    
    @staticmethod
    def validate_name_input(
        name: str,
        min_length: int = 2,
        max_length: int = 100
    ) -> Optional[str]:
        """
        Validiert Namen-Eingabe.
        
        Args:
            name: Eingegebener Name
            min_length: Minimum Länge
            max_length: Maximum Länge
            
        Returns:
            Fehlermeldung oder None
        """
        if not name:
            return None  # Noch keine Eingabe
        
        name = name.strip()
        
        if len(name) < min_length:
            return f"Name muss mindestens {min_length} Zeichen lang sein"
        
        if len(name) > max_length:
            return f"Name darf maximal {max_length} Zeichen lang sein"
        
        return None
    
    @staticmethod
    def validate_phone_input(
        phone: str,
        min_length: int = 7,
        max_length: int = 20
    ) -> Optional[str]:
        """
        Validiert Telefonnummer-Eingabe.
        
        Args:
            phone: Eingegebene Nummer
            min_length: Minimum Länge
            max_length: Maximum Länge
            
        Returns:
            Fehlermeldung oder None
        """
        if not phone:
            return None
        
        phone = phone.strip()
        
        # Entferne Leerzeichen/Sonderzeichen für Längen-Check
        import re
        digits_only = re.sub(r'[\s\-\./\(\)]', '', phone)
        
        if len(digits_only) < min_length:
            return f"Telefonnummer zu kurz (min. {min_length} Ziffern)"
        
        if len(digits_only) > max_length:
            return f"Telefonnummer zu lang (max. {max_length} Ziffern)"
        
        return None