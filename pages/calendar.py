import streamlit as st
import pandas as pd
from datetime import datetime, date, time, timedelta

def get_all_appointments():
    """Fetches all appointments from DB"""
    query = """
        SELECT 
            c.name,
            c.phone,
            a.appointment_time,
            a.status,
            a.notes,
            a.created_at
        FROM appointments a
        JOIN customers c ON a.customer_id = c.id
        ORDER BY a.appointment_time
    """
    with get_db_connection() as conn:
        result_df = pd.read_sql(query, conn)
    return result_df

def get_week_calendar():
    """Generates week calendar from DB data"""
    current_date = datetime.now()
    week_start = current_date - timedelta(days=current_date.weekday())
    week_end = week_start + timedelta(days=4)
    
    query = text("""
        SELECT 
            c.name,
            a.appointment_time
        FROM appointments a
        JOIN customers c ON a.customer_id = c.id
        WHERE a.appointment_time::date BETWEEN :start_date AND :end_date
        AND a.status = 'booked'
        ORDER BY a.appointment_time
    """)
    
    with get_db_connection() as conn:
        result_df = pd.read_sql(query, conn, params={
            "start_date": week_start.date(),
            "end_date": week_end.date()
        })
    
    return result_df

def get_statistics():
    """Shows statistics from DB"""
    with get_db_connection() as conn:
        result = conn.execute(text("""
            SELECT 
                COUNT(DISTINCT c.id) as total_customers,
                COUNT(a.id) as total_appointments,
                COUNT(CASE WHEN a.status = 'booked' THEN 1 END) as booked_appointments,
                COUNT(CASE WHEN a.appointment_time > NOW() THEN 1 END) as upcoming_appointments
            FROM customers c
            LEFT JOIN appointments a ON c.id = a.customer_id
        """))
        stats_row = result.fetchone()
    
    return {
        "total_customers": stats_row[0],
        "total_appointments": stats_row[1],
        "booked_appointments": stats_row[2],
        "upcoming_appointments": stats_row[3]
    }

def generate_time_slots(start_hour, end_hour, interval_minutes=30):
    slots = []
    for hour in range(start_hour, end_hour + 1):
        for minute in range(0, 60, interval_minutes):
            if hour == end_hour and minute > 0:
                break
            slots.append(time(hour, minute).strftime('%H:%M'))
    return slots

def datetime_picker(label, default_datetime=None, key=None):
    """
    DateTime Picker mit Datum + Uhrzeit
    
    Returns:
        datetime object oder None
    """
    if default_datetime is None:
        default_datetime = datetime.now()
    
    col1, col2, col3 = st.columns(3)

    with col1:
            # Kontakt auswählen
            # with get_db() as db:
            #     contacts = db.query(Contact).all()
            #     contact_names = [c.name for c in contacts]
            
            selected_contact = st.selectbox(
                "Kontakt",
                ["Meine Kontakte"]
                # contact_names if contact_names else ["Keine Kontakte"],
                # disabled=not contact_names
            )
    
    with col2:
        selected_date = st.date_input(
            f"📅 {label} - Datum",
            value=default_datetime.date(),
            key=f"{key}_date" if key else None,
            min_value=date.today(),
            max_value=date.today() + timedelta(days=365)
        )
    
    with col3:
        # selected_time = st.time_input(
        #     f"🕐 {label} - Uhrzeit",
        #     value=time(11, 7),
        #     key=f"{key}_time" if key else None
        # )
        # Generiere Slots
        time_slots = generate_time_slots(11, 19, 15)

        # Selectbox
        selected_time_str = st.selectbox(
            f"🕐 {label} - Uhrzeit (11-19 Uhr, 15-min Slots)",
            options=time_slots,
            index=0
        )

        # Konvertiere zu time object
        selected_time = time.fromisoformat(selected_time_str)

        # st.write(f"Gewählt: {selected_time}")
    
    if selected_date and selected_time:
        return datetime.combine(selected_date, selected_time)
    
    return None

# ✅ Verwendung
st.title("Termin buchen")

# st.title("📇 Kontakte & Termine")

st.subheader("➕ Neuer Termin")

with st.form("add_appointment", clear_on_submit=True):

    appointment = datetime_picker(
        "Termin",
        default_datetime=datetime.now(),
        key="appointment"
    )

    notes = st.text_area("Notizen", placeholder="Optional...")
    
    submitted = st.form_submit_button("📅 Termin erstellen", type="primary")

