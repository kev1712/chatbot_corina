"""
Contact Service Module
======================
Business Logic Layer für Contact-Operations.

Design Patterns:
- Service Layer Pattern: Trennung Business Logic von Data Access
- Dependency Injection: Repository wird injected
- Single Responsibility: Nur Contact-bezogene Business Logic

Vorteile:
- Testbar (Repository kann gemockt werden)
- Wiederverwendbar (unabhängig von UI)
- Zentrale Business Rules
"""

from typing import List, Optional
from datetime import datetime

from ..database.repository import ContactRepository
# from ..models.contact import Contact
from models import Customer as Contact 
from ..validators.contact_validator import ContactValidator, ValidationResult
from ..utils.exceptions import (
    ContactValidationError,
    DuplicateContactError,
    DatabaseError
)
from ..utils.logger import get_logger

# Logger
logger = get_logger(__name__)


class ContactService:
    """
    Service für Contact Business Logic.
    
    Orchestriert:
    - Validierung (Validator)
    - Datenpersistenz (Repository)
    - Business Rules
    - Error Handling
    - Logging
    
    Design Note:
        Service kennt Repository, aber nicht UI.
        UI kennt Service, aber nicht Repository.
        → Clean Architecture / Layered Architecture
    """
    
    def __init__(self, repository: ContactRepository):
        """
        Initialisiert Service mit Repository.
        
        Dependency Injection Pattern:
        Repository wird von außen übergeben (nicht hier erstellt).
        
        Args:
            repository: ContactRepository Instanz
            
        Example:
            >>> repo = ContactRepository(database_url)
            >>> service = ContactService(repo)
            >>> contact = service.create_contact("Max", "+43664123")
        """
        self.repository = repository
        logger.debug(f"ContactService initialized with {type(repository).__name__}")
    
    def create_contact(self, name: str, phone: str) -> Contact:
        """
        Erstellt neuen Kontakt (Business Logic).
        
        Workflow:
        1. Validiere Input (Business Rule)
        2. Prüfe Duplikate (Business Rule)
        3. Normalisiere Daten (Business Rule)
        4. Persistiere (Delegation an Repository)
        5. Log Success (Audit Trail)
        
        Args:
            name: Kontaktname
            phone: Telefonnummer
            
        Returns:
            Erstellter Contact
            
        Raises:
            ContactValidationError: Bei ungültigen Daten
            DuplicateContactError: Bei Duplikat
            DatabaseError: Bei DB-Fehler
            
        Example:
            >>> service = ContactService(repo)
            >>> try:
            ...     contact = service.create_contact("Max", "+43664123")
            ...     print(f"Created: {contact.id}")
            ... except ContactValidationError as e:
            ...     print(f"Invalid: {e}")
        """
        logger.info(f"Creating contact: name='{name}', phone='{phone}'")
        
        try:
            # Business Rule: Validierung
            validation_result = ContactValidator.validate_contact(
                name=name,
                phone=phone,
                strict=False  # Sammle alle Fehler
            )
            logger.info('Business Rule: Validierung')
            
            if not validation_result:
                error_msg = ", ".join(
                    f"{field}: {error}" 
                    for field, error in validation_result.errors.items()
                )
                logger.warning(f"Validation failed: {error_msg}")
                raise ContactValidationError(error_msg)
            
            # Delegation an Repository

            logger.info('Delegation an Repository: {}'.format(self.repository))
            contact = self.repository.create_contact(name, phone)
            
            # Audit Log
            logger.info(
                f"Contact created successfully: "
                f"id={contact.id}, name='{contact.name}'"
            )
            
            return contact
            
        except (ContactValidationError, DuplicateContactError):
            # Business Exceptions: Re-raise
            raise
            
        except Exception as e:
            # Unerwartete Fehler: Log und wrap
            # logger.error(
            #     f"Unexpected error creating contact: {e}",
            #     exc_info=True
            # )
            # raise DatabaseError(f"Failed to create contact: {e}") from e
            pass
    
    def get_all_contacts(self) -> List[Contact]:
        """
        Lädt alle Kontakte.
        
        Business Logic:
        - Sortierung (könnte erweitert werden)
        - Filtering (könnte hinzugefügt werden)
        - Caching (könnte hinzugefügt werden)
        
        Returns:
            Liste aller Contacts
            
        Raises:
            DatabaseError: Bei DB-Fehler
        """
        logger.debug("Fetching all contacts")
        
        try:
            contacts = self.repository.get_all_contacts()
            logger.debug(f"Fetched {len(contacts)} contacts")
            return contacts
            
        except Exception as e:
            logger.error(f"Error fetching contacts: {e}", exc_info=True)
            raise DatabaseError(f"Failed to fetch contacts: {e}") from e
    
    def get_contact_by_id(self, contact_id: int) -> Optional[Contact]:
        """
        Findet Kontakt nach ID.
        
        Args:
            contact_id: Contact ID
            
        Returns:
            Contact oder None
            
        Raises:
            DatabaseError: Bei DB-Fehler
        """
        logger.debug(f"Fetching contact by ID: {contact_id}")
        
        try:
            contact = self.repository.get_contact_by_id(contact_id)
            
            if contact:
                logger.debug(f"Contact found: {contact.name}")
            else:
                logger.debug(f"Contact not found: ID={contact_id}")
            
            return contact
            
        except Exception as e:
            logger.error(
                f"Error fetching contact {contact_id}: {e}",
                exc_info=True
            )
            raise DatabaseError(f"Failed to fetch contact: {e}") from e
    
    def update_contact(
        self,
        contact_id: int,
        name: Optional[str] = None,
        phone: Optional[str] = None
    ) -> Contact:
        """
        Aktualisiert Kontakt.
        
        Business Rules:
        - Validiere neue Werte
        - Prüfe Duplikate
        - Log Änderungen (Audit Trail)
        
        Args:
            contact_id: ID des zu aktualisierenden Kontakts
            name: Neuer Name (optional)
            phone: Neue Telefonnummer (optional)
            
        Returns:
            Aktualisierter Contact
            
        Raises:
            ValueError: Wenn Contact nicht gefunden
            ContactValidationError: Bei ungültigen Daten
            DuplicateContactError: Bei Duplikat
            DatabaseError: Bei DB-Fehler
        """
        logger.info(f"Updating contact {contact_id}")
        
        try:
            # Delegation an Repository (inkl. Validierung)
            contact = self.repository.update_contact(
                contact_id=contact_id,
                name=name,
                phone=phone
            )
            
            logger.info(
                f"Contact updated: id={contact.id}, "
                f"name='{contact.name}', phone='{contact.phone}'"
            )
            
            return contact
            
        except (ValueError, DuplicateContactError, ContactValidationError):
            raise
            
        except Exception as e:
            logger.error(
                f"Error updating contact {contact_id}: {e}",
                exc_info=True
            )
            raise DatabaseError(f"Failed to update contact: {e}") from e
    
    def delete_contact(self, contact_id: int) -> bool:
        """
        Löscht Kontakt.
        
        Business Rules:
        - Soft Delete möglich (Erweiterung)
        - Cascade Deletes (wenn Relationen existieren)
        - Audit Log
        
        Args:
            contact_id: ID des zu löschenden Kontakts
            
        Returns:
            True wenn gelöscht, False wenn nicht gefunden
            
        Raises:
            DatabaseError: Bei DB-Fehler
        """
        logger.info(f"Deleting contact {contact_id}")
        
        try:
            deleted = self.repository.delete_contact(contact_id)
            
            if deleted:
                logger.info(f"Contact deleted: id={contact_id}")
            else:
                logger.warning(f"Contact not found for deletion: id={contact_id}")
            
            return deleted
            
        except Exception as e:
            logger.error(
                f"Error deleting contact {contact_id}: {e}",
                exc_info=True
            )
            raise DatabaseError(f"Failed to delete contact: {e}") from e
    
    def search_contacts(self, query: str) -> List[Contact]:
        """
        Sucht Kontakte (Erweiterung).
        
        Business Logic:
        - Case-Insensitive Search
        - Partial Match auf Name/Phone
        - Ranking (könnte hinzugefügt werden)
        
        Args:
            query: Suchbegriff
            
        Returns:
            Liste gefundener Contacts
        """
        logger.debug(f"Searching contacts: query='{query}'")
        
        # Hier könnte Repository-Methode aufgerufen werden
        # Für jetzt: Client-Side Filtering
        all_contacts = self.get_all_contacts()
        
        query_lower = query.lower()
        results = [
            contact for contact in all_contacts
            if query_lower in contact.name.lower()
            or query_lower in contact.phone
        ]
        
        logger.debug(f"Search found {len(results)} results")
        return results
    
    def validate_contact_data(self, name: str, phone: str) -> ValidationResult:
        """
        Validiert Contact-Daten (ohne zu speichern).
        
        Nützlich für:
        - UI Echtzeit-Validierung
        - Pre-Submit Checks
        - API Input Validation
        
        Args:
            name: Name zu validieren
            phone: Phone zu validieren
            
        Returns:
            ValidationResult
            
        Example:
            >>> result = service.validate_contact_data("A", "123")
            >>> if not result:
            ...     for field, error in result.errors.items():
            ...         print(f"{field}: {error}")
        """
        return ContactValidator.validate_contact(name, phone, strict=False)

    def delete_contacts(self, contact_ids: List[int]) -> int:
        """
        Löscht mehrere Kontakte.
        
        Args:
            contact_ids: Liste von Contact IDs
            
        Returns:
            Anzahl gelöschter Kontakte
            
        Raises:
            DatabaseError: Bei DB-Fehler
        """
        logger.info(f"Deleting {len(contact_ids)} contacts: {contact_ids}")
        
        deleted_count = 0
        
        for contact_id in contact_ids:
            try:
                if self.delete_contact(contact_id):
                    deleted_count += 1
            except Exception as e:
                logger.error(f"Failed to delete contact {contact_id}: {e}")
                # Continue mit nächstem Contact
        
        logger.info(f"Deleted {deleted_count}/{len(contact_ids)} contacts")
        
        return deleted_count