"""
Services Package
================
Business Logic Layer.

Services:
    - ContactService: Contact Business Logic
"""

from .contact_service import ContactService

__all__ = ['ContactService']

# Optional: Service Factory
def create_contact_service(repository=None):
    """
    Factory Function für ContactService.
    
    Args:
        repository: Optional - ContactRepository Instanz
                   Falls None, wird neue erstellt
    
    Returns:
        ContactService Instanz
        
    Example:
        >>> from src.services import create_contact_service
        >>> service = create_contact_service()
    """
    if repository is None:
        from ..database import DatabaseConnection, ContactRepository
        DatabaseConnection.initialize()
        repository = ContactRepository(DatabaseConnection.get_engine())
    
    return ContactService(repository)