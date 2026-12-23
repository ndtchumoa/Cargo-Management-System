"""Local-only demonstration using the shipped INSERT statements and SQLite."""
import json
import os
import statistics
from itertools import permutations
from pathlib import Path
from time import perf_counter

from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

os.environ.setdefault("DB_PASSWORD", "local-demo")
os.environ.setdefault("SECRET_KEY", "offline-benchmark-only")
from app.database import Base, get_db
from app.main import app
from app.models.all import DiemTrungChuyen, DonHang, ChangDuong

ROOT = Path(__file__).resolve().parents[1]


def sample_engine():
    engine = create_engine("sqlite://", poolclass=StaticPool,
                           connect_args={"check_same_thread": False})
    Base.metadata.create_all(engine)
    script = (ROOT / "database/data/InsertData.sql").read_text(encoding="utf-8-sig")
    with engine.begin() as conn:
        conn.connection.driver_connection.executescript(script)
    return engine


def run():
    engine = sample_engine()
    with Session(engine) as db:
        hubs = sorted(h.ID_DTC for h in db.query(DiemTrungChuyen))
        report = dict(hubs=len(hubs), orders=db.query(DonHang).count(),
                      legs=db.query(ChangDuong).count())
    queries = []

    @event.listens_for(engine, "before_cursor_execute")
    def count_query(*args):
        queries.append(1)

    def session():
        with Session(engine) as db:
            yield db

    app.dependency_overrides[get_db] = session
    # Do not enter the application lifespan, which connects to the configured MySQL.
    client = TestClient(app)
    try:
        def route(a, b):
            return client.post("/api/optimize/route", json={
                "from_dtc": a, "to_dtc": b, "weight_kg": 5})
        paths = []
        for a, b in permutations(hubs, 2):
            response = route(a, b)
            if response.status_code == 400:
                assert "Không có tuyến" in response.json()["detail"]
                continue
            response.raise_for_status()
            paths.append(response.json())
        report["reachable"] = len(paths)
        report["shorter"] = sum(p["saved_km"] > 0 for p in paths)
        report["example"] = route("DTC001", "DTC005").json()
        for label, call in [("revenue", lambda: client.get("/api/analytics/revenue")),
                            ("route", lambda: route("DTC001", "DTC005"))]:
            call().raise_for_status()
            samples = []
            for _ in range(50):
                queries.clear()
                start = perf_counter()
                response = call()
                samples.append(1000 * (perf_counter() - start))
                response.raise_for_status()
            report[label] = dict(sql=len(queries), p50_ms=round(statistics.median(samples), 2),
                                 p95_ms=round(sorted(samples)[47], 2))
        print(json.dumps(report, indent=2, ensure_ascii=False))
    finally:
        client.close()
        app.dependency_overrides.pop(get_db)
        engine.dispose()


if __name__ == "__main__":
    run()
