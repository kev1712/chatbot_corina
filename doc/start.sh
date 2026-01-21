#!/bin/bash
# 1. Führe Migrations aus
python run_migrations.py

# 2. Nur wenn Migrations erfolgreich waren:
if [ $? -eq 0 ]; then
  # 3. Starte Streamlit
  streamlit run app.py
else
  # 4. Bei Fehler: Abbruch
  exit 1
fi