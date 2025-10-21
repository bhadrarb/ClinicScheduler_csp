# csp_solver.py

# ====================================================================
# Data Models (The CSP Variables and Resources)
# ====================================================================

class Doctor:
    """Represents a doctor resource for the scheduler."""
    def __init__(self, doctor_id, specialization, max_patients_per_slot, available_slots):
        self.doctor_id = doctor_id
        self.specialization = specialization
        self.max_patients_per_slot = max_patients_per_slot 
        self.available_slots = available_slots 
        self.schedule = {slot: [] for slot in available_slots}

    def __repr__(self):
        return f"Doctor(ID: {self.doctor_id}, Specialty: {self.specialization})"

class Patient:
    """Represents a patient, which is a Variable in the CSP."""
    def __init__(self, patient_id, required_specialist, priority, duration=30):
        self.patient_id = patient_id
        self.required_specialist = required_specialist
        self.priority = priority 
        self.assignment = None 
        self.duration = duration

    def __repr__(self):
        return f"Patient(ID: {self.patient_id}, Needs: {self.required_specialist}, Priority: {self.priority})"


# ====================================================================
# Constraint Checking Functions
# ====================================================================

def check_specialist(patient, doctor):
    return patient.required_specialist == doctor.specialization

def check_capacity(doctor, time_slot):
    current_count = len(doctor.schedule.get(time_slot, []))
    return current_count < doctor.max_patients_per_slot

def is_assignment_valid(patient, doctor, time_slot):
    if not check_specialist(patient, doctor):
        return False
    if not check_capacity(doctor, time_slot):
        return False
    return True

# ====================================================================
# CSP Backtracking Solver
# ====================================================================

def make_assignment(patient, doctor, time_slot):
    patient.assignment = (doctor.doctor_id, time_slot)
    doctor.schedule[time_slot].append(patient.patient_id)

def undo_assignment(patient, doctor, time_slot):
    patient.assignment = None
    doctor.schedule[time_slot].remove(patient.patient_id)

def backtrack_solver(patients, doctors, patient_index=0):
    """The recursive CSP backtracking function (The AI Engine)."""
    if patient_index == len(patients):
        return True

    current_patient = patients[patient_index]

    for doctor in doctors.values():
        for time_slot in doctor.available_slots:
            
            if is_assignment_valid(current_patient, doctor, time_slot):
                
                make_assignment(current_patient, doctor, time_slot)
                
                if backtrack_solver(patients, doctors, patient_index + 1):
                    return True
                
                undo_assignment(current_patient, doctor, time_slot)

    return False