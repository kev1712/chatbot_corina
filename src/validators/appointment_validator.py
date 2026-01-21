"""
Appointment Validator Module
=============================
Validierung für Appointment-Daten.

Validiert:
- Appointment Date (nicht in Vergangenheit)
- Appointment Time (Format)
- Notes (Länge)
- Contact ID (existiert)
"""

from datetime import date, time, datetime
from typing import Optional, Dict
from dataclasses import dataclass

from ..utils.exceptions import ContactValidationError
from ..utils.logger import get_logger

logger = get_logger(__name__)


@dataclass
class AppointmentValidationResult:
    """Ergebnis der Appointment-Validierung."""
    is_valid: bool
    errors: Dict[str, str]
    
    def __bool__(self) -> bool:
        return self.is_valid


class AppointmentValidator:
    """Validator für Appointment-Entities."""
    
    # Constraints
    MAX_NOTES_LENGTH = 1000
    MIN_NOTES_LENGTH = 0
    
    @classmethod
    def validate_appointment(
        cls,
        appointment_date: date,
        appointment_time: time,
        notes: Optional[str] = None,
        contact_id: Optional[int] = None,
        allow_past_dates: bool = False
    ) -> AppointmentValidationResult:
        """
        Validiert Appointment-Daten.
        
        Args:
            appointment_date: Termin-Datum
            appointment_time: Termin-Uhrzeit
            notes: Notizen (optional)
            contact_id: Contact ID (optional)
            allow_past_dates: Erlaube Termine in Vergangenheit
            
        Returns:
            AppointmentValidationResult
        """
        errors: Dict[str, str] = {}
        
        # Validiere Datum
        date_error = cls._validate_date(appointment_date, allow_past_dates)
        if date_error:
            errors['appointment_date'] = date_error
        
        # Validiere Zeit
        time_error = cls._validate_time(appointment_time)
        if time_error:
            errors['appointment_time'] = time_error
        
        # Validiere Notizen
        if notes is not None:
            notes_error = cls._validate_notes(notes)
            if notes_error:
                errors['notes'] = notes_error
        
        # Contact ID wird durch Foreign Key validiert
        
        return AppointmentValidationResult(
            is_valid=len(errors) == 0,
            errors=errors
        )
    
    @classmethod
    def _validate_date(cls, appointment_date: date, allow_past: bool) -> Optional[str]:
        """Validiert Termin-Datum."""
        if not isinstance(appointment_date, date):
            return "Ungültiges Datumsformat"
        
        if not allow_past and appointment_date < date.today():
            return "Termin kann nicht in der Vergangenheit liegen"
        
        return None
    
    @classmethod
    def _validate_time(cls, appointment_time: time) -> Optional[str]:
        """Validiert Termin-Uhrzeit."""
        if not isinstance(appointment_time, time):
            return "Ungültiges Zeitformat"
        
        return None
    
    @classmethod
    def _validate_notes(cls, notes: str) -> Optional[str]:
        """Validiert Notizen."""
        if not notes:
            return None
        
        notes_length = len(notes.strip())
        
        if notes_length > cls.MAX_NOTES_LENGTH:
            return f"Notizen dürfen maximal {cls.MAX_NOTES_LENGTH} Zeichen lang sein"
        
        return None
    
    @classmethod
    def validate_and_raise(
        cls,
        appointment_date: date,
        appointment_time: time,
        notes: Optional[str] = None,
        contact_id: Optional[int] = None,
        allow_past_dates: bool = False
    ) -> None:
        """
        Validiert und wirft Exception bei Fehler.
        
        Raises:
            ContactValidationError: Bei Validierungsfehler
        """
        result = cls.validate_appointment(
            appointment_date,
            appointment_time,
            notes,
            contact_id,
            allow_past_dates
        )
        
        if not result.is_valid:
            error_msg = ", ".join(
                f"{field}: {error}"
                for field, error in result.errors.items()
            )
            logger.warning(f"Appointment validation failed: {error_msg}")
            raise ContactValidationError(error_msg)