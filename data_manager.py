# data_manager.py

import sqlite3
from csp_solver import Doctor, Patient # Import models from AI file

DB_NAME = 'clinic_schedule.db'

# ====================================================================
# Database Setup and Initialization
# ====================================================================

def setup_database():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS Doctors (
            doctor_id INTEGER PRIMARY KEY,
            specialization TEXT NOT NULL,
            max_patients_per_slot INTEGER NOT NULL
        );
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS Patients (
            patient_id INTEGER PRIMARY KEY AUTOINCREMENT,
            required_specialist TEXT NOT NULL,
            priority INTEGER NOT NULL
        );
    """)
    conn.commit()
    conn.close()

def initialize_doctors():
    """Inserts essential doctor data if not already present."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    doctors_data = [
        (101, 'General Practice', 3), 
        (102, 'Cardiology', 1),
        (103, 'Pediatrics', 2)
    ]
    cursor.executemany("""
        INSERT OR IGNORE INTO Doctors (doctor_id, specialization, max_patients_per_slot) 
        VALUES (?, ?, ?);
    """, doctors_data)
    conn.commit()
    conn.close()

# ====================================================================
# Data Loading and Saving
# ====================================================================

def load_doctors():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT doctor_id, specialization, max_patients_per_slot FROM Doctors")
    doctors_data = cursor.fetchall()
    conn.close()
    
    doctors = {}
    all_slots = ['9:00', '9:30', '10:00', '10:30', '11:00', '11:30'] 
    
    for doc_id, spec, max_p in doctors_data:
        doctors[doc_id] = Doctor(doc_id, spec, max_p, all_slots.copy())
    return doctors

def load_patients():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT patient_id, required_specialist, priority FROM Patients")
    patients_data = cursor.fetchall()
    conn.close()
    
    patients = {}
    for p_id, req_spec, prio in patients_data:
        patients[p_id] = Patient(p_id, req_spec, prio)
    
    # Priority Heuristic applied here
    sorted_patients = sorted(
        list(patients.values()), 
        key=lambda p: p.priority, 
        reverse=True
    )
    return sorted_patients

def get_available_specialists():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT DISTINCT specialization FROM Doctors")
    specialists = [row[0] for row in cursor.fetchall()]
    conn.close()
    return specialists

def save_new_patient(required_specialist, priority):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO Patients (required_specialist, priority) 
        VALUES (?, ?);
    """, (required_specialist, priority))
    conn.commit()
    conn.close()