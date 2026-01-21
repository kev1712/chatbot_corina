"""
Contact Validator Module
=========================
Implementiert Single Responsibility Principle: Nur Validierung.
Keine Business Logic, keine DB-Zugriffe.

Design Pattern: Strategy Pattern für verschiedene Validierungsregeln.
"""

# import re
import regex as re  # Statt: import re
from typing import Dict, List, Optional
from dataclasses import dataclass

from ..utils.exceptions import (
    InvalidPhoneNumberError,
    InvalidNameError,
    ContactValidationError
)

from ..utils.logger import get_logger
logger = get_logger(__name__)

@dataclass
class ValidationResult:
    """
    Value Object für Validierungsergebnisse.
    
    Immutable Data Class (Functional Programming Prinzip).
    Macht Validierungsergebnisse typsicher und testbar.
    
    Attributes:
        is_valid: True wenn alle Checks bestanden
        errors: Dict mit Feldnamen als Key und Fehlermeldungen als Value
    """
    is_valid: bool
    errors: Dict[str, str]
    
    def __bool__(self) -> bool:
        """Ermöglicht `if validation_result:` Syntax"""
        return self.is_valid


class ContactValidator:
    """
    Validator für Kontakt-Daten.
    
    Implementiert Separation of Concerns:
    - Nur Validierung, keine Datenpersistenz
    - Stateless: Jede Validierung ist unabhängig
    - Pure Functions wo möglich (deterministische Outputs)
    
    Design Pattern: Validator Pattern (Enterprise Application Architecture)
    """
    
    # Konstanten für Validierungsregeln (Configuration over Code)
    MIN_NAME_LENGTH = 2
    MAX_NAME_LENGTH = 100
    MIN_PHONE_LENGTH = 7  # Kürzeste internationale Nummer
    MAX_PHONE_LENGTH = 20
    
    # Regex Patterns (kompiliert für Performance)
    # Akzeptiert: +43 664 1234567, 0664/1234567, +43-664-1234567, etc.
    PHONE_PATTERN = re.compile(
        r'^[\+]?[(]?[0-9]{1,4}[)]?[-\s\./0-9]*$'
    )
    
    # Name Pattern: Unicode-Buchstaben, Leerzeichen, Bindestriche, Apostrophe
    # Akzeptiert: Max Müller, O'Brien, Jean-Paul, etc.
    NAME_PATTERN = re.compile(
        r'^[\p{L}\p{M}\s\'-]+$',
        re.UNICODE
    )

    # ✅ Name Pattern - Standard Unicode Categories
    # Akzeptiert: Buchstaben, Leerzeichen, Bindestriche, Apostrophe
    # Funktioniert mit Umlauten: ä, ö, ü, é, à, etc.
    # NAME_PATTERN = re.compile(
    #     r'^[a-zA-ZäöüÄÖÜßéèêàâçñ\s\'-]+$',  # Explizite Zeichen
    #     re.UNICODE
    # )
    
    @classmethod
    def validate_contact(
        cls,
        name: str,
        phone: str,
        strict: bool = True
    ) -> ValidationResult:
        """
        Hauptvalidierungs-Methode.
        
        Verwendet Fail-Fast oder Collect-All Strategie je nach `strict`.
        
        Args:
            name: Kontaktname zum Validieren
            phone: Telefonnummer zum Validieren
            strict: Wenn True, stoppt bei erstem Fehler (Fail-Fast)
                   Wenn False, sammelt alle Fehler (Better UX)
        
        Returns:
            ValidationResult mit is_valid Flag und errors Dict
            
        Example:
            >>> result = ContactValidator.validate_contact("Max", "+43664123")
            >>> if result.is_valid:
            ...     save_contact(name, phone)
            ... else:
            ...     show_errors(result.errors)
        """
        errors: Dict[str, str] = {}
        
        # Validiere Name (sammelt Fehler)
        name_errors = cls._validate_name(name)
        if name_errors:
            errors['name'] = name_errors
            if strict:
                # Fail-Fast: Bei erstem Fehler abbrechen
                return ValidationResult(is_valid=False, errors=errors)
        
        # Validiere Phone (sammelt Fehler)
        phone_errors = cls._validate_phone(phone)
        if phone_errors:
            errors['phone'] = phone_errors
            if strict:
                return ValidationResult(is_valid=False, errors=errors)
        
        # Return Result (Success wenn keine Errors)
        return ValidationResult(
            is_valid=len(errors) == 0,
            errors=errors
        )
    
    @classmethod
    def _validate_name(cls, name: str) -> Optional[str]:
        """
        Validiert Namen nach Business Rules.
        
        Private Method (Convention: Prefix mit _).
        Fokus: Single Responsibility - nur Name-Validierung.
        
        Validierungsregeln:
        1. Nicht leer/None
        2. Nur Whitespace nicht erlaubt
        3. Länge zwischen MIN_NAME_LENGTH und MAX_NAME_LENGTH
        4. Nur erlaubte Zeichen (Unicode-Buchstaben, Bindestriche, etc.)
        
        Args:
            name: Zu validierender Name
            
        Returns:
            Fehlermeldung als String oder None wenn valide
            
        Design Note:
            Returns Optional[str] statt Exception werfen
            -> Ermöglicht Sammeln mehrerer Fehler (Better UX)
        """
        logger.info('_validate_name')
        # Guard Clause: None/Empty Check
        if not name:
            return "Name ist erforderlich"
        
        # Trim Whitespace (Defensive Programming)
        name = name.strip()
        
        # Whitespace-Only Check
        if not name:
            return "Name darf nicht nur aus Leerzeichen bestehen"
        
        # Length Validation
        if len(name) < cls.MIN_NAME_LENGTH:
            return f"Name muss mindestens {cls.MIN_NAME_LENGTH} Zeichen lang sein"
        
        if len(name) > cls.MAX_NAME_LENGTH:
            return f"Name darf maximal {cls.MAX_NAME_LENGTH} Zeichen lang sein"
        
        # Character Validation (Regex)
        # Hinweis: re.match nur vom String-Anfang, daher fullmatch verwenden
        if not re.fullmatch(cls.NAME_PATTERN, name):
            return "Name enthält ungültige Zeichen"
        # if not cls.NAME_PATTERN.match(name):
        #     return "Name enthält ungültige Zeichen (nur Buchstaben, Leerzeichen, Bindestriche, Apostrophe erlaubt)"
        
        # Success Case
        return None
    
    @classmethod
    def _validate_phone(cls, phone: str) -> Optional[str]:
        """
        Validiert Telefonnummer nach internationalen Standards.
        
        Akzeptiert verschiedene Formate:
        - International: +43 664 1234567
        - National: 0664 1234567
        - Mit Trennzeichen: +43-664-1234567 oder +43/664/1234567
        
        Args:
            phone: Zu validierende Telefonnummer
            
        Returns:
            Fehlermeldung oder None
            
        Design Note:
            Bewusst tolerant bei Formaten (User-friendly).
            Backend normalisiert später für DB-Speicherung.
        """
        # Guard Clause
        if not phone:
            return "Telefonnummer ist erforderlich"
        
        # Trim
        phone = phone.strip()
        
        if not phone:
            return "Telefonnummer darf nicht nur aus Leerzeichen bestehen"
        
        # Entferne Leerzeichen für Längen-Check
        # (Leerzeichen sind in Format erlaubt, zählen aber nicht zur Länge)
        phone_digits_only = re.sub(r'[\s\-\./\(\)]', '', phone)
        
        # Length Check (auf Digits)
        if len(phone_digits_only) < cls.MIN_PHONE_LENGTH:
            return f"Telefonnummer zu kurz (min. {cls.MIN_PHONE_LENGTH} Ziffern)"
        
        if len(phone_digits_only) > cls.MAX_PHONE_LENGTH:
            return f"Telefonnummer zu lang (max. {cls.MAX_PHONE_LENGTH} Ziffern)"
        
        # Format Check (Regex)
        if not cls.PHONE_PATTERN.match(phone):
            return "Ungültiges Telefonnummer-Format"
        
        # Success
        return None
    
    @classmethod
    def normalize_phone(cls, phone: str) -> str:
        """
        Normalisiert Telefonnummer für DB-Speicherung.
        
        Utility Method: Transformiert verschiedene Formate in Standard-Format.
        Wichtig für Duplikat-Erkennung und konsistente Datenhaltung.
        
        Transformation:
            Input:  "+43 664 / 123-4567" oder "0664 1234567"
            Output: "+43664123456"
        
        Args:
            phone: Telefonnummer in beliebigem Format
            
        Returns:
            Normalisierte Telefonnummer (nur Ziffern und führendes +)
            
        Design Pattern: Canonical Form Pattern
        """
        # Entferne alle Nicht-Ziffern außer führendem +
        if phone.startswith('+'):
            normalized = '+' + re.sub(r'[^\d]', '', phone)
        else:
            # Nationale Nummer: Entferne führende 0, füge Ländercode hinzu
            # Annahme: Österreich (+43) - sollte konfigurierbar sein
            normalized = '+43' + re.sub(r'^0', '', re.sub(r'[^\d]', '', phone))
        
        return normalized
    
    @classmethod
    def validate_and_raise(cls, name: str, phone: str) -> None:
        """
        Validiert und wirft Exception bei Fehler.
        
        Alternative API für Fail-Fast Scenarios.
        Nützlich wenn Exception-Handling bevorzugt wird.
        
        Args:
            name: Kontaktname
            phone: Telefonnummer
            
        Raises:
            InvalidNameError: Bei ungültigem Namen
            InvalidPhoneNumberError: Bei ungültiger Nummer
            ContactValidationError: Bei anderen Validierungsfehlern
            
        Example:
            >>> try:
            ...     ContactValidator.validate_and_raise("A", "123")
            ... except ContactValidationError as e:
            ...     show_error(str(e))
        """
        result = cls.validate_contact(name, phone, strict=True)
        
        if not result.is_valid:
            # Ermittle spezifischen Fehlertyp
            if 'name' in result.errors:
                raise InvalidNameError(result.errors['name'])
            elif 'phone' in result.errors:
                raise InvalidPhoneNumberError(result.errors['phone'])
            else:
                raise ContactValidationError(
                    "Validierung fehlgeschlagen: " + 
                    ', '.join(result.errors.values())
                )