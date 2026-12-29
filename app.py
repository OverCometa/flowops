"""Single-worker demonstration. All business actions stay inside SQLite."""

import logging
import os
import time
from threading import Event, Thread
from contextlib import asynccontextmanager
from fastapi import HTTPException
from pydantic import BaseModel, ConfigDict, Field
from typing import Literal
from core import application, connect

PLANS = {
    "handoff": ("Derivar consulta", "Bandeja de soporte", "Crear ticket"),
    "return": ("Procesar devolución", "Registro de cambios", "Crear solicitud"),
}
MODES = {
    "lost": "Confirmación perdida",
    "ok": "Sin fallos",
    "temporary": "Fallo temporal",
    "exhaust": "Agotar intentos",
    "permanent": "Rechazo definitivo",
}
SCHEMA = [
    """CREATE TABLE IF NOT EXISTS jobs (
    id TEXT PRIMARY KEY, plan TEXT, ref TEXT, mode TEXT, state TEXT,
    attempt INTEGER, cycle INTEGER, due REAL, created REAL)""",
    """CREATE TABLE IF NOT EXISTS audit (
    n INTEGER PRIMARY KEY, id TEXT REFERENCES jobs(id), at REAL,
    kind TEXT, note TEXT, attempt INTEGER, cycle INTEGER)""",
    """CREATE TABLE IF NOT EXISTS effects (
    id TEXT PRIMARY KEY REFERENCES jobs(id), target TEXT, result TEXT, at REAL)""",
]