if appointment:
    st.success(f"Termin: {appointment.strftime('%d.%m.%Y um %H:%M Uhr')}")







# ==================== TABS ====================
calendar_tab, appointments_tab, messages_tab = st.tabs([
    "📅 Wochenkalender", 
    "📋 Alle Termine", 
    "📊 Nachrichtenlog"
])

with calendar_tab:
    st.header("Wochenkalender (Mo–Fr)")
    
    if st.button("🔄 Aktualisieren"):
        st.rerun()
    
    try:
        week_data = get_week_calendar()
        
        if not week_data.empty:
            # Create pivot table for week view
            week_data['weekday'] = pd.to_datetime(
                week_data['appointment_time']
            ).dt.strftime('%A')
            week_data['time_slot'] = pd.to_datetime(
                week_data['appointment_time']
            ).dt.strftime('%H:%M')
            
            calendar_pivot = week_data.pivot_table(
                index='time_slot',
                columns='weekday',
                values='name',
                aggfunc='first',
                fill_value='-'
            )
            
            st.dataframe(calendar_pivot, use_container_width=True)
        else:
            st.info("📭 Noch keine Termine diese Woche – starte eine Terminrunde!")
    except Exception as error:
        st.error(f"Fehler beim Laden des Kalenders: {error}")

with appointments_tab:
    st.header("Alle Termine")
    
    try:
        all_appointments = get_all_appointments()
        
        if not all_appointments.empty:
            # Format dates
            all_appointments['appointment_time'] = pd.to_datetime(
                all_appointments['appointment_time']
            ).dt.strftime('%d.%m.%Y %H:%M')
            all_appointments['created_at'] = pd.to_datetime(
                all_appointments['created_at']
            ).dt.strftime('%d.%m.%Y %H:%M')
            
            # Filter by status
            selected_statuses = st.multiselect(
                "Status filtern:",
                options=['booked', 'cancelled', 'completed'],
                default=['booked']
            )
            
            filtered_appointments = all_appointments[
                all_appointments['status'].isin(selected_statuses)
            ]
            
            st.dataframe(
                filtered_appointments,
                use_container_width=True,
                hide_index=True,
                column_config={
                    "name": "Kunde",
                    "phone": "Telefon",
                    "appointment_time": "Termin",
                    "status": "Status",
                    "notes": "Notizen",
                    "created_at": "Erstellt am"
                }
            )
            
            # Download as CSV
            csv_export = filtered_appointments.to_csv(index=False).encode('utf-8')
            st.download_button(
                "📥 Als CSV herunterladen",
                csv_export,
                "termine.csv",
                "text/csv"
            )
        else:
            st.info("📭 Noch keine Termine vorhanden – starte die Planung!")
    except Exception as error:
        st.error(f"Fehler beim Laden der Termine: {error}")

with messages_tab:
    st.header("WhatsApp Nachrichtenlog")
    
    try:
        messages_query = """
            SELECT 
                c.name,
                m.direction,
                m.message,
                m.sent_at
            FROM message_logs m
            JOIN customers c ON m.customer_id = c.id
            ORDER BY m.sent_at DESC
            LIMIT 100
        """
        
        with get_db_connection() as conn:
            message_history = pd.read_sql(messages_query, conn)
        
        if not message_history.empty:
            message_history['sent_at'] = pd.to_datetime(
                message_history['sent_at']
            ).dt.strftime('%d.%m.%Y %H:%M:%S')
            
            st.dataframe(
                message_history,
                use_container_width=True,
                hide_index=True,
                column_config={
                    "name": "Kunde",
                    "direction": "Richtung",
                    "message": "Nachricht",
                    "sent_at": "Zeitpunkt"
                }
            )
        else:
            st.info("📭 Noch keine Nachrichten geloggt")
    except Exception as error:
        st.error(f"Fehler beim Laden der Nachrichten: {error}")

# ==================== FOOTER ====================
st.markdown("---")
footer_col1, footer_col2, footer_col3 = st.columns(3)
with footer_col1:
    st.markdown("**Stack:** OpenAI • Twilio • PostgreSQL")
with footer_col2:
    st.markdown("**Framework:** Streamlit • CrewAI")
with footer_col3:
    st.markdown("**Version:** 2025 Pro Edition")

st.markdown(
    "<p style='text-align: center; color: grey;'>"
    "© 2025 – Der beste WhatsApp-Terminplaner mit PostgreSQL Backend"
    "</p>", 
    unsafe_allow_html=True
)