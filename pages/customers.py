import streamlit as st
import pandas as pd
import logging
import sys
import time
import os

# from repositories.contact_repository import ContactRepository
from database import get_db

from src.services.contact_service import ContactService
from src.database.repository import ContactRepository
from src.database.connection import DatabaseConnection
from src.ui.components import UIComponents
from src.ui.contact_editor import create_contact_editor
from src.ui.styles import AppStyles
from src.utils.exceptions import (
    ContactValidationError,
    DuplicateContactError,
    DatabaseError
)
from src.utils.logger import get_logger, configure_development_logging

st.cache_resource.clear()  # Löscht ALLE Caches



# logging.basicConfig(
#     level=logging.INFO,
#     format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
#     handlers=[
#         logging.StreamHandler(sys.stdout)  # Direkt auf stdout
#     ],
#     force=True  # Überschreibe existierende Konfiguration
# )
logger = logging.getLogger(__name__)
# _logger = logging.getLogger(__name__)

# AppStyles.inject_custom_css()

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

# Environment-basiertes Caching
IS_PRODUCTION = os.getenv('ENVIRONMENT') == 'production'

def initialize_service_impl() -> ContactService:
    """Service Initialisierung (ohne Cache)."""
    try:
        DatabaseConnection.initialize()
        engine = DatabaseConnection.get_engine()
        repository = ContactRepository(engine=engine)
        service = ContactService(repository)
        
        logger.info("ContactService initialized")
        return service
        
    except Exception as e:
        logger.error(f"Failed to initialize service: {e}", exc_info=True)
        st.error(f"❌ Initialisierungsfehler: {e}")
        st.stop()

# Conditional Caching
# if IS_PRODUCTION:
#     initialize_service = st.cache_resource(initialize_service_impl)
# else:
#     initialize_service = initialize_service_impl

# ==========================================
# SESSION STATE MANAGEMENT
# ==========================================

def initialize_session_state():
    """Initialisiert Session State Variablen."""
    
    if 'contacts' not in st.session_state:
        st.session_state.contacts = None

    if 'editor_version' not in st.session_state:
        st.session_state.editor_version = 0

    if 'edited_df' not in st.session_state:
        st.session_state.edited_df = False

    if 'contacts_loaded' not in st.session_state:
        st.session_state.contacts_loaded = False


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
            logger.info('aaaaaaaaaaaaaaaaaaaaaaa')
            contact = service.create_contact(name, phone)
        
        UIComponents.show_success_message(
            f"Kontakt '{contact.name}' erfolgreich erstellt!"
        )
        
        # Refresh Contacts
        st.session_state.contacts = load_contacts().copy()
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

def handle_add_contact(name: str, phone: str):
    """
    Handler für Kontakt-Hinzufügen (aus Table).
    
    Args:
        name: Kontaktname
        phone: Telefonnummer
    """
    service = initialize_service()
    
    try:
        contact = service.create_contact(name, phone)
        logger.info(f"Contact added via table: {contact.name}")
        
    except ContactValidationError as e:
        logger.warning(f"Validation error: {e}")
        raise
        
    except DuplicateContactError as e:
        logger.warning(f"Duplicate contact: {e}")
        raise
        
    except Exception as e:
        logger.error(f"Unexpected error adding contact: {e}", exc_info=True)
        raise

def handle_update_contact(contact_id: int, name: str, phone: str):
    """
    Handler für Kontakt-Update (aus Table).
    
    Args:
        contact_id: Contact ID
        name: Neuer Name
        phone: Neue Telefonnummer
    """
    service = initialize_service()
    
    try:
        contact = service.update_contact(
            contact_id=contact_id,
            name=name,
            phone=phone
        )
        logger.info(f"Contact updated via table: {contact.name}")
        
    except Exception as e:
        logger.error(f"Error updating contact: {e}", exc_info=True)
        raise


def handle_delete_contacts(contact_ids: list):
    """
    Handler für Kontakt-Löschung (aus Table).
    
    Args:
        contact_ids: Liste von Contact IDs
    """
    service = initialize_service()
    
    try:
        deleted_count = service.delete_contacts(contact_ids)
        logger.info(f"Deleted {deleted_count} contacts via table")
        
    except Exception as e:
        logger.error(f"Error deleting contacts: {e}", exc_info=True)
        raise

