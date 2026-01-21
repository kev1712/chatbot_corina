"""
Models Package
==============
SQLAlchemy Data Models.
"""

# from .contact import Contact, Base
# from .appointment import Appointment

# __all__ = [
#     'Contact',
#     'Appointment',
#     'Base',
# ]


# """
# Models Package
# ==============
# Enthält alle SQLAlchemy Datenbank-Modelle.

# Models:
#     - Contact: Kontakt-Entity
# """

# from .contact import Contact, Base

# # Alle Models die mit `from models import *` importiert werden
# __all__ = [
#     'Contact',
#     'Base',  # SQLAlchemy Base für Migrations
# ]

# # Optional: Model Registry für Alembic
# def get_all_models():
#     """
#     Gibt alle Model-Klassen zurück.
    
#     Nützlich für:
#     - Alembic Migrations
#     - Database Setup
#     - Testing
    
#     Returns:
#         Liste aller Model-Klassen
#     """
#     return [Contact]