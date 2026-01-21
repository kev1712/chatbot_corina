"""
Logger Configuration Module
============================
Zentralisierte Logging-Konfiguration für die gesamte Anwendung.

Design Patterns:
- Singleton Pattern: Ein Logger pro Modul
- Factory Pattern: get_logger() erstellt konfigurierte Logger
- Separation of Concerns: Logging-Logik zentral

Best Practices:
- Strukturierte Logs (JSON-Format möglich)
- Verschiedene Log-Levels (DEBUG, INFO, WARNING, ERROR)
- Rotation für Produktions-Logs
- Docker-freundlich (stdout/stderr)
"""

import logging
import sys
from pathlib import Path
from typing import Optional


class LoggerConfig:
    """
    Logger Configuration Class.
    
    Zentralisiert Logging-Setup für konsistente Logs.
    Singleton-artig: Konfiguration wird nur einmal gesetzt.
    """
    
    # Class-Level Flag (Singleton Pattern)
    _configured = False
    
    # Default Settings
    DEFAULT_LEVEL = logging.INFO
    DEFAULT_FORMAT = (
        '%(asctime)s - '
        '%(name)s - '
        '%(levelname)s - '
        '%(message)s'
    )
    
    # Detailliertes Format für Development
    DETAILED_FORMAT = (
        '%(asctime)s - '
        '%(name)s - '
        '%(levelname)s - '
        '%(filename)s:%(lineno)d - '
        '%(funcName)s() - '
        '%(message)s'
    )
    
    @classmethod
    def configure(
        cls,
        level: int = DEFAULT_LEVEL,
        log_file: Optional[str] = None,
        detailed: bool = False
    ) -> None:
        """
        Konfiguriert Root Logger.
        
        Wird nur einmal aufgerufen (Idempotent).
        Alle nachfolgenden get_logger() Calls nutzen diese Config.
        
        Args:
            level: Logging Level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
            log_file: Optional - Pfad zu Log-Datei (None = nur Console)
            detailed: Wenn True, nutze detaillierten Format
            
        Example:
            >>> LoggerConfig.configure(level=logging.DEBUG, detailed=True)
            >>> logger = get_logger(__name__)
            >>> logger.debug("Debug message")
        """
        # Singleton Pattern: Nur einmal konfigurieren
        if cls._configured:
            return
        
        # Wähle Format
        log_format = cls.DETAILED_FORMAT if detailed else cls.DEFAULT_FORMAT
        
        # Erstelle Formatter
        formatter = logging.Formatter(
            fmt=log_format,
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        # Root Logger holen
        root_logger = logging.getLogger()
        root_logger.setLevel(level)
        
        # Entferne existierende Handlers (Clean Slate)
        root_logger.handlers.clear()
        
        # Console Handler (stdout für INFO+, stderr für WARNING+)
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(level)
        console_handler.setFormatter(formatter)
        root_logger.addHandler(console_handler)
        
        # Optional: File Handler
        if log_file:
            # Erstelle Log-Directory wenn nötig
            log_path = Path(log_file)
            log_path.parent.mkdir(parents=True, exist_ok=True)
            
            # File Handler mit Rotation (für Production)
            file_handler = logging.handlers.RotatingFileHandler(
                filename=log_file,
                maxBytes=10 * 1024 * 1024,  # 10 MB
                backupCount=5,  # 5 Backup-Files
                encoding='utf-8'
            )
            file_handler.setLevel(level)
            file_handler.setFormatter(formatter)
            root_logger.addHandler(file_handler)
        
        # Markiere als konfiguriert
        cls._configured = True
        
        # Log Start-Message
        root_logger.info("Logging configured successfully")


def get_logger(name: str) -> logging.Logger:
    """
    Factory Function: Erstellt konfigurierten Logger.
    
    Konvention: Verwende __name__ als Logger-Name für Module-Hierarchy.
    
    Args:
        name: Logger Name (typischerweise __name__)
        
    Returns:
        Konfigurierter Logger
        
    Example:
        >>> # In jedem Modul:
        >>> logger = get_logger(__name__)
        >>> logger.info("Module loaded")
        >>> logger.error("Something went wrong", exc_info=True)
    """
    # Stelle sicher dass Logger konfiguriert ist
    # (Falls configure() nie aufgerufen wurde, nutze Defaults)
    if not LoggerConfig._configured:
        LoggerConfig.configure()
    
    return logging.getLogger(name)


# Convenience Functions für Common Use-Cases
def configure_development_logging() -> None:
    """
    Konfiguriert Logging für Development.
    
    - DEBUG Level
    - Detailliertes Format
    - Nur Console Output
    """
    LoggerConfig.configure(
        level=logging.DEBUG,
        detailed=True
    )


def configure_production_logging(log_file: str = "logs/app.log") -> None:
    """
    Konfiguriert Logging für Production.
    
    - INFO Level
    - Standard Format
    - Console + File Output mit Rotation
    
    Args:
        log_file: Pfad zur Log-Datei
    """
    LoggerConfig.configure(
        level=logging.INFO,
        log_file=log_file,
        detailed=False
    )


def configure_docker_logging() -> None:
    """
    Konfiguriert Logging für Docker/Kubernetes.
    
    - INFO Level
    - Standard Format
    - Nur stdout (Docker fängt stdout ab)
    - Keine File-Logs (Volumes sollten verwendet werden)
    """
    LoggerConfig.configure(
        level=logging.INFO,
        detailed=False
        # Kein log_file - Docker captured stdout
    )