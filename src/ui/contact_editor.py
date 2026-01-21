"""
Contact Table Editor Component
================================
Professional data_editor component for Contact CRUD operations.

Features:
- Display contacts in editable table
- Add new contacts via last row
- Edit existing contacts inline
- Delete contacts via checkbox
- Real-time validation
- Auto-save changes

Design Patterns:
- Component Pattern: Encapsulated table logic
- Observer Pattern: Detects changes and triggers callbacks
- State Management: Tracks editor state
"""

import streamlit as st
import pandas as pd
from typing import List, Optional, Callable, Dict, Any
from dataclasses import dataclass

# from ..models.contact import Contact
from models import Customer as Contact
from ..utils.logger import get_logger
from datetime import datetime


logger = get_logger(__name__)

class DateTimeFormatter:
    """Utility-Klasse für DateTime-Formatierung."""
    
    DATETIME_FORMAT = '%d.%m.%Y %H:%M'
    DATE_FORMAT = '%d.%m.%Y'
    EMPTY = ''
    
    @classmethod
    def parse_datetime_to_string(
        cls, 
        value: Any, 
        include_time: bool = True
    ) -> str:
        """
        Formatiert einen einzelnen DateTime-Wert zu String.
        
        Args:
            value: DateTime, None oder NaT
            include_time: Ob Zeit angezeigt werden soll
        
        Returns:
            Formatierter String oder leer
        """
        # Prüfe auf "leere" Werte
        if value is None:
            return cls.EMPTY
        
        if pd.isna(value):
            return cls.EMPTY
        
        # Prüfe auf string 'None' oder 'NaT'
        if isinstance(value, str) and value in ['None', 'NaT', 'nan']:
            return cls.EMPTY
        
        # Formatiere DateTime
        if isinstance(value, (datetime, pd.Timestamp)):
            fmt = cls.DATETIME_FORMAT if include_time else cls.DATE_FORMAT
            return value.strftime(fmt)
        
        # Fallback
        return str(value)
    
    @classmethod
    def format_series(
        cls, 
        series: pd.Series, 
        include_time: bool = True
    ) -> pd.Series:
        """
        Formatiert eine DateTime-Series zu String-Series.
        
        Args:
            series: Pandas Series
            include_time: Ob Zeit angezeigt werden soll
        
        Returns:
            String-Series
        """
        return series.apply(lambda x: cls.parse_datetime_to_string(x, include_time))
    
    @classmethod
    def parse_string_to_datetime(
        cls, 
        value: str, 
        include_time: bool = True
    ) -> Optional[datetime]:
        """
        Parst String zurück zu DateTime.
        
        Args:
            value: String-Wert
            include_time: Ob Zeit erwartet wird
        
        Returns:
            DateTime oder None
        """
        if not value or value == cls.EMPTY:
            return None
        
        if isinstance(value, (datetime, pd.Timestamp)):
            return value
        
        fmt = cls.DATETIME_FORMAT if include_time else cls.DATE_FORMAT
        
        try:
            return datetime.strptime(value, fmt)
        except ValueError:
            try:
                return pd.to_datetime(value)
            except:
                return None


