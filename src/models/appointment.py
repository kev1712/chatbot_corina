"""
Appointment Model
=================
SQLAlchemy Model für Termine.

Schema:
- id: Primary Key
- appointment_date: Termin-Datum
- appointment_time: Termin-Uhrzeit
- contact_id: Foreign Key zu Contact (optional)
- notes: Notizen zum Termin
- created_at: Erstellungszeitpunkt
- updated_at: Aktualisierungszeitpunkt

Relationships:
- contact: Many-to-One zu Contact
"""

from datetime import datetime, date, time
from typing import Optional
from sqlalchemy import Column, Integer, String, Text, DateTime, Date, Time, ForeignKey
from sqlalchemy.orm import relationship, declarative_base

# Verwende gleiche Base wie Contact
# from .contact import Base
from sqlalchemy.ext.declarative import declarative_base
Base = declarative_base()


class Appointment(Base):
    """
    Appointment Entity.
    
    Represents a scheduled appointment with optional contact assignment.
    """
    
    __tablename__ = 'appointments'
    
    # Primary Key
    id = Column(Integer, primary_key=True, autoincrement=True)
    
    # Appointment Details
    appointment_date = Column(Date, nullable=False, index=True)
    appointment_time = Column(Time, nullable=False)
    
    # Contact Relationship (Optional)
    contact_id = Column(
        Integer,
        ForeignKey('contacts.id', ondelete='SET NULL'),
        nullable=True,
        index=True
    )
    
    # Notes
    notes = Column(Text, nullable=True)
    
    # Timestamps
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
        onupdate=datetime.utcnow
    )
    
    # Relationships
    contact = relationship(
        "Contact",
        back_populates="appointments",
        lazy="joined"  # Eager loading
    )
    
    def __repr__(self) -> str:
        """String representation."""
        contact_name = self.contact.name if self.contact else "Unassigned"
        return (
            f"<Appointment(id={self.id}, "
            f"date={self.appointment_date}, "
            f"time={self.appointment_time}, "
            f"contact='{contact_name}')>"
        )
    
    @property
    def datetime_combined(self) -> datetime:
        """Kombiniert Datum und Uhrzeit zu datetime."""
        return datetime.combine(self.appointment_date, self.appointment_time)
    
    @property
    def formatted_datetime(self) -> str:
        """Formatiertes Datum und Uhrzeit."""
        return self.datetime_combined.strftime("%d.%m.%Y %H:%M")
    
    @property
    def contact_name(self) -> str:
        """Name des zugewiesenen Kontakts oder 'Nicht zugewiesen'."""
        return self.contact.name if self.contact else "Nicht zugewiesen"


# Update Contact Model für Relationship
# from .contact import Contact
from models import Customer as Contact

# Füge Relationship zu Contact hinzu (wenn noch nicht vorhanden)
if not hasattr(Contact, 'appointments'):
    Contact.appointments = relationship(
        "Appointment",
        back_populates="contact",
        cascade="all, delete-orphan",
        lazy="dynamic"
    )