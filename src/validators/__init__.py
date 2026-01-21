"""
Validators Package
==================
Input Validation Logic.

Validators:
    - ContactValidator: Contact Data Validation
"""

from .contact_validator import ContactValidator, ValidationResult
from .appointment_validator import AppointmentValidator, AppointmentValidationResult


__all__ = [
    'ContactValidator',
    'ValidationResult',
    'AppointmentValidator',
    'AppointmentValidationResult',
]

# Convenience Function
def validate_contact(name: str, phone: str) -> ValidationResult:
    """
    Shortcut für Contact-Validierung.
    
    Args:
        name: Kontaktname
        phone: Telefonnummer
        
    Returns:
        ValidationResult
        
    Example:
        >>> from src.validators import validate_contact
        >>> result = validate_contact("Max", "+43664123")
        >>> if result:
        ...     print("Valid!")
    """
    return ContactValidator.validate_contact(name, phone)