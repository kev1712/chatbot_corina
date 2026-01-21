"""
Contact Repository Module
==========================
Data Access Layer (Repository Pattern).

Abstrahiert DB-Zugriffe vom Business Logic Layer.
Ermöglicht einfaches Testen und DB-Wechsel.

Design Pattern: Repository Pattern (Domain-Driven Design)
"""

from typing import List, Optional

from contextlib import contextmanager
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from models import Customer as Contact #from ..models.contact import Contact, Base
# from ..utils.exceptions import DuplicateContactError, DatabaseError
# from ..validators.contact_validator import ContactValidator

from database import get_db
import sys

import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout)  # Direkt auf stdout
    ],
    force=True  # Überschreibe existierende Konfiguration
)
_logger = logging.getLogger(__name__)



class ContactRepository:
    """
    Repository für Contact-Entities und alle Kontakt-Datenbankoperationen
    
    Kapselt alle DB-Operationen für Contacts.
    Single Responsibility: Nur Datenpersistenz.
    
    Design Patterns:
    - Repository Pattern: Abstrahiert DB-Zugriff
    - Unit of Work Pattern: Session Management
    - Context Manager Protocol: Ressourcen-Management
    """

    # def __init__(self, database_url: str):
    #     """
    #     Initialisiert Repository mit DB-Connection.
        
    #     Args:
    #         database_url: SQLAlchemy Database URL
    #                      Format: dialect+driver://user:pass@host/database
    #                      Example: postgresql://user:pass@localhost/db
    #                              sqlite:///path/to/database.db
    #     """
    #     # Erstelle Engine (Connection Pool Pattern)
    #     self.engine = create_engine(
    #         database_url,
    #         # Connection Pooling Config
    #         pool_pre_ping=True,  # Prüfe Connection vor Verwendung
    #         pool_recycle=3600,   # Recycle Connections nach 1h
    #         echo=False,          # SQL Logging (True für Debug)
    #     )
        
    #     # Session Factory (Factory Pattern)
    #     self.SessionLocal = sessionmaker(
    #         autocommit=False,  # Explicit Transaction Management
    #         autoflush=False,   # Manual Flush Control
    #         bind=self.engine
    #     )
        
    #     # Erstelle Tabellen wenn nicht vorhanden
    #     # In Production: Verwende Alembic Migrations!
    #     Base.metadata.create_all(bind=self.engine)

    # @contextmanager
    # def session_scope(self):
    #     """
    #     Context Manager für DB-Sessions.
        
    #     Implementiert Unit of Work Pattern:
    #     - Automatisches Commit bei Success
    #     - Automatisches Rollback bei Exception
    #     - Garantiertes Session-Cleanup
        
    #     Yields:
    #         SQLAlchemy Session
            
    #     Example:
    #         >>> repo = ContactRepository(db_url)
    #         >>> with repo.session_scope() as session:
    #         ...     contact = Contact(name="Max", phone="+43664123")
    #         ...     session.add(contact)
    #         ...     # Automatisches Commit beim Exit
        
    #     Design Pattern: Context Manager Protocol (__enter__/__exit__)
    #     """
    #     session: Session = self.SessionLocal()
    #     try:
    #         yield session
    #         session.commit()  # Commit wenn kein Error
    #     except Exception as e:
    #         session.rollback()  # Rollback bei Error
    #         raise  # Re-raise Exception für Caller
    #     finally:
    #         session.close()  # Cleanup garantiert
    
    @staticmethod
    def get_all() -> List[Contact]:
        """Alle Kontakte laden"""
        with get_db() as db:
            _logger.info('return all {}'.format(db.query(Contact).all()))
            return db.query(Contact).all()
    
    @staticmethod
    def get_by_id(contact_id: int) -> Optional[Contact]:
        """Kontakt nach ID suchen"""
        with get_db() as db:
            return db.query(Contact).filter(Contact.id == contact_id).first()
    
    @staticmethod
    def create(name: str, phone: str) -> Contact:
        """Neuen Kontakt erstellen"""
        with get_db() as db:
            contact = Contact(name=name, phone=phone)
            db.add(contact)
            db.flush()  # Um ID zu erhalten
            db.refresh(contact)
            return contact
    
    @staticmethod
    def delete_all() -> int:
        """Alle Kontakte löschen, gibt Anzahl zurück"""
        with get_db() as db:
            count = db.query(Contact).delete()
            return count
    
    @staticmethod
    def bulk_replace(contacts_data: List[dict]) -> bool:
        """Alle Kontakte löschen und neue einfügen"""
        with get_db() as db:
            # Alle löschen
            db.query(Contact).delete()
            
            # Neue einfügen
            for data in contacts_data:
                contact = Contact(
                    name=data['name'],
                    phone=data['phone']
                )
                db.add(contact)
            
            return True

    # def create_contact(self, name: str, phone: str) -> Contact:
    #     """
    #     Erstellt neuen Kontakt.
        
    #     Business Rules:
    #     1. Validiere Input (Delegation an Validator)
    #     2. Normalisiere Phone für konsistente Speicherung
    #     3. Prüfe Duplikate (Phone ist Unique Constraint)
    #     4. Persistiere in DB
        
    #     Args:
    #         name: Kontaktname
    #         phone: Telefonnummer
            
    #     Returns:
    #         Erstelltes Contact-Objekt mit ID
            
    #     Raises:
    #         DuplicateContactError: Wenn Phone bereits existiert
    #         DatabaseError: Bei anderen DB-Fehlern
    #         ContactValidationError: Bei Validierungsfehlern
            
    #     Example:
    #         >>> repo = ContactRepository(db_url)
    #         >>> contact = repo.create_contact("Max", "+43664123")
    #         >>> print(contact.id)  # Auto-generierte ID
    #     """
    #     # Validiere Input (Fail-Fast)
    #     ContactValidator.validate_and_raise(name, phone)
        
    #     # Normalisiere Phone (Canonical Form)
    #     normalized_phone = ContactValidator.normalize_phone(phone)
        
    #     try:
    #         with self.session_scope() as session:
    #             # Prüfe Duplikat BEVOR Insert
    #             # (Verhindert Unique Constraint Violation)
    #             existing = self._find_by_phone(session, normalized_phone)
    #             if existing:
    #                 raise DuplicateContactError(
    #                     f"Kontakt mit Telefonnummer '{phone}' "
    #                     f"existiert bereits: {existing.name}"
    #                 )
                
    #             # Erstelle Contact Entity
    #             contact = Contact(
    #                 name=name.strip(),
    #                 phone=normalized_phone
    #             )
                
    #             # Persistiere (Active Record Pattern)
    #             session.add(contact)
    #             session.flush()  # Hole ID ohne Commit
                
    #             # Refresh für Timestamps
    #             session.refresh(contact)
                
    #             return contact
                
    #     except DuplicateContactError:
    #         # Re-raise Business Exception
    #         raise
            
    #     except IntegrityError as e:
    #         # Unique Constraint Violation (Fallback)
    #         # Sollte durch Pre-Check verhindert werden
    #         raise DuplicateContactError(
    #             f"Telefonnummer '{phone}' bereits vorhanden"
    #         ) from e
            
    #     except SQLAlchemyError as e:
    #         # Wrap DB-spezifische Exceptions
    #         raise DatabaseError(
    #             f"Datenbankfehler beim Erstellen des Kontakts: {str(e)}"
    #         ) from e
    
    # def get_all_contacts(self) -> List[Contact]:
    #     """
    #     Lädt alle Kontakte.
        
    #     Sortiert nach Name (Case-Insensitive) für konsistente UI.
        
    #     Returns:
    #         Liste aller Contacts, sortiert nach Name
            
    #     Raises:
    #         DatabaseError: Bei DB-Fehlern
            
    #     Design Note:
    #         Returns Liste statt Generator für einfacheres Error Handling.
    #         Bei großen Datasets: Pagination implementieren!
    #     """
    #     try:
    #         with self.session_scope() as session:
    #             contacts = (
    #                 session.query(Contact)
    #                 .order_by(Contact.name.asc())  # Alphabetisch
    #                 .all()
    #             )
                
    #             # Detach von Session (vermeidet Lazy Loading Issues)
    #             session.expunge_all()
                
    #             return contacts
                
    #     except SQLAlchemyError as e:
    #         raise DatabaseError(
    #             f"Datenbankfehler beim Laden der Kontakte: {str(e)}"
    #         ) from e
    
    # def get_contact_by_id(self, contact_id: int) -> Optional[Contact]:
    #     """
    #     Findet Kontakt nach ID.
        
    #     Args:
    #         contact_id: ID des Kontakts
            
    #     Returns:
    #         Contact oder None wenn nicht gefunden
            
    #     Raises:
    #         DatabaseError: Bei DB-Fehlern
    #     """
    #     try:
    #         with self.session_scope() as session:
    #             contact = session.query(Contact).get(contact_id)
                
    #             if contact:
    #                 session.expunge(contact)
                
    #             return contact
                
    #     except SQLAlchemyError as e:
    #         raise DatabaseError(
    #             f"Datenbankfehler beim Suchen des Kontakts: {str(e)}"
    #         ) from e
    
    # def update_contact(
    #     self,
    #     contact_id: int,
    #     name: Optional[str] = None,
    #     phone: Optional[str] = None
    # ) -> Contact:
    #     """
    #     Aktualisiert Kontakt.
        
    #     Partial Update Pattern: Nur übergebene Felder werden geändert.
        
    #     Args:
    #         contact_id: ID des zu aktualisierenden Kontakts
    #         name: Neuer Name (optional)
    #         phone: Neue Telefonnummer (optional)
            
    #     Returns:
    #         Aktualisierter Contact
            
    #     Raises:
    #         ValueError: Wenn Contact nicht gefunden
    #         DuplicateContactError: Wenn neue Phone bereits existiert
    #         DatabaseError: Bei DB-Fehlern
    #     """
    #     # Mindestens ein Feld muss übergeben werden
    #     if name is None and phone is None:
    #         raise ValueError("Mindestens ein Feld muss aktualisiert werden")
        
    #     try:
    #         with self.session_scope() as session:
    #             # Lade existierenden Contact
    #             contact = session.query(Contact).get(contact_id)
                
    #             if not contact:
    #                 raise ValueError(f"Kontakt mit ID {contact_id} nicht gefunden")
                
    #             # Update Name (wenn übergeben)
    #             if name is not None:
    #                 # Validiere neuen Namen
    #                 name_error = ContactValidator._validate_name(name)
    #                 if name_error:
    #                     raise ValueError(f"Ungültiger Name: {name_error}")
                    
    #                 contact.name = name.strip()
                
    #             # Update Phone (wenn übergeben)
    #             if phone is not None:
    #                 # Validiere neue Nummer
    #                 phone_error = ContactValidator._validate_phone(phone)
    #                 if phone_error:
    #                     raise ValueError(f"Ungültige Telefonnummer: {phone_error}")
                    
    #                 normalized_phone = ContactValidator.normalize_phone(phone)
                    
    #                 # Prüfe Duplikat (außer wenn gleiche Nummer)
    #                 if normalized_phone != contact.phone:
    #                     existing = self._find_by_phone(session, normalized_phone)
    #                     if existing and existing.id != contact_id:
    #                         raise DuplicateContactError(
    #                             f"Telefonnummer bereits vergeben an: {existing.name}"
    #                         )
                    
    #                 contact.phone = normalized_phone
                
    #             # updated_at wird automatisch gesetzt (onupdate)
    #             session.flush()
    #             session.refresh(contact)
    #             session.expunge(contact)
                
    #             return contact
                
    #     except (ValueError, DuplicateContactError):
    #         raise
            
    #     except SQLAlchemyError as e:
    #         raise DatabaseError(
    #             f"Datenbankfehler beim Aktualisieren: {str(e)}"
    #         ) from e
    
    # def delete_contact(self, contact_id: int) -> bool:
    #     """
    #     Löscht Kontakt.
        
    #     Args:
    #         contact_id: ID des zu löschenden Kontakts
            
    #     Returns:
    #         True wenn gelöscht, False wenn nicht gefunden
            
    #     Raises:
    #         DatabaseError: Bei DB-Fehlern
    #     """
    #     try:
    #         with self.session_scope() as session:
    #             contact = session.query(Contact).get(contact_id)
                
    #             if not contact:
    #                 return False
                
    #             session.delete(contact)
    #             return True
                
    #     except SQLAlchemyError as e:
    #         raise DatabaseError(
    #             f"Datenbankfehler beim Löschen: {str(e)}"
    #         ) from e
    
    # def _find_by_phone(self, session: Session, phone: str) -> Optional[Contact]:
    #     """
    #     Hilfsmethode: Findet Kontakt nach Phone (normalisiert).
        
    #     Private Method für interne Duplikat-Checks.
        
    #     Args:
    #         session: Aktive DB-Session
    #         phone: Normalisierte Telefonnummer
            
    #     Returns:
    #         Contact oder None
    #     """
    #     return (
    #         session.query(Contact)
    #         .filter(Contact.phone == phone)
    #         .first()
    #     )