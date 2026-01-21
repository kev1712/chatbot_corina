"""
Database Package
================
Database Layer - Connection Management & Repository.

Modules:
    - connection: DatabaseConnection (Singleton)
    - repository: ContactRepository (Data Access)
"""

from .connection import DatabaseConnection, get_db
from .repository import ContactRepository

# Public API
__all__ = [
    'DatabaseConnection',
    'ContactRepository',
    'get_db',
]

# Package-Level Convenience Function
def initialize_database(database_url: str = None):
    """
    Initialisiert Database Connection.
    
    Convenience Wrapper für DatabaseConnection.initialize().
    
    Args:
        database_url: Optional - Database URL
        
    Example:
        >>> from src.database import initialize_database
        >>> initialize_database()
    """
    DatabaseConnection.initialize(database_url)