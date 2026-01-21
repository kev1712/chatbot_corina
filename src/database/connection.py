"""
Database Connection Module
===========================
Verwaltet Datenbank-Verbindungen mit Connection Pooling.

Design Patterns:
- Singleton Pattern: Eine Engine pro Application
- Factory Pattern: get_engine() für Engine-Erstellung
- Context Manager: Session Management

Best Practices:
- Connection Pooling für Performance
- Health Checks (pool_pre_ping)
- Umgebungsvariablen für Credentials
- Graceful Shutdown
"""

import os
from typing import Optional
from contextlib import contextmanager

from sqlalchemy import create_engine, event
from sqlalchemy.engine import Engine
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import QueuePool

from ..utils.logger import get_logger

# Logger für dieses Modul
logger = get_logger(__name__)


class DatabaseConfig:
    """
    Database Configuration.
    
    Lädt Konfiguration aus Umgebungsvariablen.
    Fallback auf Defaults für Development.
    
    Environment Variables:
        DATABASE_URL: Komplette Connection String
        DB_HOST: Database Host
        DB_PORT: Database Port
        DB_NAME: Database Name
        DB_USER: Username
        DB_PASSWORD: Password
    """
    
    @staticmethod
    def get_database_url() -> str:
        """
        Erstellt Database URL aus Environment oder Defaults.
        
        Priorität:
        1. DATABASE_URL (komplette URL)
        2. Einzelne Komponenten (DB_HOST, DB_PORT, etc.)
        3. SQLite Fallback für Development
        
        Returns:
            SQLAlchemy Database URL
            
        Example URLs:
            PostgreSQL: postgresql://user:pass@localhost:5432/dbname
            MySQL: mysql+pymysql://user:pass@localhost:3306/dbname
            SQLite: sqlite:///path/to/database.db
        """
        # Option 1: Komplette URL aus ENV
        database_url = os.getenv('DATABASE_URL')
        if database_url:
            logger.info(f"Using DATABASE_URL from environment")
            return database_url
        
        # Option 2: Komponenten aus ENV
        db_host = os.getenv('DB_HOST', 'db')
        db_port = os.getenv('DB_PORT', '5432')
        db_name = os.getenv('DB_NAME', 'crewai')
        db_user = os.getenv('DB_USER', 'crewai')
        db_password = os.getenv('DB_PASSWORD', 'secret123')
        
        logger.info('ENVIRONMENTENVIRONMENTENVIRONMENT: {}'.format(os.getenv('ENVIRONMENT')))
        logger.info('db_host {}'.format(db_host))
        # Für Production: PostgreSQL
        # if os.getenv('ENVIRONMENT') == 'development':
        database_url = (
            f"postgresql://{db_user}:{db_password}"
            f"@{db_host}:{db_port}/{db_name}"
        )
        logger.info(f"Using PostgreSQL at {db_host}:{db_port}/{db_name}")
        return database_url
        
        # Option 3: SQLite Fallback für Development
        # sqlite_path = os.getenv('SQLITE_PATH', 'data/contacts.db')
        # database_url = f"sqlite:///{sqlite_path}"
        # logger.warning(
        #     f"No DATABASE_URL found, using SQLite: {sqlite_path}"
        # )
        return database_url


