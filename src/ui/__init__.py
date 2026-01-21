"""
UI Package
==========
Streamlit UI Components & Styling.

Modules:
    - components: Reusable UI Components
    - styles: CSS Styling
"""

from .components import UIComponents, FormValidationHelper
from .styles import AppStyles
from .contact_editor import ContactTableEditor, EditorConfig, create_contact_editor
from .appointment_form import AppointmentForm, create_appointment_form

__all__ = [
    'UIComponents',
    'FormValidationHelper',
    'AppStyles',
    'ContactTableEditor',
    'EditorConfig',
    'create_contact_editor',
    'AppointmentForm',
    'create_appointment_form',
]

# Auto-Inject Styles when package imported
def inject_styles():
    """Injiziert CSS Styles automatisch."""
    AppStyles.inject_custom_css()

# Optional: Auto-Inject beim Import
# inject_styles()  # Nur wenn gewünscht