@dataclass
class EditorConfig:
    """Configuration for Contact Editor."""

    # Display Settings - Height
    height: Optional[int] = None  # None = auto-calculate
    min_height: int = 200         # Minimum height (pixels)
    max_height: int = 99999         # Maximum height (pixels) ← Praktisch unlimitiert
    row_height: int = 35          # Height per row (pixels)
    header_height: int = 38       # Header height
    footer_height: int = 38       # Footer/Scrollbar height
    
    # Display Settings
    height: int = 400
    use_container_width: bool = True
    hide_index: bool = True

    # ✅ Sortierung
    sort_by: str = "id"  # Spalte zum Sortieren
    sort_ascending: bool = False  # Aufsteigend oder absteigend

    # ✅ Search/Filter
    enable_search: bool = True
    search_placeholder: str = "🔍 Name oder Telefonnummer..."
    search_columns: List[str] = None  # None = alle Spalten
    
    # Column Configuration
    column_config: Dict = None
    
    # Feature Flags
    enable_add_row: bool = True
    enable_delete: bool = True
    enable_edit: bool = True
    
    # Validation
    validate_on_change: bool = True
    
    def __post_init__(self):
        """Set default column config and search columns if not provided."""
        # Default search columns
        if self.search_columns is None:
            self.search_columns = ['name', 'phone', 'id']

        # 1. CSS Override (funktioniert immer!)
        st.markdown("""
            <style>
            div[data-testid="stDataFrame"] div[data-testid="column"]:nth-child(1) {
                min-width: 30px !important;
                max-width: 30px !important;
                width: 30px !important;
            }
            </style>
        """, unsafe_allow_html=True)

        """Set default column config if not provided."""
        if self.column_config is None:
            self.column_config = {
                "id": st.column_config.NumberColumn(
                    "ID",
                    disabled=True,
                    width=1
                ),
                "name": st.column_config.TextColumn(
                    "Name",
                    required=True,
                    max_chars=100,
                    width="medium",
                    # placeholder="z.B. Max Mustermann",
                    help="Vor- und Nachname des Kontakts",
                    # default=""
                ),
                "phone": st.column_config.TextColumn(
                    "Telefonnummer",
                    required=True,
                    max_chars=20,
                    width="medium",
                    # placeholder="+43 664 123 4567",
                    help="Telefonnummer mit Ländercode (+43 für Österreich)",
                    # default=""
                ),
                "created_at": st.column_config.DatetimeColumn(
                    "Erstellt am",
                    disabled=True,
                    # format="DD.MM.YYYY HH:mm",
                    width="medium",
                    help="Zeitpunkt der Erstellung",
                    # default=""
                ),
                "updated_at": st.column_config.DatetimeColumn(
                    "Aktualisiert am",
                    disabled=True,
                    format="DD.MM.YYYY HH:mm",
                    width="medium",
                    help="Zeitpunkt der letzten Änderung",
                    # default=datetime.now()
                ),
                "_delete": st.column_config.CheckboxColumn(
                    "🗑️ Löschen",
                    help="Zum Löschen markieren",
                    width="small",
                    default=False
                )
            }


