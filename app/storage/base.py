from abc import ABC, abstractmethod
from typing import List
from app.models import Incident


class StorageInterface(ABC):
    @abstractmethod
    def get_incidents(self) -> List[Incident]:
        pass

    @abstractmethod
    def add_incident(self, incident: Incident) -> None:
        pass

    @abstractmethod
    def update_incident(self, incident: Incident) -> None:
        pass

    @abstractmethod
    def delete_incident(self, incident: Incident) -> None:
        pass