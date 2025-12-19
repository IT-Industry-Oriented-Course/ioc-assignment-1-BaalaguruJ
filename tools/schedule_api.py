def find_available_slots(department: str):
    """
    Mock available slot list.
    """
    return "2025-10-10T10:00"  # dummy slot

def book_appointment(patient_id: str, department: str, slot: str):
    """
    Mock booking confirmation.
    """
    return {
        "appointment_id": "APT" + patient_id.upper(),
        "department": department,
        "slot": slot,
        "status": "CONFIRMED"
    }
