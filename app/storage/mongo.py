import time
from typing import List
from pymongo import MongoClient
from pymongo.errors import PyMongoError
from app.models import Incident
from app.storage.base import StorageInterface


class MongoStorage(StorageInterface):
    def __init__(
        self,
        uri: str,
        db_name: str = "incident_tracker",
        collection_name: str = "incidents",
        retries: int = 10,
        delay: float = 2.0,
    ) -> None:
        last_err = None
        for _ in range(retries):
            try:
                self.client = MongoClient(uri, serverSelectionTimeoutMS=2000)
                self.client.admin.command("ping")
                self.collection = self.client[db_name][collection_name]
                return
            except PyMongoError as err:
                last_err = err
                time.sleep(delay)
        raise RuntimeError(f"Could not connect to MongoDB after {retries} attempts: {last_err}")

    def get_incidents(self) -> List[Incident]:
        docs = self.collection.find({}, {"_id": 0})
        return [Incident(**doc) for doc in docs]

    def add_incident(self, incident: Incident) -> None:
        if self.collection.find_one({"id": incident.id}):
            raise ValueError(f"Incident with id={incident.id} already exists")
        self.collection.insert_one(incident.model_dump())

    def update_incident(self, incident: Incident) -> None:
        data = incident.model_dump()
        res = self.collection.update_one({"id": incident.id}, {"$set": data})
        if res.matched_count == 0:
            raise KeyError(f"Incident with id={incident.id} not found")

    def delete_incident(self, incident: Incident) -> None:
        res = self.collection.delete_one({"id": incident.id})
        if res.deleted_count == 0:
            raise KeyError(f"Incident with id={incident.id} not found")