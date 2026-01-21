"""
UI Styles Module
================
Zentralisiertes CSS für konsistentes Design.

Best Practices:
- DRY: Styles an einem Ort
- Konsistenz: Einheitliches Look & Feel
- Maintainability: Leicht zu ändern
- Theming: Farben als Variablen
"""

import streamlit as st


class AppStyles:
    """
    Zentrale Style-Definitionen.
    
    Alle CSS-Styles an einem Ort für einfache Wartung.
    """
    
    # Farb-Schema (Theme Variables)
    PRIMARY_COLOR = "#2196F3"  # Material Blue
    SUCCESS_COLOR = "#4CAF50"  # Grün
    ERROR_COLOR = "#F44336"    # Rot
    WARNING_COLOR = "#FF9800"  # Orange
    INFO_COLOR = "#00BCD4"     # Cyan
    
    # Grautöne
    GRAY_100 = "#F5F5F5"
    GRAY_200 = "#EEEEEE"
    GRAY_300 = "#E0E0E0"
    GRAY_700 = "#616161"
    GRAY_900 = "#212121"
    
    @classmethod
    def inject_custom_css(cls) -> None:
        """
        Injiziert Custom CSS in Streamlit App.
        
        Sollte einmal am App-Start aufgerufen werden.
        
        Example:
            >>> # In app.py
            >>> AppStyles.inject_custom_css()
        """
        css = f"""
        <style>
        /* ==========================================
           GLOBAL STYLES
           ========================================== */
        
        /* Entferne Streamlit Branding (optional) */
        #MainMenu {{visibility: hidden;}}
        footer {{visibility: hidden;}}
        
        /* App Container Styling */
        .main {{
            padding: 2rem;
        }}
        
        /* ==========================================
           FORM STYLES
           ========================================== */
        
        /* Verstecke "Press Enter to submit" Hint */
        [data-testid="InputInstructions"] {{
            display: none !important;
        }}
        
        /* Form Container */
        .stForm {{
            background-color: {cls.GRAY_100};
            padding: 1.5rem;
            border-radius: 10px;
            border: 1px solid {cls.GRAY_300};
        }}
        
        /* Text Input Styling */
        .stTextInput > div > div > input {{
            border-radius: 8px;
            border: 2px solid {cls.GRAY_300};
            padding: 0.5rem;
        }}
        
        .stTextInput > div > div > input:focus {{
            border-color: {cls.PRIMARY_COLOR};
            box-shadow: 0 0 0 2px rgba(33, 150, 243, 0.1);
        }}
        
        /* ==========================================
           BUTTON STYLES
           ========================================== */
        
        /* Primary Button */
        .stButton > button[kind="primary"] {{
            background-color: {cls.PRIMARY_COLOR};
            color: white;
            border: none;
            border-radius: 8px;
            padding: 0.5rem 1.5rem;
            font-weight: 600;
            transition: all 0.3s ease;
        }}
        
        .stButton > button[kind="primary"]:hover {{
            background-color: #1976D2;
            box-shadow: 0 4px 8px rgba(33, 150, 243, 0.3);
            transform: translateY(-2px);
        }}
        
        /* Secondary Button */
        .stButton > button[kind="secondary"] {{
            background-color: white;
            color: {cls.GRAY_700};
            border: 2px solid {cls.GRAY_300};
            border-radius: 8px;
            padding: 0.5rem 1.5rem;
            transition: all 0.3s ease;
        }}
        
        .stButton > button[kind="secondary"]:hover {{
            border-color: {cls.PRIMARY_COLOR};
            color: {cls.PRIMARY_COLOR};
            box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
        }}
        
        /* ==========================================
           CONTAINER STYLES
           ========================================== */
        
        /* Card Container */
        .contact-card {{
            background-color: white;
            padding: 1.5rem;
            border-radius: 10px;
            border: 1px solid {cls.GRAY_300};
            margin: 0.5rem 0;
            box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
            transition: all 0.3s ease;
        }}
        
        .contact-card:hover {{
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
            transform: translateY(-2px);
        }}
        
        /* Info Box */
        .info-box {{
            background-color: #E3F2FD;
            border-left: 5px solid {cls.INFO_COLOR};
            padding: 1rem;
            border-radius: 5px;
            margin: 1rem 0;
        }}
        
        /* Warning Box */
        .warning-box {{
            background-color: #FFF3E0;
            border-left: 5px solid {cls.WARNING_COLOR};
            padding: 1rem;
            border-radius: 5px;
            margin: 1rem 0;
        }}
        
        /* Error Box */
        .error-box {{
            background-color: #FFEBEE;
            border-left: 5px solid {cls.ERROR_COLOR};
            padding: 1rem;
            border-radius: 5px;
            margin: 1rem 0;
        }}
        
        /* Success Box */
        .success-box {{
            background-color: #E8F5E9;
            border-left: 5px solid {cls.SUCCESS_COLOR};
            padding: 1rem;
            border-radius: 5px;
            margin: 1rem 0;
        }}
        
        /* ==========================================
           TABLE STYLES
           ========================================== */
        
        /* DataFrame Styling */
        .stDataFrame {{
            border-radius: 10px;
            overflow: hidden;
            box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
        }}
        
        /* ==========================================
           METRIC CARDS
           ========================================== */
        
        /* Metric Container */
        [data-testid="stMetric"] {{
            background-color: white;
            padding: 1.5rem;
            border-radius: 10px;
            border: 1px solid {cls.GRAY_300};
            box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
        }}
        
        /* ==========================================
           SCROLLBAR STYLING
           ========================================== */
        
        /* Custom Scrollbar */
        ::-webkit-scrollbar {{
            width: 10px;
            height: 10px;
        }}
        
        ::-webkit-scrollbar-track {{
            background: {cls.GRAY_100};
            border-radius: 5px;
        }}
        
        ::-webkit-scrollbar-thumb {{
            background: {cls.GRAY_300};
            border-radius: 5px;
        }}
        
        ::-webkit-scrollbar-thumb:hover {{
            background: {cls.GRAY_700};
        }}
        
        /* ==========================================
           ANIMATIONS
           ========================================== */
        
        @keyframes fadeIn {{
            from {{
                opacity: 0;
                transform: translateY(10px);
            }}
            to {{
                opacity: 1;
                transform: translateY(0);
            }}
        }}
        
        .fade-in {{
            animation: fadeIn 0.3s ease-in;
        }}
        
        /* ==========================================
           RESPONSIVE DESIGN
           ========================================== */
        
        @media (max-width: 768px) {{
            .main {{
                padding: 1rem;
            }}
            
            .stForm {{
                padding: 1rem;
            }}
        }}

        /* Erzwinge minimale Breiten - überschreibt Streamlit-Defaults */
        
        /* Erste Spalte (ID) auf 40px */
        [data-testid="stDataFrame"] [data-testid="column"]:nth-child(1) {{
            min-width: 20px  !important;
            max-width: 20px !important;
            width: 20px !important;
        }}
        
        /* Zweite Spalte (Checkbox) auf 40px */
        [data-testid="stDataFrame"] [data-testid="column"]:nth-child(2) {{
            min-width: 20px !important;
            max-width: 20px !important;
            width: 20px !important;
            text-align: center !important;
        }}
        
        /* Optional: Padding reduzieren für noch mehr Platz */
        [data-testid="stDataFrame"] th,
        [data-testid="stDataFrame"] td {{
            padding-left: 4px !important;
            padding-right: 4px !important;
        }}
        
        /* Optional: Text in schmalen Spalten zentrieren */
        [data-testid="stDataFrame"] [data-testid="column"]:nth-child(1) th,
        [data-testid="stDataFrame"] [data-testid="column"]:nth-child(1) td {{
            text-align: center !important;
        }}
        </style>
        """
        
        st.markdown(css, unsafe_allow_html=True)
    
    @classmethod
    def create_custom_container(
        cls,
        content: str,
        container_type: str = "info"
    ) -> None:
        """
        Erstellt styled Container.
        
        Args:
            content: HTML Content
            container_type: 'info', 'warning', 'error', 'success'
        """
        st.markdown(
            f'<div class="{container_type}-box">{content}</div>',
            unsafe_allow_html=True
        )