from contextlib import contextmanager
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import streamlit as st

# Base für Models
Base = declarative_base()

# Database URL (besser aus secrets laden)
def get_database_url():
    if hasattr(st, 'secrets') and 'database' in st.secrets:
        return st.secrets['database']['url']
    return "postgresql://crewai:secret123@db:5432/crewai" #"user:password@host:port/database"

# Engine und SessionLocal erstellen
@st.cache_resource
def init_db():
    """Initialisiert DB-Engine (wird nur einmal ausgeführt)"""
    engine = create_engine(get_database_url(), echo=False, pool_pre_ping=True)
    SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)
    return SessionLocal

# Context Manager für Sessions
@contextmanager
def get_db():
    """
    Context Manager für Datenbank-Sessions.
    Automatisches Commit bei Erfolg, Rollback bei Fehler, immer close().
    
    Verwendung:
        with get_db() as db:
            user = db.query(User).first()
    """
    SessionLocal = init_db()
    session = SessionLocal()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()