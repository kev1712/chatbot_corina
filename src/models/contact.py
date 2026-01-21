# Am Ende der Datei, nach der Contact Klasse:

# Relationship zu Appointments (wird von appointment.py erstellt)
# Hier nur als Referenz dokumentiert:
# Contact.appointments = relationship(
#     "Appointment",
#     back_populates="contact",
#     cascade="all, delete-orphan",
#     lazy="dynamic"
# )