class Job(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    id: str = Field(pattern="^[a-zA-Z0-9_-]{3,40}$")
    ref: str = Field(pattern="^[a-zA-Z0-9_-]{2,36}$")
    note: str = Field(default="", max_length=240, pattern=r"^[^\r\n]*$")
    plan: Literal["handoff", "return"]
    mode: Literal["lost", "ok", "temporary", "exhaust", "permanent"]


def log(db, key, now, kind, note):
    db.execute(
        "INSERT INTO audit(id,at,kind,note,attempt,cycle) SELECT id,?,?,?,attempt,cycle FROM jobs WHERE id=?",
        (now, kind, note, key),
    )


def enqueue(db, job, now):
    old = db.execute("SELECT * FROM jobs WHERE id=?", (job.id,)).fetchone()
    if old:
        if any(old[k] != v for k, v in job.model_dump().items()):
            log(db, job.id, now, "conflict", "Clave usada con otros parámetros")
            return "conflict"
        log(db, job.id, now, "duplicate", "Duplicado ignorado")
        return "duplicate"
    db.execute(
        "INSERT INTO jobs VALUES (?,?,?,?,'pending',0,1,?,?,?)",
        (job.id, job.plan, job.ref, job.mode, now, now, job.note),
    )
    log(db, job.id, now, "queued", "Entrada validada")
    return "new"


def transition(mode, attempt, cycle):
    if cycle == 1:
        if mode == "lost" and attempt == 1:
            return "waiting", 1, "Guardado sin respuesta · reintento en 1 s"
        if mode == "permanent":
            return "dead", None, "Destino rechazado · fallo definitivo"
        if mode == "exhaust" or mode == "temporary" and attempt == 1:
            if attempt >= 3:
                return "dead", None, "Servicio ocupado · límite alcanzado"
            delay = 2 ** (attempt - 1)
            return "waiting", delay, f"Servicio ocupado · reintento en {delay} s"
    return "done", None, "Efecto local confirmado"


def tick(db, now):
    row = db.execute(
        "SELECT * FROM jobs WHERE due<=? ORDER BY due,rowid LIMIT 1", (now,)
    ).fetchone()
    if not row:
        return False
    key = row["id"]
    attempt = row["attempt"] + 1
    _, target, action = PLANS[row["plan"]]
    state, delay, note = transition(row["mode"], attempt, row["cycle"])
    db.execute(
        "UPDATE jobs SET state=?,attempt=?,due=? WHERE id=?",
        (state, attempt, now + delay if delay else None, key),
    )
    log(db, key, now, "route", "Destino · " + target)
    if state == "done" or row["mode"] == "lost":
        effect = db.execute(
            "INSERT INTO effects VALUES (?,?,?,?) ON CONFLICT(id) DO NOTHING",
            (key, target, action + " · " + row["ref"], now),
        )
        if not effect.rowcount:
            note = "Efecto previo confirmado · sin duplicar"
    log(db, key, now, state, note)
    return True


REASONS = {
    "available": "Destino disponible",
    "mapping": "Ruta corregida",
    "manual": "Comprobación manual",
}


class Repair(BaseModel):
    model_config = ConfigDict(extra="forbid")
    reason: Literal["available", "mapping", "manual"] = "manual"


def redrive(db, key, now, reason="manual"):
    cursor = db.execute(
        """UPDATE jobs SET state='pending',cycle=2,attempt=0,due=?
    WHERE id=? AND state='dead' AND cycle=1""",
        (now, key),
    )
    if not cursor.rowcount:
        raise HTTPException(409, "Solo se puede recuperar un error pendiente una vez.")
    log(db, key, now, "repair", "Reparación simulada · " + REASONS[reason])
    return {"id": key, "cycle": 2}


def snapshot(db):
    jobs = {
        r["id"]: dict(r, events=[], effect=None)
        for r in db.execute("SELECT * FROM jobs ORDER BY rowid DESC")
    }
    for r in db.execute("SELECT * FROM audit ORDER BY n"):
        jobs[r["id"]]["events"].append(dict(r))
    for r in db.execute("SELECT * FROM effects"):
        jobs[r["id"]]["effect"] = dict(r)
    counts = {
        s: sum(j["state"] == s for j in jobs.values())
        for s in ("pending", "waiting", "dead", "done")
    }
    counts["duplicates"] = db.execute(
        "SELECT count(*) FROM audit WHERE kind='duplicate'"
    ).fetchone()[0]
    return dict(jobs=list(jobs.values()), counts=counts, plans=PLANS, modes=MODES)


def initialize(db, seed):
    for sql in SCHEMA:
        db.execute(sql)
    if "note" not in {r["name"] for r in db.execute("PRAGMA table_info(jobs)")}:
        db.execute("ALTER TABLE jobs ADD COLUMN note TEXT NOT NULL DEFAULT ''")
    if seed and not db.execute("SELECT 1 FROM jobs LIMIT 1").fetchone():
        now = time.time() - 1800
        for i, mode in enumerate(
            ["ok", "temporary", "permanent", "ok", "lost", "ok", "exhaust"]
        ):
            job = Job(
                id=f"evt-{2810+i}",
                ref=f"CASO-{902+i}",
                plan="handoff" if i % 2 == 0 else "return",
                mode=mode,
            )
            enqueue(db, job, now)
            if i in (1, 3):
                enqueue(db, job, now + 0.1)
            for t in (0.2, 1.3, 3.4):
                tick(db, now + t)
            now += 210


def worker(stop):
    while not stop.wait(0.2):
        try:
            with connect(True) as db:
                tick(db, time.time())
        except Exception:
            logging.exception("Fallo local en el trabajador")
            stop.wait(2)


@asynccontextmanager
async def lifespan(app):
    with connect(True) as db:
        initialize(db, os.getenv("SEED", "1") == "1")
    stop = Event()
    thread = Thread(target=worker, args=(stop,), daemon=True)
    thread.start()
    try:
        yield
    finally:
        stop.set()
        thread.join()


app = application("FlowOps", lifespan, snapshot)


@app.post("/api/jobs")
def create(job: Job):
    with connect(True) as db:
        outcome = enqueue(db, job, time.time())
    if outcome == "conflict":
        raise HTTPException(
            409, "Clave ya usada con otros parámetros. Elige una nueva."
        )
    return {"id": job.id, "result": outcome}


@app.post("/api/jobs/{key}/redrive")
def recover(key: str, repair: Repair = Repair()):
    with connect(True) as db:
        return redrive(db, key, time.time(), repair.reason)


@app.get("/api/jobs/{key}")
def lookup(key: str):
    with connect() as db:
        job = db.execute("SELECT * FROM jobs WHERE id=?", (key,)).fetchone()
        if job is None:
            raise HTTPException(404, "Clave todavía sin registro.")
        return dict(job)

import connector
connector.register(app)