class ContactTableEditor:
    """
    Professional Contact Table Editor Component.
    
    Manages contact CRUD operations via st.data_editor.
    
    Example:
        >>> editor = ContactTableEditor(
        ...     contacts=contacts,
        ...     on_add=handle_add,
        ...     on_update=handle_update,
        ...     on_delete=handle_delete
        ... )
        >>> editor.render()
    """
    
    def __init__(
        self,
        contacts: List[Contact],
        on_add: Optional[Callable[[str, str], None]] = None,
        on_update: Optional[Callable[[int, str, str], None]] = None,
        on_delete: Optional[Callable[[List[int]], None]] = None,
        config: Optional[EditorConfig] = None,
        key: str = "contact_editor"
    ):
        """
        Initialisiert Contact Table Editor.
        
        Args:
            contacts: Liste von Contact-Objekten
            on_add: Callback für neue Kontakte (name, phone) -> None
            on_update: Callback für Updates (id, name, phone) -> None
            on_delete: Callback für Löschungen (List[id]) -> None
            config: Editor Konfiguration
            key: Unique Streamlit Key
        """
        self.contacts = contacts
        self.on_add = on_add
        self.on_update = on_update
        self.on_delete = on_delete
        self.config = config or EditorConfig()
        self.key = key
        self.formatter = DateTimeFormatter()
        
        logger.debug(f"ContactTableEditor initialized with {len(contacts)} contacts")

    def _calculate_height(self, num_rows: int) -> int:
        """
        Berechnet optimale Tabellen-Höhe basierend auf Anzahl Zeilen.
        
        Formel:
        height = header + (rows * row_height) + footer
        
        Begrenzt durch min_height und max_height.
        
        Args:
            num_rows: Anzahl Zeilen in Tabelle
            
        Returns:
            Berechnete Höhe in Pixels
        """
        # Wenn explizite Höhe gesetzt, verwende diese
        if self.config.height is not None:
            return self.config.height
        
        # Berechne Höhe basierend auf Zeilen
        calculated_height = (
            self.config.header_height +
            (num_rows * self.config.row_height) +
            self.config.footer_height
        )
        
        # Begrenze auf min/max
        final_height = max(
            self.config.min_height,
            min(calculated_height, self.config.max_height)
        )
        
        logger.debug(
            f"Height calculation: rows={num_rows}, "
            f"calculated={calculated_height}px, final={final_height}px"
        )
        
        return final_height

    def convert_datetime_to_empty_string(self, value:Any) -> str:
        """
        Konvertiert ein einzelnes DateTime-Objekt zu String.
        
        Args:
            value: Einzelner DateTime-Wert, None oder NaT
        
        Returns:
            Leer-String oder formatiertes Datum
        """
        # Explizite Prüfung auf alle "leeren" Werte
        if value is None:
            return ''
        if pd.isna(value):
            return ''
        if isinstance(value, float) and pd.isna(value):
            return ''
        if str(value) in ['NaT', 'None', 'nan']:
            return ''
        
        # Formatiere DateTime
        if isinstance(value, (datetime, pd.Timestamp)):
            return value.strftime('%d.%m.%Y %H:%M')
        
        return str(value)

    
    def _contacts_to_dataframe(self) -> pd.DataFrame:
        """
        Konvertiert Contact-Liste zu DataFrame.
        
        Returns:
            DataFrame mit Contact-Daten
        """
        if not self.contacts:
            # Leeres DataFrame mit korrekten Spalten
            return pd.DataFrame(columns=[
                'id', 'name', 'phone', 'created_at', 'updated_at', '_delete'
            ])
        
        # Konvertiere Contacts zu Dicts
        data = []
        for contact in self.contacts:
            data.append({
                'id': contact.id,
                'name': contact.name,
                'phone': contact.phone,
                'created_at': contact.created_at, #self.formatter.parse_datetime_to_string(contact.created_at, include_time=True),
                # 'updated_at': contact.created_at,#contact.updated_at,
                '_delete': False  # Delete Checkbox
            })
        
        df = pd.DataFrame(data)

        df = self._sort_dataframe(df)
        df = self._filter_dataframe(df, st.session_state.get('search_query'))
        
        logger.debug(f"Created DataFrame with {len(df)} rows")
        return df

    def _sort_dataframe(self, df: pd.DataFrame) -> pd.DataFrame:
        if df.empty:
            return df
            
        # ✅ Sortiere nach Konfiguration
        logger.info('sort by {}'.format(self.config.sort_by))
        if self.config.sort_by in df.columns:
            df = df.sort_values(
                self.config.sort_by,
                ascending=self.config.sort_ascending
            )
            df = df.reset_index(drop=True)
            
            logger.debug(
                f"Sorted DataFrame by '{self.config.sort_by}' "
                f"({'ascending' if self.config.sort_ascending else 'descending'})"
            )
        else:
            logger.warning(
                f"Sort column '{self.config.sort_by}' not found in DataFrame"
            )

        return df
    
    def _extract_new_row(self, edited_df: pd.DataFrame, original_df: pd.DataFrame) -> Optional[Dict]:
        """
        Extrahiert neue Zeile aus edited DataFrame.
        
        Erkennt neue Zeilen durch:
        - Fehlende ID (NaN oder 0)
        - Nicht in original DataFrame
        
        Args:
            edited_df: Bearbeitetes DataFrame
            original_df: Original DataFrame
            
        Returns:
            Dict mit neuen Kontaktdaten oder None
        """
        # Finde Zeilen ohne ID
        new_rows = edited_df[
            edited_df['id'].isna() | (edited_df['id'] == 0)
        ]
        
        if new_rows.empty:
            return None
        
        # Nimm letzte neue Zeile (neueste Eingabe)
        new_row = new_rows.iloc[-1]
        
        # Validiere: Name und Phone müssen vorhanden sein
        name = new_row.get('name')
        phone = new_row.get('phone')
        
        if pd.isna(name) or pd.isna(phone):
            logger.debug("New row has empty name or phone, skipping")
            return None
        
        if not str(name).strip() or not str(phone).strip():
            logger.debug("New row has whitespace-only name or phone, skipping")
            return None
        
        logger.info(f"Extracted new row: name='{name}', phone='{phone}'")
        
        return {
            'name': str(name).strip(),
            'phone': str(phone).strip()
        }
    
    def _extract_updated_rows(
        self, 
        edited_df: pd.DataFrame, 
        original_df: pd.DataFrame
    ) -> List[Dict]:
        """
        Extrahiert geänderte Zeilen.
        
        Vergleicht edited mit original DataFrame.
        
        Args:
            edited_df: Bearbeitetes DataFrame
            original_df: Original DataFrame
            
        Returns:
            Liste von Dicts mit Updates
        """
        updates = []
        
        # Nur Zeilen mit ID (existierende Kontakte)
        existing_rows = edited_df[
            ~edited_df['id'].isna() & (edited_df['id'] != 0)
        ]
        
        for idx, edited_row in existing_rows.iterrows():
            contact_id = int(edited_row['id'])
            
            # Finde Original-Zeile
            original_row = original_df[original_df['id'] == contact_id]
            
            if original_row.empty:
                continue
            
            original_row = original_row.iloc[0]
            
            # Prüfe ob Name oder Phone geändert
            name_changed = edited_row['name'] != original_row['name']
            phone_changed = edited_row['phone'] != original_row['phone']
            
            if name_changed or phone_changed:
                updates.append({
                    'id': contact_id,
                    'name': str(edited_row['name']).strip(),
                    'phone': str(edited_row['phone']).strip()
                })
                
                logger.debug(
                    f"Detected update: id={contact_id}, "
                    f"name_changed={name_changed}, phone_changed={phone_changed}"
                )
        
        return updates
    
    def _extract_deleted_ids(self, edited_df: pd.DataFrame) -> List[int]:
        """
        Extrahiert IDs zum Löschen (Checkbox markiert).
        
        Args:
            edited_df: Bearbeitetes DataFrame
            
        Returns:
            Liste von Contact IDs
        """
        # Finde markierte Zeilen
        marked_for_deletion = edited_df[
            edited_df['_delete'] == True
        ]
        
        if marked_for_deletion.empty:
            return []
        
        # Extrahiere IDs
        deleted_ids = [
            int(row['id']) 
            for _, row in marked_for_deletion.iterrows()
            if not pd.isna(row['id']) and row['id'] != 0
        ]
        
        logger.info(f"Marked for deletion: {deleted_ids}")
        
        return deleted_ids

    def dataframes_equal(self, df1: pd.DataFrame, df2: pd.DataFrame) -> bool:
        # Beide leer?
        if len(df1) == 0 and len(df2) == 0:
            return True
        
        # Unterschiedliche Länge?
        if len(df1) != len(df2):
            return False
        
        # Gemeinsame Spalten
        common_cols = list(set(df1.columns) & set(df2.columns))
        return df1[common_cols].equals(df2[common_cols])

    def _filter_dataframe(self, df: pd.DataFrame, search_query: str) -> pd.DataFrame:
        """
        Filtert DataFrame basierend auf Suchanfrage.
        
        Sucht case-insensitive in konfigurierten Spalten.
        
        Args:
            df: Original DataFrame
            search_query: Suchanfrage
            
        Returns:
            Gefiltertes DataFrame
            
        Example:
            >>> df = self._filter_dataframe(df, "max")
            >>> # Findet alle Zeilen mit "Max" oder "max" in Name/Phone
        """
        if not search_query or not search_query.strip():
            return df
        
        search_query = search_query.strip().lower()
        
        # Filtere über konfigurierte Spalten
        mask = pd.Series([False] * len(df))

        # search_columns = ['id', 'name', 'phone']
        
        for column in self.config.search_columns:
            if column in df.columns:
                # Case-insensitive search
                mask |= df[column].astype(str).str.lower().str.contains(
                    search_query,
                    case=False,
                    na=False
                )
        
        filtered_df = df[mask]

        # ✅ WICHTIG: Reset Index nach Filtering!
        filtered_df = filtered_df.reset_index(drop=True)

        self._sort_dataframe(filtered_df)
        
        logger.info(
            f"Filtered DataFrame: {len(df)} -> {len(filtered_df)} rows "
            f"(query='{search_query}')"
        )

        logger.info('df columns {}'.format(df.columns))
        
        return filtered_df
    
    def render(self) -> None:
        """
        Rendert Contact Table Editor.
        
        Hauptmethode - ruft st.data_editor auf und handled Changes.
        """
        logger.debug(f"Rendering ContactTableEditor (key={self.key})")
        
        # Konvertiere Contacts zu DataFrame
        original_df = self._contacts_to_dataframe()

        # Session State für Editor
        if f'{self.key}_df' not in st.session_state:
            st.session_state[f'{self.key}_df'] = original_df.copy()

        if 'search_query' not in st.session_state:
            st.session_state.search_query = ""

        # Data Editor
        st.subheader("📋 Kontakte bearbeiten")
        
        # # Info Box
        # col1, col2, col3 = st.columns(3)
        # with col1:
        #     st.metric("Gesamt Kontakte", len(self.contacts))
        # with col2:
        #     if self.config.enable_add_row:
        #         st.info("➕ Neue Zeile unten hinzufügen")
        # with col3:
        #     if self.config.enable_delete:
        #         st.info("🗑️ Checkbox zum Löschen markieren")
        
        # st.divider()

          # ✅ Search Bar
        # search_query = ""
        if self.config.enable_search:
            col1, col2 = st.columns([9, 1])

            # with col1:
            #     sort_options = {
            #         "Neueste zuerst": ("created_at", False),
            #         "Älteste zuerst": ("created_at", True),
            #         "Name (A-Z)": ("name", True),
            #         "Name (Z-A)": ("name", False), 
            #     }
                
            #     selected_sort = st.selectbox(
            #         "Sortieren nach",
            #         options=list(sort_options.keys()),
            #         index=0,  # Default: ID aufsteigend
            #         key="sort_selector"
            #     )
            
            with col1:
                search_query = st.text_input(
                    "Suche nach",
                    placeholder=self.config.search_placeholder,
                    key=f'{self.key}_search',
                    # label_visibility="collapsed"
                )
                st.session_state.search_query = search_query

            with col2:
                # Anzahl Ergebnisse
                if search_query:
                    filtered_count = len(self._filter_dataframe(original_df, search_query))
                    st.metric(
                        "Gefunden",
                        f"{filtered_count} / {len(original_df)}"
                    )
                else:
                    st.metric("Gesamt", len(self._contacts_to_dataframe()))

                # self.config.sort_by, self.config.sort_ascending = sort_options[selected_sort]
                # original_df = self._sort_dataframe(original_df)
        
        # ✅ Filtere DataFrame
        if search_query:
            display_df = self._filter_dataframe(original_df, search_query)
        else:
            display_df = self._contacts_to_dataframe()

        # ✅ Berechne dynamische Höhe
        num_rows = len(display_df)
        # +1 für Add-Row falls enabled
        if self.config.enable_add_row:
            num_rows += 1

        table_height = self._calculate_height(num_rows)

        logger.info(f"Table height: {table_height}px for {num_rows} rows")
        
        # Render Editor
        edited_df = st.data_editor(
            display_df,
            column_config=self.config.column_config,
            use_container_width=self.config.use_container_width,
            hide_index=self.config.hide_index,
            num_rows="dynamic" if self.config.enable_add_row else "fixed",
            height=table_height,#self.config.height,
            key=f'{self.key}_editor'
        )

         # ✅ No Results Message
        if search_query and len(display_df) == 0:
            st.warning(f"⚠️ Keine Kontakte gefunden für '{search_query}'")
            st.info("💡 Tipp: Versuche eine andere Suchanfrage oder prüfe die Schreibweise")
        
        # Action Buttons
        st.divider()

        if not self.dataframes_equal(self._contacts_to_dataframe(), edited_df):
        
            col1, col2, col3 = st.columns([2, 1, 1])
            
            with col1:
                st.caption("💡 Warnung: Änderungen sind nicht gespeichert") #Tip: werden durch Buttons gespeichert
                # if not self.dataframes_equal(edited_df, display_df):
                #     st.caption("Änderungen sind nicht gespeichert")
            
            with col2:
                save_btn = st.button(
                    "💾 Änderungen speichern",
                    type="primary",
                    use_container_width=True,
                    key=f'{self.key}_save_btn'
                )
                logger.info('speicher doch')
            
            with col3:
                delete_btn = st.button(
                    "🗑️ Markierte löschen",
                    type="secondary",
                    use_container_width=True,
                    key=f'{self.key}_delete_btn',
                    disabled=not self.config.enable_delete
                )
            
            # Handle Save Button
            if save_btn:
                self._handle_save(edited_df, display_df)
            
            # Handle Delete Button
            if delete_btn:
                self._handle_delete(edited_df)
    
    def _handle_save(self, edited_df: pd.DataFrame, original_df: pd.DataFrame) -> None:
        """
        Handled Save Button Click.
        
        Args:
            edited_df: Bearbeitetes DataFrame
            original_df: Original DataFrame
        """
        logger.info("Save button clicked")
        
        changes_made = False
        
        # 1. Check für neue Zeile
        new_row = self._extract_new_row(edited_df, original_df)
        
        if new_row and self.on_add:
            try:
                logger.info(f"Adding new contact: {new_row}")
                self.on_add(new_row['name'], new_row['phone'])
                st.success(f"✅ Kontakt '{new_row['name']}' hinzugefügt!")
                changes_made = True
                
            except Exception as e:
                logger.error(f"Error adding contact: {e}", exc_info=True)
                st.error(f"❌ Fehler beim Hinzufügen: {e}")
        
        # 2. Check für Updates
        updates = self._extract_updated_rows(edited_df, original_df)
        
        if updates and self.on_update:
            for update in updates:
                try:
                    logger.info(f"Updating contact: {update}")
                    self.on_update(
                        update['id'],
                        update['name'],
                        update['phone']
                    )
                    st.success(f"✅ Kontakt ID {update['id']} aktualisiert!")
                    changes_made = True
                    
                except Exception as e:
                    logger.error(f"Error updating contact: {e}", exc_info=True)
                    st.error(f"❌ Fehler beim Aktualisieren: {e}")
        
        # Reload wenn Änderungen
        if changes_made:
            logger.info("Changes saved, triggering rerun")
            st.session_state.contacts_loaded = False
            st.rerun()
        else:
            st.info("ℹ️ Keine Änderungen erkannt")
    
    def _handle_delete(self, edited_df: pd.DataFrame) -> None:
        """
        Handled Delete Button Click.
        
        Args:
            edited_df: Bearbeitetes DataFrame
        """
        logger.info("Delete button clicked")
        
        deleted_ids = self._extract_deleted_ids(edited_df)
        
        if not deleted_ids:
            st.warning("⚠️ Keine Kontakte zum Löschen markiert")
            return
        
        if self.on_delete:
            try:
                logger.info(f"Deleting contacts: {deleted_ids}")
                self.on_delete(deleted_ids)
                
                count = len(deleted_ids)
                st.success(f"✅ {count} Kontakt(e) gelöscht!")
                
                # Reload
                st.session_state.contacts_loaded = False
                st.rerun()
                
            except Exception as e:
                logger.error(f"Error deleting contacts: {e}", exc_info=True)
                st.error(f"❌ Fehler beim Löschen: {e}")


