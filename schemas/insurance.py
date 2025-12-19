from pydantic import BaseModel

class Insurance(BaseModel):
    patient_id: str
    eligible: bool
    provider: str
