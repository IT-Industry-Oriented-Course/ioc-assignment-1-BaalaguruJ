from langchain.tools import Tool
import json
from .patient_api import search_patient
from .insurance_api import check_insurance_eligibility
from .schedule_api import find_available_slots, book_appointment

def search_patient_fn(input_str: str) -> str:
    data = json.loads(input_str)
    result = search_patient(data["name"])
    return json.dumps(result)

def check_insurance_fn(input_str: str) -> str:
    data = json.loads(input_str)
    result = check_insurance_eligibility(data["patient_id"])
    return json.dumps(result)

def find_slots_fn(input_str: str) -> str:
    data = json.loads(input_str)
    result = find_available_slots(data["department"])
    return json.dumps({"slot": result})

def book_appointment_fn(input_str: str) -> str:
    data = json.loads(input_str)
    result = book_appointment(data["patient_id"], data["department"], data["slot"])
    return json.dumps(result)


search_patient_tool = Tool(
    name="search_patient",
    func=search_patient_fn,
    description="Find patient details using the patient's name."
)

check_insurance_tool = Tool(
    name="check_insurance",
    func=check_insurance_fn,
    description="Check whether a patient has valid insurance."
)

find_slots_tool = Tool(
    name="find_slots",
    func=find_slots_fn,
    description="Find available appointment slots for a medical specialty."
)

book_appointment_tool = Tool(
    name="book_appointment",
    func=book_appointment_fn,
    description="Book an appointment for a patient."
)