# Factory Function für einfache Verwendung
def create_contact_editor(
    contacts: List[Contact],
    on_add: Callable[[str, str], None],
    on_update: Callable[[int, str, str], None],
    on_delete: Callable[[List[int]], None],
    min_height: int = 200,
    max_height: int = 99999,
    row_height: int = 35,
    sort_by: str = "id",  # ✅ Sortier-Spalte
    sort_ascending: bool = False,  # ✅ Sortier-Richtung,
    enable_search: bool = True,  # ✅ Search aktivieren
    search_placeholder: str = "🔍 Suche nach Name oder Telefonnummer...",  # ✅
    height: int = 400,
    search_columns: List[str] = None,  # ✅ Konfigurierbar
    key: str = "contact_editor",
    placeholder_style: str = "example"  # ✅ NEU
) -> ContactTableEditor:
    """
    Factory Function: Erstellt ContactTableEditor.
    
    Args:
        contacts: Liste von Contacts
        on_add: Add Callback
        on_update: Update Callback
        on_delete: Delete Callback
        min_height: Minimale Tabellen-Höhe (Default: 200px)
        max_height: Maximale Tabellen-Höhe (Default: 800px)
        row_height: Höhe pro Zeile (Default: 35px)
        height: Table Height
        key: Unique Key
        
    Returns:
        ContactTableEditor Instanz
        
    Example:
        >>> editor = create_contact_editor(
        ...     contacts=all_contacts,
        ...     on_add=service.create_contact,
        ...     on_update=service.update_contact,
        ...     on_delete=service.delete_contacts,
        ...     height=500
        ... )
        >>> editor.render()
    """

    """
    Factory Function: Erstellt ContactTableEditor.
    
    Args:
        ...
        placeholder_style: Placeholder Stil
            - "example": "z.B. Max Mustermann"
            - "instruction": "Name eingeben"
            - "format": "+43 XXX XXXXXXX"
            - "simple": "Name"
    """
    
    # # Placeholder basierend auf Stil
    # placeholders = {
    #     "example": {
    #         "name": "z.B. Max Mustermann",
    #         "phone": "z.B. +43 664 1234567"
    #     },
    #     "instruction": {
    #         "name": "Vor- und Nachname eingeben",
    #         "phone": "Telefonnummer eingeben"
    #     },
    #     "format": {
    #         "name": "Format: Vorname Nachname",
    #         "phone": "Format: +43 XXX XXXXXXX"
    #     },
    #     "simple": {
    #         "name": "Name",
    #         "phone": "Telefonnummer"
    #     }
    # }
    
    # selected_placeholders = placeholders.get(placeholder_style, placeholders["example"])
    
    # # Custom Column Config
    # column_config = {
    #     "id": st.column_config.NumberColumn(
    #         "ID",
    #         disabled=True,
    #         width="small"
    #     ),
    #     "name": st.column_config.TextColumn(
    #         "Name",
    #         required=True,
    #         max_chars=100,
    #         width="medium",
    #         placeholder=selected_placeholders["name"],  # ✅
    #         help="Vor- und Nachname des Kontakts"
    #     ),
    #     "phone": st.column_config.TextColumn(
    #         "Telefonnummer",
    #         required=True,
    #         max_chars=20,
    #         width="medium",
    #         placeholder=selected_placeholders["phone"],  # ✅
    #         help="Telefonnummer mit Ländercode"
    #     ),
    #     "created_at": st.column_config.DatetimeColumn(
    #         "Erstellt am",
    #         disabled=True,
    #         format="DD.MM.YYYY HH:mm",
    #         width="medium"
    #     ),
    #     "updated_at": st.column_config.DatetimeColumn(
    #         "Aktualisiert am",
    #         disabled=True,
    #         format="DD.MM.YYYY HH:mm",
    #         width="medium"
    #     ),
    #     "_delete": st.column_config.CheckboxColumn(
    #         "🗑️ Löschen",
    #         help="Zum Löschen markieren",
    #         width="small",
    #         default=False
    #     )
    # }

    config = EditorConfig(
        height=None,  # Auto-calculate
        enable_add_row=False,
        enable_delete=True,
        min_height=min_height,
        max_height=max_height,
        row_height=row_height,
        # column_config=column_config  # ✅ Custom Config
        sort_by=sort_by,  # ✅
        sort_ascending=sort_ascending,  # ✅
        enable_search=enable_search,  # ✅
        search_placeholder=search_placeholder,  # ✅
        search_columns=search_columns  # ✅ Muss übergeben werden!
    )
    
    return ContactTableEditor(
        contacts=contacts,
        on_add=on_add,
        on_update=on_update,
        on_delete=on_delete,
        config=config,
        key=key
    )