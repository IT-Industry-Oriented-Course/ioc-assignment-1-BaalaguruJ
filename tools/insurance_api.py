def check_insurance_eligibility(patient_id: str):
    """
    Mock insurance check. Always returns eligible=True.
    """
    return {
        "patient_id": patient_id,
        "eligible": True,
        "provider": "ABC Health"
    }
