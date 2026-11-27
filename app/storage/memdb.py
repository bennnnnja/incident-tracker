from threading import Lock
from typing import Dict, List
from app.models import Incident
from app.storage.base import StorageInterface


class MemStorage(StorageInterface):
    def __init__(self) -> None:
        self._lock = Lock()
        self._data: Dict[int, Incident] = {
            1: Incident(
                id=1,
                service_id=1,
                service_name="auth-service",
                title="High latency",
                description="Login endpoint responds in 3s",
                severity="high",
                created_at=1732400000,
                resolved_at=0,
            ),
            2: Incident(
                id=2,
                service_id=2,
                service_name="billing-api",
                title="502 Bad Gateway",
                description="Upstream timeout on /pay",
                severity="critical",
                created_at=1732403600,
                resolved_at=0,
            ),
        }

    def get_incidents(self) -> List[Incident]:
        with self._lock:
            return list(self._data.values())

    def add_incident(self, incident: Incident) -> None:
        with self._lock:
            if incident.id in self._data:
                raise ValueError(f"Incident with id={incident.id} already exists")
            self._data[incident.id] = incident

    def update_incident(self, incident: Incident) -> None:
        with self._lock:
            if incident.id not in self._data:
                raise KeyError(f"Incident with id={incident.id} not found")
            self._data[incident.id] = incident

    def delete_incident(self, incident: Incident) -> None:
        with self._lock:
            if incident.id not in self._data:
                raise KeyError(f"Incident with id={incident.id} not found")
            del self._data[incident.id]