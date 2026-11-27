import time
from typing import List
import psycopg2
from psycopg2 import errors
from app.models import Incident
from app.storage.base import StorageInterface


class PostgresStorage(StorageInterface):
    def __init__(self, dsn: str, retries: int = 10, delay: float = 2.0) -> None:
        last_err = None
        for _ in range(retries):
            try:
                self.conn = psycopg2.connect(dsn)
                return
            except psycopg2.OperationalError as err:
                last_err = err
                time.sleep(delay)
        raise RuntimeError(f"Could not connect to PostgreSQL after {retries} attempts: {last_err}")

    def get_incidents(self) -> List[Incident]:
        with self.conn.cursor() as cur:
            cur.execute("SELECT id, service_id, title, description, severity, created_at, resolved_at FROM incidents ORDER BY id;")
            rows = cur.fetchall()
        return [
            Incident(
                id=r[0],
                service_id=r[1],
                service_name=r[2],
                title=r[3],
                description=r[4],
                severity=r[5],
                created_at=r[6],
                resolved_at=r[7],
            )
            for r in rows
        ]

    def add_incident(self, incident: Incident) -> None:
        try:
            with self.conn:
                with self.conn.cursor() as cur:
                    cur.execute(
                        """
                        INSERT INTO services (id, name)
                        VALUES (%s, %s)
                        ON CONFLICT (id) DO NOTHING;
                        """,
                        (incident.service_id, incident.service_name or f"service-{incident.service_id}"),
                    )
                    cur.execute(
                        """
                        INSERT INTO incidents (id, service_id, title, description, severity, created_at, resolved_at)
                        VALUES (%s, %s, %s, %s, %s, %s, %s);
                        """,
                        (
                            incident.id,
                            incident.service_id,
                            incident.title,
                            incident.description,
                            incident.severity,
                            incident.created_at,
                            incident.resolved_at,
                        ),
                    )
        except errors.UniqueViolation as err:
            raise ValueError(f"Incident with id={incident.id} already exists") from err

    def update_incident(self, incident: Incident) -> None:
        with self.conn:
            with self.conn.cursor() as cur:
                cur.execute(
                    """
                    UPDATE incidents
                    SET service_id = %s, title = %s, description = %s,
                        severity = %s, resolved_at = %s
                    WHERE id = %s;
                    """,
                    (
                        incident.service_id,
                        incident.title,
                        incident.description,
                        incident.severity,
                        incident.resolved_at,
                        incident.id,
                    ),
                )
                if cur.rowcount == 0:
                    raise KeyError(f"Incident with id={incident.id} not found")

    def delete_incident(self, incident: Incident) -> None:
        with self.conn:
            with self.conn.cursor() as cur:
                cur.execute("DELETE FROM incidents WHERE id = %s;", (incident.id,))
                if cur.rowcount == 0:
                    raise KeyError(f"Incident with id={incident.id} not found")