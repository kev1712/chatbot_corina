"""
Appointment Service Module
===========================
Business Logic Layer für Appointment-Operations.

Responsibilities:
- Validierung vor Datenbankoperationen
- Geschäftslogik (z.B. Terminkonflikt-Prüfung)
- Koordination zwischen Repository und UI
- Logging und Error Handling
"""

from typing import List, Optional
from datetime import date, time

from ..database.appointment_repository import AppointmentRepository
# from ..models.appointment import Appointment
from models import Appointment
from ..validators.appointment_validator import AppointmentValidator, AppointmentValidationResult
from ..utils.exceptions import (
    ContactValidationError,
    DatabaseError
)
from ..utils.logger import get_logger

logger = get_logger(__name__)


class AppointmentService:
    """Service für Appointment Business Logic."""
    
    def __init__(self, repository: AppointmentRepository):
        """
        Initialisiert Service mit Repository.
        
        Args:
            repository: AppointmentRepository Instanz
        """
        self.repository = repository
        logger.debug(f"AppointmentService initialized with {type(repository).__name__}")
    
    def create_appointment(
        self,
        appointment_date: date,
        appointment_time: time,
        notes: Optional[str] = None,
        contact_id: Optional[int] = None
    ) -> Appointment:
        """
        Erstellt neuen Termin.
        
        Args:
            appointment_date: Termin-Datum
            appointment_time: Termin-Uhrzeit
            notes: Notizen (optional)
            contact_id: Kontakt-ID (optional)
            
        Returns:
            Erstellter Appointment
            
        Raises:
            ContactValidationError: Bei ungültigen Daten
            DatabaseError: Bei DB-Fehler
        """
        logger.info(
            f"Creating appointment: date={appointment_date}, "
            f"time={appointment_time}, contact_id={contact_id}"
        )
        
        try:
            # Validierung
            validation_result = AppointmentValidator.validate_appointment(
                appointment_date=appointment_date,
                appointment_time=appointment_time,
                notes=notes,
                contact_id=contact_id,
                allow_past_dates=False
            )
            
            if not validation_result:
                error_msg = ", ".join(
                    f"{field}: {error}"
                    for field, error in validation_result.errors.items()
                )
                logger.warning(f"Validation failed: {error_msg}")
                raise ContactValidationError(error_msg)
            
            # Delegation an Repository
            appointment = self.repository.create_appointment(
                appointment_date=appointment_date,
                appointment_time=appointment_time,
                notes=notes,
                contact_id=contact_id
            )
            
            # Audit Log
            logger.info(
                f"Appointment created successfully: "
                f"id={appointment.id}, date={appointment.appointment_date}"
            )
            
            return appointment
            
        except ContactValidationError:
            raise
            
        except Exception as e:
            logger.error(
                f"Unexpected error creating appointment: {e}",
                exc_info=True
            )
            raise DatabaseError(f"Failed to create appointment: {e}") from e
    
    def get_all_appointments(self) -> List[Appointment]:
        """Lädt alle Termine."""
        logger.debug("Fetching all appointments")
        
        try:
            appointments = self.repository.get_all_appointments()
            logger.debug(f"Fetched {len(appointments)} appointments")
            return appointments
            
        except Exception as e:
            logger.error(f"Error fetching appointments: {e}", exc_info=True)
            raise DatabaseError(f"Failed to fetch appointments: {e}") from e
    
    def get_appointment_by_id(self, appointment_id: int) -> Optional[Appointment]:
        """Findet Termin nach ID."""
        logger.debug(f"Fetching appointment by ID: {appointment_id}")
        
        try:
            appointment = self.repository.get_appointment_by_id(appointment_id)
            
            if appointment:
                logger.debug(f"Appointment found: {appointment.formatted_datetime}")
            else:
                logger.debug(f"Appointment not found: ID={appointment_id}")
            
            return appointment
            
        except Exception as e:
            logger.error(
                f"Error fetching appointment {appointment_id}: {e}",
                exc_info=True
            )
            raise DatabaseError(f"Failed to fetch appointment: {e}") from e
    
    def get_appointments_by_contact(self, contact_id: int) -> List[Appointment]:
        """Lädt alle Termine eines Kontakts."""
        logger.debug(f"Fetching appointments for contact: {contact_id}")
        
        try:
            appointments = self.repository.get_appointments_by_contact(contact_id)
            logger.debug(f"Found {len(appointments)} appointments for contact {contact_id}")
            return appointments
            
        except Exception as e:
            logger.error(
                f"Error fetching appointments for contact {contact_id}: {e}",
                exc_info=True
            )
            raise DatabaseError(f"Failed to fetch appointments: {e}") from e
    
    def get_unassigned_appointments(self) -> List[Appointment]:
        """Lädt alle nicht zugewiesenen Termine."""
        logger.debug("Fetching unassigned appointments")
        
        try:
            appointments = self.repository.get_unassigned_appointments()
            logger.debug(f"Found {len(appointments)} unassigned appointments")
            return appointments
            
        except Exception as e:
            logger.error(f"Error fetching unassigned appointments: {e}", exc_info=True)
            raise DatabaseError(f"Failed to fetch appointments: {e}") from e
    
    def update_appointment(
        self,
        appointment_id: int,
        appointment_date: Optional[date] = None,
        appointment_time: Optional[time] = None,
        notes: Optional[str] = None,
        contact_id: Optional[int] = None
    ) -> Appointment:
        """Aktualisiert Termin."""
        logger.info(f"Updating appointment {appointment_id}")
        
        try:
            appointment = self.repository.update_appointment(
                appointment_id=appointment_id,
                appointment_date=appointment_date,
                appointment_time=appointment_time,
                notes=notes,
                contact_id=contact_id
            )
            
            logger.info(
                f"Appointment updated: id={appointment.id}, "
                f"date={appointment.appointment_date}, time={appointment.appointment_time}"
            )
            
            return appointment
            
        except (ValueError, ContactValidationError):
            raise
            
        except Exception as e:
            logger.error(
                f"Error updating appointment {appointment_id}: {e}",
                exc_info=True
            )
            raise DatabaseError(f"Failed to update appointment: {e}") from e
    
    def assign_contact(self, appointment_id: int, contact_id: int) -> Appointment:
        """
        Weist Termin einem Kontakt zu.
        
        Args:
            appointment_id: Termin-ID
            contact_id: Kontakt-ID
            
        Returns:
            Aktualisierter Appointment
        """
        logger.info(f"Assigning contact {contact_id} to appointment {appointment_id}")
        
        return self.update_appointment(
            appointment_id=appointment_id,
            contact_id=contact_id
        )
    
    def unassign_contact(self, appointment_id: int) -> Appointment:
        """
        Entfernt Kontakt-Zuweisung von Termin.
        
        Args:
            appointment_id: Termin-ID
            
        Returns:
            Aktualisierter Appointment
        """
        logger.info(f"Unassigning contact from appointment {appointment_id}")
        
        return self.update_appointment(
            appointment_id=appointment_id,
            contact_id=None
        )
    
    def delete_appointment(self, appointment_id: int) -> bool:
        """Löscht Termin."""
        logger.info(f"Deleting appointment {appointment_id}")
        
        try:
            deleted = self.repository.delete_appointment(appointment_id)
            
            if deleted:
                logger.info(f"Appointment deleted: id={appointment_id}")
            else:
                logger.warning(f"Appointment not found for deletion: id={appointment_id}")
            
            return deleted
            
        except Exception as e:
            logger.error(
                f"Error deleting appointment {appointment_id}: {e}",
                exc_info=True
            )
            raise DatabaseError(f"Failed to delete appointment: {e}") from e
    
    def delete_appointments(self, appointment_ids: List[int]) -> int:
        """
        Löscht mehrere Termine.
        
        Args:
            appointment_ids: Liste von Appointment IDs
            
        Returns:
            Anzahl gelöschter Termine
        """
        logger.info(f"Deleting {len(appointment_ids)} appointments: {appointment_ids}")
        
        deleted_count = 0
        
        for appointment_id in appointment_ids:
            try:
                if self.delete_appointment(appointment_id):
                    deleted_count += 1
            except Exception as e:
                logger.error(f"Failed to delete appointment {appointment_id}: {e}")
                # Continue mit nächstem Appointment
        
        logger.info(f"Deleted {deleted_count}/{len(appointment_ids)} appointments")
        
        return deleted_count
    
    def validate_appointment_data(
        self,
        appointment_date: date,
        appointment_time: time,
        notes: Optional[str] = None,
        contact_id: Optional[int] = None
    ) -> AppointmentValidationResult:
        """Validiert Appointment-Daten ohne zu speichern."""
        return AppointmentValidator.validate_appointment(
            appointment_date,
            appointment_time,
            notes,
            contact_id,
            allow_past_dates=False
        )