def handle_delete_contact(contact_id: int):
    """
    Handler für Kontakt-Löschung.
    
    Args:
        contact_id: ID des zu löschenden Kontakts
    """
    # Zeige Confirmation Dialog
    st.session_state.show_delete_confirmation = True
    st.session_state.contact_to_delete = contact_id

# CSS für Button-Alignment
st.markdown("""
    <style>
    /* Spacer für Button-Column */
    .button-spacer {
        height: 1.6rem;  /* Höhe des Labels */
    }
    </style>
""", unsafe_allow_html=True)

def dataframes_equal(df1: pd.DataFrame, df2: pd.DataFrame) -> bool:
    # Beide leer?
    if len(df1) == 0 and len(df2) == 0:
        return True
    
    # Unterschiedliche Länge?
    if len(df1) != len(df2):
        return False
    
    # Gemeinsame Spalten
    common_cols = list(set(df1.columns) & set(df2.columns))
    return df1[common_cols].equals(df2[common_cols])

# Kontakte aus DB laden
@st.cache_data(ttl=0) 
def load_contacts():
    contacts = contact_service.get_all_contacts() #ContactRepository.get_all()
    if contacts:
        df = pd.DataFrame([{
            'Name': str(c.name),
            'WhatsApp Nummer': str(c.phone)
        } for c in contacts])
    else:
        return pd.DataFrame({
            'Name': pd.Series(dtype='str'),
            'WhatsApp Nummer': pd.Series(dtype='str')
        })
    
    return df

# Kontakte in DB speichern
def save_contacts(df):
    # ContactRepository.delete_all()

    df["Name"] = df["Name"].apply(lambda x: str(x[0]) if isinstance(x, list) else x)
    df["WhatsApp Nummer"] = df["WhatsApp Nummer"].apply(lambda x: str(x[0]) if isinstance(x, list) else x)

    for _, row in df.iterrows():
        contact_service.create_contact(
            name=str(row['Name']),
            phone=str(row['WhatsApp Nummer'])
        )
    return True

# def _submit_contact(name,phone):
#     # name = st.session_state.get("input_name", "").strip()
#     # phone = st.session_state.get("input_phone", "").strip()
#     _logger.info("before create phone 123 {} abc".format(phone))
#     ContactRepository.create(
#         name=name,
#         phone=phone
#     )
#     _logger.info("after create")

def reset_editor():
    """Universelle Reset-Funktion"""
    original = load_contacts()
    
    
    _logger.info('contakt name: {}'.format(original['Name']))
    # 1. Setze contacts
    st.session_state.contacts = original.copy()
    
    # 2. Lösche editor komplett
    if 'editor_data' in st.session_state:
        _logger.info('## delete editor data from session')
        del st.session_state.editor_data
        _logger.info("session keys {}".format(st.session_state.keys()))

# def on_contact_change():
#     key=f"editor_data_{st.session_state.editor_version}"
#     edited_rows = st.session_state.get(key).get('edited_rows')
#     st.session_state.data_editor_checkboxes_checked = False
#     for row_num in edited_rows:
#         if 'delete' in edited_rows.get(row_num) and edited_rows.get(row_num)['delete']:
#             st.session_state.data_editor_checkboxes_checked = True
#             break

st.set_page_config(
    page_title="Kontakte verwalten",  # Browser-Tab Titel
    page_icon="📇",
    layout="wide"
)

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

def render_contact_editor():
    """Rendert Contact Table Editor."""
    service = initialize_service()
    
    try:
        # Lade Kontakte
        with UIComponents.create_loading_spinner("Lade Kontakte..."):
            contacts = service.get_all_contacts()
        
        logger.debug(f"Loaded {len(contacts)} contacts for table")
        
        # Statistiken
        # UIComponents.create_stats_cards({
        #     "Gesamt Kontakte": len(contacts),
        #     "Heute hinzugefügt": 0,  # TODO: Implementieren
        #     "Diese Woche": 0  # TODO: Implementieren
        # })

        # ✅ Sortier-Optionen
        # col1, col2 = st.columns([3, 1])
        
        # with col1:
        #     st.markdown("### 📊 Sortierung")
        
        # with col2:
        # sort_options = {
        #     "ID (aufsteigend)": ("id", True),
        #     "ID (absteigend)": ("id", False),
        #     "Name (A-Z)": ("name", True),
        #     "Name (Z-A)": ("name", False),
        #     # "Neueste zuerst": ("created_at", False),
        #     # "Älteste zuerst": ("created_at", True)
        # }
        
        # selected_sort = st.selectbox(
        #     "Sortieren nach",
        #     options=list(sort_options.keys()),
        #     index=0,  # Default: ID aufsteigend
        #     key="sort_selector"
        # )
        
        # sort_by, sort_ascending = sort_options[selected_sort]

        st.divider()
        
        # Contact Table Editor
        editor = create_contact_editor(
            contacts=contacts,
            on_add=handle_add_contact,
            on_update=handle_update_contact,
            on_delete=handle_delete_contacts,
            height=500,
            sort_by="id",  # ✅ Nach ID sortieren
            sort_ascending=False,  # ✅ Aufsteigend (1, 2, 3, ...)
            enable_search=True,  # ✅ Search aktiviert
            search_placeholder="🔍 Name, Telefonnummer oder ID suchen...",  # ✅
            search_columns=['id', 'name', 'phone'],  # ✅ ID ist dabei!
            key="main_contact_editor",
            placeholder_style="example"  # ✅ "z.B. Max Mustermann"
        )
        
        editor.render()
        
    except Exception as e:
        logger.error(f"Error rendering contact table: {e}", exc_info=True)
        UIComponents.show_error_message(f"Fehler beim Laden: {e}")

