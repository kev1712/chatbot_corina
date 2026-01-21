"""
Appointment Repository Module
==============================
Data Access Layer für Appointments (Repository Pattern).
"""

from typing import List, Optional
from contextlib import contextmanager
from datetime import date, time, datetime
from sqlalchemy import Engine
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

# from ..models.appointment import Appointment, Base
from models import Appointment, Base
from ..utils.exceptions import DatabaseError
from ..validators.appointment_validator import AppointmentValidator
from ..utils.logger import get_logger

logger = get_logger(__name__)


class AppointmentRepository:
    """Repository für Appointment-Entities."""
    
    def __init__(self, engine: Engine):
        """
        Initialisiert Repository mit Engine.
        
        Args:
            engine: SQLAlchemy Engine
        """
        self.engine = engine
        
        self.SessionLocal = sessionmaker(
            autocommit=False,
            autoflush=False,
            bind=self.engine
        )
        
        # Erstelle Tabellen
        Base.metadata.create_all(bind=self.engine)
        
        logger.debug("AppointmentRepository initialized")
    
    @contextmanager
    def session_scope(self):
        """Context Manager für Sessions."""
        session: Session = self.SessionLocal()
        try:
            yield session
            session.commit()
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()
    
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
            Appointment Objekt (detached)
            
        Raises:
            ContactValidationError: Bei Validierungsfehler
            DatabaseError: Bei Datenbankfehler
        """
        # Validierung
        AppointmentValidator.validate_and_raise(
            appointment_date,
            appointment_time,
            notes,
            contact_id
        )
        
        logger.debug(
            f"Creating appointment: date={appointment_date}, "
            f"time={appointment_time}, contact_id={contact_id}"
        )
        
        try:
            with self.session_scope() as session:
                # Erstelle Appointment
                appointment = Appointment(
                    appointment_date=appointment_date,
                    # appointment_time=appointment_time,
                    notes=notes.strip() if notes else None,
                    contact_id=contact_id
                )
                
                session.add(appointment)
                session.flush()
                session.refresh(appointment)
                
                # Expunge
                session.expunge(appointment)
            
            logger.info(f"Appointment created: id={appointment.id}")
            return appointment
            
        except IntegrityError as e:
            logger.error(f"Integrity error: {e}")
            raise DatabaseError(f"Contact ID {contact_id} existiert nicht") from e
            
        except SQLAlchemyError as e:
            logger.error(f"Database error: {e}", exc_info=True)
            raise DatabaseError(f"Datenbankfehler: {e}") from e
    
    def get_all_appointments(self) -> List[Appointment]:
        """
        Lädt alle Termine.
        
        Returns:
            Liste von Appointments
        """
        try:
            with self.session_scope() as session:
                appointments = (
                    session.query(Appointment)
                    .order_by(
                        Appointment.appointment_time.desc()
                        # Appointment.appointment_date.desc(),
                        # Appointment.appointment_time.desc()
                    )
                    .all()
                )
                
                session.expunge_all()
            
            logger.debug(f"Loaded {len(appointments)} appointments")
            return appointments
            
        except SQLAlchemyError as e:
            logger.error(f"Error loading appointments: {e}", exc_info=True)
            raise DatabaseError(f"Fehler beim Laden: {e}") from e
    
    def get_appointment_by_id(self, appointment_id: int) -> Optional[Appointment]:
        """Findet Termin nach ID."""
        try:
            with self.session_scope() as session:
                appointment = session.query(Appointment).get(appointment_id)
                
                if appointment:
                    session.expunge(appointment)
                
            return appointment
            
        except SQLAlchemyError as e:
            logger.error(f"Error getting appointment: {e}", exc_info=True)
            raise DatabaseError(f"Fehler beim Suchen: {e}") from e
    
    def get_appointments_by_contact(self, contact_id: int) -> List[Appointment]:
        """Lädt alle Termine eines Kontakts."""
        try:
            with self.session_scope() as session:
                appointments = (
                    session.query(Appointment)
                    .filter(Appointment.contact_id == contact_id)
                    .order_by(
                        Appointment.appointment_date.desc(),
                        Appointment.appointment_time.desc()
                    )
                    .all()
                )
                
                session.expunge_all()
            
            return appointments
            
        except SQLAlchemyError as e:
            logger.error(f"Error loading contact appointments: {e}", exc_info=True)
            raise DatabaseError(f"Fehler beim Laden: {e}") from e
    
    def get_unassigned_appointments(self) -> List[Appointment]:
        """Lädt alle nicht zugewiesenen Termine."""
        try:
            with self.session_scope() as session:
                appointments = (
                    session.query(Appointment)
                    .filter(Appointment.contact_id.is_(None))
                    .order_by(
                        Appointment.appointment_date.desc(),
                        Appointment.appointment_time.desc()
                    )
                    .all()
                )
                
                session.expunge_all()
            
            return appointments
            
        except SQLAlchemyError as e:
            logger.error(f"Error loading unassigned appointments: {e}", exc_info=True)
            raise DatabaseError(f"Fehler beim Laden: {e}") from e
    
    def update_appointment(
        self,
        appointment_id: int,
        appointment_date: Optional[date] = None,
        appointment_time: Optional[time] = None,
        notes: Optional[str] = None,
        contact_id: Optional[int] = None
    ) -> Appointment:
        """Aktualisiert Termin."""
        if all(v is None for v in [appointment_date, appointment_time, notes, contact_id]):
            raise ValueError("Mindestens ein Feld muss aktualisiert werden")
        
        try:
            with self.session_scope() as session:
                appointment = session.query(Appointment).get(appointment_id)
                
                if not appointment:
                    raise ValueError(f"Termin {appointment_id} nicht gefunden")
                
                # Update Felder
                if appointment_date is not None:
                    appointment.appointment_date = appointment_date
                
                if appointment_time is not None:
                    appointment.appointment_time = appointment_time
                
                if notes is not None:
                    appointment.notes = notes.strip() if notes else None
                
                if contact_id is not None:
                    appointment.contact_id = contact_id
                
                session.flush()
                session.refresh(appointment)
                session.expunge(appointment)
            
            logger.info(f"Appointment updated: id={appointment_id}")
            return appointment
            
        except (ValueError, IntegrityError):
            raise
            
        except SQLAlchemyError as e:
            logger.error(f"Error updating appointment: {e}", exc_info=True)
            raise DatabaseError(f"Fehler beim Aktualisieren: {e}") from e
    
    def delete_appointment(self, appointment_id: int) -> bool:
        """Löscht Termin."""
        try:
            with self.session_scope() as session:
                appointment = session.query(Appointment).get(appointment_id)
                
                if not appointment:
                    return False
                
                session.delete(appointment)
            
            logger.info(f"Appointment deleted: id={appointment_id}")
            return True
            
        except SQLAlchemyError as e:
            logger.error(f"Error deleting appointment: {e}", exc_info=True)
            raise DatabaseError(f"Fehler beim Löschen: {e}") from e