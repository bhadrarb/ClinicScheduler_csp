# app.py

import sqlite3
from tkinter import Tk, Label, Button, ttk, Toplevel, messagebox
from data_manager import (
    setup_database, initialize_doctors, load_doctors, load_patients, 
    get_available_specialists, save_new_patient
)
from csp_solver import backtrack_solver

# ====================================================================
# Tkinter GUI (Frontend)
# ====================================================================

def save_patient_data(input_window, combo_spec, entry_priority):
    """Retrieves, validates, and saves a new patient using data_manager."""
    required_specialist = combo_spec.get().strip()
    priority_str = entry_priority.get().strip()

    if required_specialist == "--- Select Specialist ---" or not required_specialist:
        messagebox.showerror("Input Error", "Please select a specialist from the dropdown.")
        return
    
    if not priority_str.isdigit() or not (1 <= int(priority_str) <= 5):
        messagebox.showerror("Input Error", "Please enter a Priority number between 1 and 5.")
        return

    priority = int(priority_str)
    
    try:
        save_new_patient(required_specialist, priority)
        messagebox.showinfo("Success 🎉", f"Patient requiring '{required_specialist}' (Prio: {priority}) added successfully.")
        input_window.destroy()
        
    except sqlite3.Error as e:
        messagebox.showerror("DB Error", f"Database error: {e}")

def open_patient_input(main_root):
    """Opens a new Toplevel window for patient data input."""
    input_window = Toplevel(main_root)
    input_window.title("➕ Add New Patient")
    input_window.grab_set() 
    
    specialists = ["--- Select Specialist ---"] + get_available_specialists()
    
    frame = ttk.Frame(input_window, padding="15")
    frame.grid(row=0, column=0)
    
    # ... (Rest of the open_patient_input layout is the same) ...
    ttk.Label(frame, text="New Patient Intake", font=('Arial', 12, 'bold')).grid(row=0, column=0, columnspan=2, pady=(0, 15))

    ttk.Label(frame, text="Required Specialist:", padding="5").grid(row=1, column=0, padx=5, pady=5, sticky="w")
    
    combo_spec = ttk.Combobox(frame, values=specialists, state="readonly", width=27)
    combo_spec.set(specialists[0])
    combo_spec.grid(row=1, column=1, padx=5, pady=5)
    
    ttk.Label(frame, text="Priority (1=Low, 5=High):", padding="5").grid(row=2, column=0, padx=5, pady=5, sticky="w")
    entry_priority = ttk.Entry(frame, width=30)
    entry_priority.grid(row=2, column=1, padx=5, pady=5)
    
    style = ttk.Style()
    style.configure('Accent.TButton', foreground='white', background='#0078D4', font=('Arial', 10, 'bold'))
    style.map('Accent.TButton', background=[('active', '#005bb5')])
    
    ttk.Button(frame, text="SAVE PATIENT", style='Accent.TButton',
               command=lambda: save_patient_data(input_window, combo_spec, entry_priority)).grid(row=3, column=0, columnspan=2, pady=15)


def display_schedule_gui(doctors_map):
    """Creates a simple Toplevel window to display the final schedule."""
    # ... (This function is unchanged from the previous code block) ...
    result_window = Toplevel()
    result_window.title("✅ Generated Clinic Schedule")
    result_window.grab_set()

    main_frame = ttk.Frame(result_window, padding="15")
    main_frame.grid(row=0, column=0, sticky="nsew")

    ttk.Label(main_frame, text="OPTIMIZED APPOINTMENT SCHEDULE", font=('Arial', 14, 'bold', 'underline')).grid(row=0, column=0, columnspan=4, pady=10)

    # Treeview (Table)
    columns = ('Doctor ID', 'Specialty', 'Time Slot', 'Patient IDs')
    tree = ttk.Treeview(main_frame, columns=columns, show='headings', height=10)

    for col in columns:
        tree.heading(col, text=col)
        tree.column(col, anchor='center', width=120)
        
    tree.grid(row=1, column=0, columnspan=4, pady=10)

    # Populate the Treeview
    if doctors_map:
        all_slots = sorted(list(doctors_map[list(doctors_map.keys())[0]].available_slots))
    else:
        all_slots = []
    
    for doctor_id, doctor in doctors_map.items():
        for slot in all_slots:
            patient_ids = doctor.schedule.get(slot, [])
            if patient_ids:
                tree.insert('', 'end', 
                    values=(
                        doctor_id, 
                        doctor.specialization, 
                        slot, 
                        ", ".join(map(str, patient_ids))
                    )
                )

    ttk.Button(main_frame, text="CLOSE WINDOW", command=result_window.destroy, style='Accent.TButton').grid(row=2, column=0, columnspan=4, pady=15)


def run_scheduler_and_display(main_root):
    """Loads data, runs the CSP solver, and displays the result or failure popup."""
    
    # 1. Load Data from data_manager
    doctors_map = load_doctors()
    patients_list = load_patients()

    if not patients_list:
        messagebox.showinfo("Scheduler Status", "The patient queue is empty. Please add patients first.")
        return

    # 2. Run Solver (The AI Magic from csp_solver)
    is_scheduled = backtrack_solver(patients_list, doctors_map)

    # 3. Display Result (Robust Error Handling)
    if is_scheduled:
        messagebox.showinfo("Success 🎉", "All patients were successfully scheduled! The optimized schedule will now display.")
        display_schedule_gui(doctors_map)
    else:
        unassigned_patients = [p.patient_id for p in patients_list if p.assignment is None]
        messagebox.showerror(
            "Scheduling Failure ⚠️", 
            f"Could not find a complete schedule. {len(unassigned_patients)} patient(s) remain unassigned.\n\n"
            f"Unassigned Patient IDs: {unassigned_patients}\n\n"
            f"HINT: Increase doctor capacity or check for specialty mismatch."
        )


def main_app_window():
    """The main interface of the scheduler application."""
    main_root = Tk()
    main_root.title("Clinic Appointment Scheduler (AI/CSP)")
    
    frame = ttk.Frame(main_root, padding="20")
    frame.grid(row=0, column=0)

    # Header
    ttk.Label(frame, text="CLINIC SCHEDULER: CSP ENGINE", font=('Arial', 18, 'bold'), anchor="center").grid(row=0, column=0, columnspan=2, pady=(10, 25))
    
    # Button 1: Add Patient
    ttk.Button(frame, text="1. 📝 Add New Patient Appointment", 
               command=lambda: open_patient_input(main_root), width=35).grid(row=1, column=0, columnspan=2, pady=10)
    
    # Button 2: Run CSP Scheduler
    ttk.Button(frame, text="2. ▶️ RUN SCHEDULER & VIEW RESULTS (AI)", 
               command=lambda: run_scheduler_and_display(main_root), width=35).grid(row=2, column=0, columnspan=2, pady=15)
    
    # Button 3: Exit
    ttk.Button(frame, text="3. 🚪 Exit Application", command=main_root.destroy, width=35).grid(row=3, column=0, columnspan=2, pady=15)

    main_root.mainloop()


# ====================================================================
# Main Execution Block
# ====================================================================

if __name__ == '__main__':
    # Initialize the database and doctors before running the app
    setup_database()
    initialize_doctors()
    print("Database setup complete and Doctors initialized. Starting GUI...")
    
    main_app_window()