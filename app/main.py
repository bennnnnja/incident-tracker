import os
from pathlib import Path
from typing import List
from urllib.parse import quote_plus
from fastapi import FastAPI, HTTPException
from app.models import Incident
from app.storage.base import StorageInterface
from app.storage.memdb import MemStorage
from app.storage.postgres import PostgresStorage
from app.storage.mongo import MongoStorage


def read_secret(env_var: str, file_env_var: str, default: str = "") -> str:
    secret_path = os.getenv(file_env_var)
    if secret_path and Path(secret_path).is_file():
        return Path(secret_path).read_text(encoding="utf-8").strip()
    return os.getenv(env_var, default)


def build_postgres_dsn() -> str:
    if os.getenv("POSTGRES_DSN"):
        return os.environ["POSTGRES_DSN"]
    user = os.getenv("POSTGRES_USER", "postgres")
    password = quote_plus(read_secret("POSTGRES_PASSWORD", "POSTGRES_PASSWORD_FILE", "postgres"))
    host = os.getenv("POSTGRES_HOST", "localhost")
    port = os.getenv("POSTGRES_PORT", "5432")
    db = os.getenv("POSTGRES_DB", "incidents")
    return f"postgresql://{user}:{password}@{host}:{port}/{db}"


def build_mongo_uri() -> str:
    if os.getenv("MONGO_URI"):
        return os.environ["MONGO_URI"]
    user = os.getenv("MONGO_USER", "")
    password = read_secret("MONGO_PASSWORD", "MONGO_PASSWORD_FILE", "")
    host = os.getenv("MONGO_HOST", "localhost")
    port = os.getenv("MONGO_PORT", "27017")
    if user and password:
        return f"mongodb://{quote_plus(user)}:{quote_plus(password)}@{host}:{port}/"
    return f"mongodb://{host}:{port}/"


def init_storage() -> StorageInterface:
    db_type = os.getenv("DB_TYPE", "memdb").lower()
    if db_type == "postgres":
        return PostgresStorage(build_postgres_dsn())
    if db_type == "mongo":
        db_name = os.getenv("MONGO_DB", "incident_tracker")
        return MongoStorage(build_mongo_uri(), db_name=db_name)
    return MemStorage()


app = FastAPI(title="Incident Tracker API")
storage: StorageInterface = init_storage()


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/incidents", response_model=List[Incident])
def get_incidents():
    return storage.get_incidents()


@app.post("/incidents", status_code=200)
def add_incident(incident: Incident):
    try:
        storage.add_incident(incident)
    except ValueError as e:
        raise HTTPException(status_code=409, detail=str(e))
    return {"status": "created", "id": incident.id}


@app.put("/incidents", status_code=200)
def update_incident(incident: Incident):
    try:
        storage.update_incident(incident)
    except KeyError as e:
        raise HTTPException(status_code=404, detail=str(e))
    return {"status": "updated", "id": incident.id}


@app.delete("/incidents", status_code=200)
def delete_incident(incident: Incident):
    try:
        storage.delete_incident(incident)
    except KeyError as e:
        raise HTTPException(status_code=404, detail=str(e))
    return {"status": "deleted", "id": incident.id}