def render_contact_table():

    # Session State initialisieren
    if 'contacts' not in st.session_state:
        st.session_state.contacts = load_contacts()

    if 'editor_version' not in st.session_state:
        st.session_state.editor_version = 0

    st.header('Kontaktübersicht')

    with(st.container(border=True)):
        st.info("💡 Tipp: Kontakte können über Tabelle hinzugefügt, gelöscht oder auch bearbeitet werden!")
        # Data Editor
        display_df = (
            st.session_state.contacts.copy()# [['Name', 'WhatsApp Nummer']].copy()
            if not st.session_state.contacts.empty
            else pd.DataFrame(columns=['Name', 'WhatsApp Nummer']) #, 'delete'
        )
        # display_df['delete'] = False  # Alle Zeilen standardmäßig False
        # _logger.info('display df {}'.format(display_df['Name']))
        

        edited_df = st.data_editor(
            display_df,
            num_rows="dynamic",  # Ermöglicht Hinzufügen und Löschen von Zeilen
            width="stretch",
            # height=900,
            column_config={
                "Name": st.column_config.TextColumn(
                    "Kontakt Name",
                    help="Vor- und Nachname",
                    required=True,
                    max_chars=200,
                    width="large"
                ),
                "WhatsApp Nummer": st.column_config.TextColumn(
                    "WhatsApp Nummer",
                    help="Format: +43 XXX XXXXXXX",
                    required=True,
                    max_chars=50,
                    width="large"
                ),
                # "delete": st.column_config.CheckboxColumn(
                #     "🗑️", 
                #     default=False,
                #     help="Zum Löschen markieren",
                # ),
            },
            column_order=["Name", "WhatsApp Nummer"], # ,"delete"
            hide_index=True,
            # key="editor_data",
            key=f"editor_data_{st.session_state.editor_version}",
            # on_change=on_contact_change
        )
        # _logger.info('display df session state {}'.format(st.session_state.editor_data))
        if 'edited_df' not in st.session_state:
            st.session_state.edited_df = edited_df

        # has_changes = not edited_df.equals(st.session_state.contacts)
        if not dataframes_equal(st.session_state.contacts, edited_df): #or st.session_state.data_editor_checkboxes_checked:
            # if not dataframes_equal(st.session_state.contacts, edited_df): #not st.session_state.contacts.equals(st.session_state.editor_data): 
            st.warning("⚠️ Ungespeicherte Änderungen!")

                # st.info("💡 Tipp: Klicke außerhalb des Editors bevor du speicherst, oder drücke Enter nach Eingaben.")

            col1, col2 = st.columns([1, 9])
            with col1:
                if st.button("💾 Speichern", type="primary"):
                    # Filtere Zeilen die zum Löschen markiert sind
                    
                    df_to_save = edited_df.copy()
                    # df_to_save = edited_df[edited_df['delete'] == False].copy()
                    # df_to_save = df_to_save[['Name', 'WhatsApp Nummer']]  # Entferne Löschen-Spalte

                    if save_contacts(df_to_save):
                        st.session_state.contacts = load_contacts().copy() #load_contacts().copy()

                        # deleted_count = len(edited_df[edited_df['delete'] == True])
                        # saved_count = len(df_to_save[
                        #     (df_to_save['Name'].notna()) & (df_to_save['Name'].str.strip() != '')
                        # ])
                        # if deleted_count > 0:
                        #     st.success(f"✅ {saved_count} Kontakte gespeichert, {deleted_count} gelöscht!")
                        # else:
                        #     st.success(f"✅ {saved_count} Kontakte gespeichert!")
                        # st.success(f"✅ Kontakte gespeichert!")

                        # st.session_state.data_editor_checkboxes_checked = False
                        st.rerun()
            with col2:
                if st.button("↩️ Verwerfen"):
                    # if 'editor_data' in st.session_state:
                    #     del st.session_state.editor_data
                    reset_editor()
                    st.session_state.editor_version += 1

                    st.rerun()

            # st.success("✅ Alle Änderungen gespeichert")
        # with col2:
        #     with st.popover("🗑️ Alle löschen"):
        #         st.warning("⚠️ Wirklich alle Kontakte löschen?")
        #         st.caption("Diese Aktion kann nicht rückgängig gemacht werden.")
        #         if st.button("🗑️ Alle löschen"):
        #             try:
        #                 count = ContactRepository.delete_all()
        #                 st.session_state.contacts = load_contacts()
        #                 st.success(f"{count} Kontakte gelöscht!")
        #                 st.rerun()
        #             except Exception as e:
        #                 st.error(f"Fehler: {e}")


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

