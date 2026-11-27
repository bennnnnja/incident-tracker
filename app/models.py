from pydantic import BaseModel


class Incident(BaseModel):
    id: int
    service_id: int
    service_name: str = ""
    title: str
    description: str
    severity: str = "medium"
    created_at: int = 0
    resolved_at: int = 0