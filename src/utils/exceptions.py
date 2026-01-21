"""
Custom Exceptions Module
========================
Definiert spezifische Exceptions für besseres Error Handling.
Folgt dem Fail-Fast Prinzip: Fehler früh erkennen und klar kommunizieren.
"""

class ContactValidationError(Exception):
    """
    Base Exception für alle Validierungsfehler.
    
    Wird geworfen wenn Kontakt-Daten ungültig sind.
    Erlaubt strukturiertes Error Handling im UI Layer.
    """
    pass


class DuplicateContactError(ContactValidationError):
    """
    Exception für Duplikate.
    
    Wird geworfen wenn Telefonnummer bereits existiert.
    Ermöglicht spezifische User-Feedback Messages.
    """
    pass


class InvalidPhoneNumberError(ContactValidationError):
    """
    Exception für ungültige Telefonnummern.
    
    Wird bei Format-Verstößen geworfen.
    """
    pass


class InvalidNameError(ContactValidationError):
    """
    Exception für ungültige Namen.
    
    Wird bei zu kurzen/langen oder ungültigen Namen geworfen.
    """
    pass


class DatabaseError(Exception):
    """
    Exception für Datenbank-Fehler.
    
    Wrapper für SQLAlchemy Exceptions.
    Abstrahiert DB-Details vom UI Layer.
    """
    pass