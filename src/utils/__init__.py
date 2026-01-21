"""
Utils Package
=============
Utility Functions & Helpers.

Modules:
    - logger: Logging Configuration
    - exceptions: Custom Exceptions
"""

from .logger import (
    get_logger,
    configure_development_logging,
    configure_production_logging,
    configure_docker_logging
)

from .exceptions import (
    ContactValidationError,
    DuplicateContactError,
    InvalidPhoneNumberError,
    InvalidNameError,
    DatabaseError
)

__all__ = [
    # Logger
    'get_logger',
    'configure_development_logging',
    'configure_production_logging',
    'configure_docker_logging',
    
    # Exceptions
    'ContactValidationError',
    'DuplicateContactError',
    'InvalidPhoneNumberError',
    'InvalidNameError',
    'DatabaseError',
]