# models.py - SQLAlchemy ORM Models

"""
Contact Model Module
====================
Definiert Domain Model (Domain-Driven Design).

Design Patterns:
- Active Record Pattern (via SQLAlchemy)
- Value Objects für strukturierte Daten
"""

from sqlalchemy import Column, Integer, String, DateTime, Text, ForeignKey, UniqueConstraint
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime

Base = declarative_base()

class Customer(Base):
    """
    Contact Entity (Domain Model).
    
    Repräsentiert einen Kontakt in der Business Domain.
    Mapped auf DB-Tabelle via SQLAlchemy ORM.
    
    Design Notes:
    - Immutable nach Erstellung (wo möglich)
    - Timestamps für Audit Trail
    - Unique Constraint auf Phone für Duplikat-Prevention
    
    Attributes:
        id: Primary Key (Auto-Increment)
        name: Kontaktname (Required, Max 100 Zeichen)
        phone: Telefonnummer (Required, Unique, Max 20 Zeichen)
        created_at: Erstellungszeitpunkt (Auto-Set)
        updated_at: Letztes Update (Auto-Update)
    """

    # Tabellenname (Convention: Plural, lowercase)
    __tablename__ = 'customers'
    
    # Primary Key (Auto-Increment Integer)
    # Surrogate Key Pattern: ID unabhängig von Business Data
    id = Column(
        Integer, 
        primary_key=True,
        autoincrement=True,
        comment="Eindeutige ID des Kontakts"
    )

    # Business Attributes
    name = Column(
        String(255), # Max Length aus Validator
        nullable=False, # Required Field
        comment="Name des Kontakts"
    ) 
    phone = Column(
        String(50), # Max Length aus Validator
        nullable=False, # Required Field
        unique=True,  # Business Constraint: Phone ist eindeutig
        index=True,  # Index für schnelle Duplikat-Checks
        comment="Telefonnummer (normalisiert)"
    )

    # Audit Timestamps (Temporal Data Pattern)
    created_at = Column(
        DateTime, 
        nullable=False,
        default=datetime.utcnow, # UTC für Timezone-Unabhängigkeit
        comment="Erstellungszeitpunkt"
    )

    # updated_at = Column(
    #     DateTime,
    #     nullable=False,
    #     default=datetime.utcnow,
    #     onupdate=datetime.utcnow,  # Auto-Update bei Änderung
    #     comment="Letzter Update-Zeitpunkt"
    # )
    
    # Relationships
    appointments = relationship("Appointment", back_populates="customer", cascade="all, delete-orphan")
    messages = relationship("MessageLog", back_populates="customer", cascade="all, delete-orphan")

    # Unique Constraint (explizit für bessere Fehlerbehandlung)
    __table_args__ = (
        UniqueConstraint('phone', name='uq_contacts_phone'),
        {'comment': 'Kontakte / Kunden Tabelle'}
    )
    
    def __repr__(self) -> str:
        """
        String-Repräsentation für Debugging.
        
        Convention: Zeigt alle relevanten Attribute
        """
        return (
            f"<Contact(id={self.id}, "
            f"name='{self.name}', "
            f"phone='{self.phone}')>"
        )
    
    def __str__(self) -> str:
        """
        User-friendly String-Repräsentation.
        
        Für UI Display.
        """
        return f"{self.name} ({self.phone})"
    
    def to_dict(self) -> dict:
        """
        Konvertiert zu Dictionary.
        
        Nützlich für:
        - JSON Serialization
        - DataFrame Conversion
        - API Responses
        
        Returns:
            Dict mit allen Attributen
        """
        return {
            'id': self.id,
            'name': self.name,
            'phone': self.phone,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            # 'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }

class Appointment(Base):
    __tablename__ = 'appointments'
    
    id = Column(Integer, primary_key=True)
    customer_id = Column(Integer, ForeignKey('customers.id', ondelete='CASCADE'), nullable=False)
    appointment_time = Column(DateTime, nullable=False)
    status = Column(String(50), default='booked')
    notes = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    customer = relationship("Customer", back_populates="appointments")

class MessageLog(Base):
    __tablename__ = 'message_logs'
    
    id = Column(Integer, primary_key=True)
    customer_id = Column(Integer, ForeignKey('customers.id', ondelete='CASCADE'), nullable=False)
    direction = Column(String(20), nullable=False)  # 'outbound' or 'inbound'
    message = Column(Text, nullable=False)
    sent_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    customer = relationship("Customer", back_populates="messages")