class DatabaseConnection:
    """
    Database Connection Manager (Singleton Pattern).
    
    Verwaltet SQLAlchemy Engine und Session Factory.
    Nur eine Engine-Instanz pro Application.
    
    Attributes:
        _engine: SQLAlchemy Engine (Singleton)
        _session_factory: Session Factory
    """
    
    # Class-Level Singleton
    _engine: Optional[Engine] = None
    _session_factory: Optional[sessionmaker] = None
    
    @classmethod
    def initialize(cls, database_url: Optional[str] = None) -> None:
        """
        Initialisiert Database Connection.
        
        Sollte einmal beim App-Start aufgerufen werden.
        Idempotent: Mehrfache Aufrufe sind safe.
        
        Args:
            database_url: Optional - Database URL
                         (Falls None, wird aus Config geladen)
        """
        # Singleton: Nur einmal initialisieren
        if cls._engine is not None:
            logger.debug("Database already initialized")
            return
        
        # Hole URL
        if database_url is None:
            database_url = DatabaseConfig.get_database_url()
        
        logger.info("Initializing database connection...")
        
        # Engine-Konfiguration
        engine_config = {
            'echo': False,  # SQL-Logging (True für Debug)
            'pool_pre_ping': True,  # Health-Check vor Verwendung
            'pool_recycle': 3600,  # Recycle Connections nach 1h
        }
        
        # Spezielle Config für PostgreSQL
        if database_url.startswith('postgresql'):
            engine_config.update({
                'poolclass': QueuePool,
                'pool_size': 5,  # Normale Connections
                'max_overflow': 10,  # Extra bei Bedarf
                'pool_timeout': 30,  # Timeout in Sekunden
            })
        
        # Erstelle Engine
        cls._engine = create_engine(database_url, **engine_config)
        
        # Session Factory
        cls._session_factory = sessionmaker(
            autocommit=False,
            autoflush=False,
            bind=cls._engine
        )
        
        # Event Listeners (für Logging/Debugging)
        cls._setup_event_listeners()
        
        logger.info("Database connection initialized successfully")
    
    @classmethod
    def _setup_event_listeners(cls) -> None:
        """
        Setup SQLAlchemy Event Listeners.
        
        Für Monitoring und Debugging:
        - Connection Pool Events
        - Query Events (optional)
        """
        if cls._engine is None:
            return
        
        # Log Connection Pool Events
        @event.listens_for(cls._engine, "connect")
        def receive_connect(dbapi_conn, connection_record):
            logger.debug("Database connection established")
        
        @event.listens_for(cls._engine, "close")
        def receive_close(dbapi_conn, connection_record):
            logger.debug("Database connection closed")
    
    @classmethod
    def get_engine(cls) -> Engine:
        """
        Holt SQLAlchemy Engine (Singleton).
        
        Lazy Initialization: Initialisiert automatisch wenn nötig.
        
        Returns:
            SQLAlchemy Engine
            
        Raises:
            RuntimeError: Wenn Engine nicht erstellt werden kann
        """
        if cls._engine is None:
            cls.initialize()
        
        if cls._engine is None:
            raise RuntimeError("Database engine could not be initialized")
        
        return cls._engine
    
    @classmethod
    def get_session(cls) -> Session:
        """
        Erstellt neue Database Session.
        
        WICHTIG: Session muss manuell geschlossen werden!
        Besser: Verwende get_session_context() Context Manager.
        
        Returns:
            SQLAlchemy Session
            
        Example:
            >>> session = DatabaseConnection.get_session()
            >>> try:
            ...     # Arbeite mit session
            ...     session.commit()
            ... finally:
            ...     session.close()
        """
        if cls._session_factory is None:
            cls.initialize()
        
        if cls._session_factory is None:
            raise RuntimeError("Session factory not initialized")
        
        return cls._session_factory()
    
    @classmethod
    @contextmanager
    def get_session_context(cls):
        """
        Context Manager für Database Session (Empfohlen!).
        
        Automatisches Commit/Rollback/Close.
        Unit of Work Pattern.
        
        Yields:
            SQLAlchemy Session
            
        Example:
            >>> with DatabaseConnection.get_session_context() as session:
            ...     user = User(name="Max")
            ...     session.add(user)
            ...     # Automatisches Commit beim Exit
        """
        session = cls.get_session()
        try:
            yield session
            session.commit()
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()
    
    @classmethod
    def dispose(cls) -> None:
        """
        Schließt alle Database Connections.
        
        Sollte beim Application Shutdown aufgerufen werden.
        Graceful Shutdown Pattern.
        """
        if cls._engine is not None:
            logger.info("Disposing database connection pool...")
            cls._engine.dispose()
            cls._engine = None
            cls._session_factory = None
            logger.info("Database connection pool disposed")


# Convenience Function
def get_db() -> Session:
    """
    Shortcut: Holt Database Session.
    
    Wrapper für DatabaseConnection.get_session_context().
    Macht Code kürzer und lesbarer.
    
    Returns:
        Context Manager für Session
        
    Example:
        >>> with get_db() as db:
        ...     contacts = db.query(Contact).all()
    """
    return DatabaseConnection.get_session_context()