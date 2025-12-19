from pydantic import BaseModel

class Appointment(BaseModel):
    appointment_id: str
    department: str
    datetime: str
    status: str
