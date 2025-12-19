import json
import re
import os
from dotenv import load_dotenv
from logger import log_action

# Deterministic tools

from tools.patient_api import search_patient
from tools.insurance_api import check_insurance_eligibility
from tools.schedule_api import find_available_slots, book_appointment

# Optional LangChain / LLM integration
try:
    from langchain.tools import Tool
    from langchain_google_genai import ChatGoogleGenerativeAI
    from langchain.agents import initialize_agent, AgentType
    USE_LLM = True
except ImportError:
    USE_LLM = False

load_dotenv()
API_KEY = os.getenv("GOOGLE_API_KEY")  # optional for Gemini


# ----------------------------
# Helper functions
# ----------------------------
def extract_patient_name(text: str):
    match = re.search(r"(patient|for)\s+([A-Za-z ]+)", text, re.IGNORECASE)
    if match:
        return match.group(2).strip()
    return None


def extract_intent(user_input: str):
    text = user_input.lower()
    return {
        "schedule": any(k in text for k in ["schedule", "book", "appointment"]),
        "insurance": any(k in text for k in ["insurance", "eligibility"]),
        "department": "cardiology" in text  # POC scope
    }


def refuse(reason: str):
    result = {"status": "refused", "reason": reason}
    log_action("REFUSE", result)
    return result


# ----------------------------
# LangChain tool wrappers
# ----------------------------
if USE_LLM:
    def search_patient_fn(input_str: str) -> str:
        data = json.loads(input_str)
        return json.dumps(search_patient(data["name"]))

    def check_insurance_fn(input_str: str) -> str:
        data = json.loads(input_str)
        return json.dumps(check_insurance_eligibility(data["patient_id"]))

    def find_slots_fn(input_str: str) -> str:
        data = json.loads(input_str)
        slot = find_available_slots(data["department"])
        return json.dumps({"slot": slot})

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


# ----------------------------
# Main workflow
# ----------------------------
def main():
    if USE_LLM and API_KEY:
        # Initialize LLM
        llm = ChatGoogleGenerativeAI(
            model="gemini-2.5-flash",
            temperature=0,
            api_key=API_KEY
        )
        agent = initialize_agent(
            tools=[search_patient_tool, check_insurance_tool, find_slots_tool, book_appointment_tool],
            llm=llm,
            agent=AgentType.ZERO_SHOT_REACT_DESCRIPTION,
            verbose=True
        )
        print("🏥 Clinical Workflow Agent (type q to quit)")
        while True:
            user_input = input("\nClinician : ").strip()
            if user_input.lower() == "q":
                break
            if not user_input:
                print(json.dumps(refuse("Empty input"), indent=2))
                continue
            try:
                response = agent.run(user_input)
                print("\nSystem Output:", response)
            except Exception as e:
                print(json.dumps(refuse(str(e)), indent=2))
    else:
        # Deterministic fallback
        user_input = input("Enter clinician request: ").strip()
        if not user_input:
            print(json.dumps(refuse("Empty input"), indent=2))
            return

        intent = extract_intent(user_input)
        patient_name = extract_patient_name(user_input)

        if not intent["schedule"] and not intent["insurance"]:
            print(json.dumps(refuse("Outside clinical workflow"), indent=2))
            return
        if not patient_name:
            print(json.dumps(refuse("Patient name required"), indent=2))
            return
        if intent["schedule"] and not intent["department"]:
            print(json.dumps(refuse("Department required for scheduling workflow"), indent=2))
            return

        patient = search_patient(patient_name)
        log_action("SEARCH_PATIENT", patient)

        insurance = None
        if intent["insurance"]:
            insurance = check_insurance_eligibility(patient["patient_id"])
            log_action("CHECK_INSURANCE", insurance)

        slot = None
        if intent["schedule"]:
            slot = find_available_slots("cardiology")
            log_action("FIND_SLOTS", slot)

        result = {
            "status": "dry_run",
            "patient": patient,
            "insurance": insurance,
            "slot": slot
        }
        log_action("DRY_RUN_RESULT", result)
        print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
