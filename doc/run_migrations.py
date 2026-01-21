#!/usr/bin/env python3
"""
run_migrations.py - Führt DB-Migrations automatisch beim Start aus
"""
import os
import sys
from alembic.config import Config
from alembic import command
from sqlalchemy import create_engine, text

def wait_for_db(database_url: str, max_retries: int = 30):
    """Wartet bis DB erreichbar ist"""
    import time
    
    print("🔍 Warte auf PostgreSQL...")
    engine = create_engine(database_url)
    
    for i in range(max_retries):
        try:
            with engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            print("✅ PostgreSQL ist bereit!")
            return True
        except Exception as e:
            if i < max_retries - 1:
                print(f"⏳ Warte auf DB... ({i+1}/{max_retries})")
                time.sleep(1)
            else:
                print(f"❌ DB nicht erreichbar: {e}")
                return False
    return False

def run_migrations():
    """Führt Alembic Migrations aus"""
    database_url = os.getenv(
        'DATABASE_URL', 
        'postgresql://crewai:secret123@db:5432/crewai'
    )
    
    # Warte auf DB
    if not wait_for_db(database_url):
        print("❌ Migration abgebrochen - DB nicht erreichbar")
        sys.exit(1)
    
    # Führe Migrations aus
    print("🔄 Führe Database Migrations aus...")
    
    try:
        alembic_cfg = Config("alembic.ini")
        alembic_cfg.set_main_option('sqlalchemy.url', database_url)
        
        # Upgrade zur neuesten Version
        command.upgrade(alembic_cfg, "head")
        
        print("✅ Migrations erfolgreich abgeschlossen!")
        return True
        
    except Exception as e:
        print(f"❌ Migration fehlgeschlagen: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = run_migrations()
    sys.exit(0 if success else 1)