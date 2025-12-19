import json
from tools.patient_api import search_patient
from tools.insurance_api import check_insurance_eligibility
from tools.schedule_api import find_available_slots, book_appointment
from config import DRY_RUN

def log_action(data):
    with open("logs/audit.log", "a") as f:
        f.write(json.dumps(data) + "\n")

def run_agent(user_input):
    text = user_input.lower()

    # Scope check (VERY IMPORTANT)
    if not any(word in text for word in ["schedule", "appointment", "insurance"]):
        return {
            "status": "refused",
            "reason": "Outside clinical workflow"
        }

    # Step 1: Identify patient (mock)
    patient = search_patient("Ravi Kumar")

    # Step 2: Insurance-only workflow
    if "insurance" in text and "schedule" not in text and "appointment" not in text:
        insurance = check_insurance_eligibility(patient["patient_id"])
        log_action(insurance)
        return insurance

    # Step 3: Appointment workflow
    department = "Cardiology"
    slots = find_available_slots(department)

    insurance = None
    if "insurance" in text:
        insurance = check_insurance_eligibility(patient["patient_id"])

    if DRY_RUN:
        result = {
            "status": "dry_run",
            "patient": patient,
            "insurance": insurance,
            "slot": slots[0]
        }
    else:
        appointment = book_appointment(
            patient["patient_id"],
            department,
            slots[0]
        )
        result = {
            "patient": patient,
            "insurance": insurance,
            "appointment": appointment
        }

    log_action(result)
    return result
