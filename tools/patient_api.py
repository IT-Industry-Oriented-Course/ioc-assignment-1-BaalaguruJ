def search_patient(name: str):
    """
    Mock patient lookup. Returns patient dict.
    """
    return {
        "patient_id": name.lower().replace(" ", "_"),
        "name": name
    }