contact_service = initialize_service()

# Render UI
render_header()
render_contact_form()
# render_contact_list()
# render_contact_table()
render_contact_editor()




































# if 'data_editor_checkboxes_checked' not in st.session_state:
#     st.session_state.data_editor_checkboxes_checked = False








# st.header("Kontaktformular")
# # st.write("Hier können Sie Kontakte verwalten")

# with(st.form('contact_form', clear_on_submit=True)):
#     name_col, phone_col, button_col = st.columns([1,1,0.1])
#     with(name_col):
#         name = st.text_input('Name', key='input_name', placeholder="Name", label_visibility="collapsed")
#     with(phone_col):
#         phone = st.text_input('Mobile', key='input_mobile', placeholder="Telefonnummer", label_visibility="collapsed")
#     with(button_col):
#         # st.markdown('<div class="button-spacer"></div>', unsafe_allow_html=True)
#         submitted = st.form_submit_button("➕", type="primary", use_container_width=False) # on_click=_onclick_contact_form

# if submitted:
#     _submit_contact(name,phone)
#     st.session_state.contacts = load_contacts().copy()#load_contacts().copy()
#     st.success(f"Kontakt hinzugefügt!", icon="✅")
#     st.rerun()

# # Statistik
# st.divider()
# st.metric("Anzahl Kontakte", len(st.session_state.contacts))
# st.divider()


# def add_appointment_form():
#     """Termin-Formular"""
    
#     st.subheader("📅 Neuer Termin")
    
#     with st.form("add_appointment", clear_on_submit=True):
#         col1, col2 = st.columns(2)
        
#         with col1:
#             # Kontakt auswählen
#             # with get_db() as db:
#             #     contacts = db.query(Contact).all()
#             contact_names = [c.name for c in st.session_state.contacts]
            
#             selected_contact = st.selectbox(
#                 "Kontakt",
#                 contact_names if contact_names else ["Keine Kontakte"],
#                 disabled=not contact_names
#             )
        
#         with col2:
#             appointment_date = st.date_input(
#                 "Datum",
#                 value=date.today(),
#                 min_value=date.today()
#             )
        
#         col3, col4 = st.columns(2)
        
#         with col3:
#             appointment_time = st.time_input(
#                 "Uhrzeit",
#                 value=time(9, 0)
#             )
        
#         with col4:
#             duration = st.selectbox(
#                 "Dauer",
#                 ["15 min", "30 min", "45 min", "1 Std", "2 Std"],
#                 index=1
#             )
        
#         notes = st.text_area("Notizen", placeholder="Optional...")
        
#         submitted = st.form_submit_button("📅 Termin erstellen", type="primary")
    
#     if submitted and contact_names:
#         appointment_datetime = datetime.combine(appointment_date, appointment_time)
        
#         st.success(f"✅ Termin erstellt: {selected_contact}")
#         st.info(f"📅 {appointment_datetime.strftime('%d.%m.%Y um %H:%M Uhr')} ({duration})")
        
#         if notes:
#             st.write(f"📝 {notes}")

# # App
# st.title("📇 Kontakte & Termine")

# # Termin hinzufügen
# add_appointment_form()

