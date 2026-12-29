"""Connector ledger independent of the original in-process workflow samples."""

from typing import Literal
from pydantic import Field, ValidationError
from fastapi import HTTPException
from bridge import Strict, call, target, install
from core import connect
import asyncio, json, hashlib, time


class Config(Strict):
    source: Literal["mock", "adapter"]
    consent: bool = False
    profile: Literal["tickets", "requests"]
    fault: Literal[
        "none",
        "lost",
        "uncertain",
        "recover",
        "http",
        "timeout",
        "invalid",
        "redirect",
        "oversize",
    ]
    key: str = Field(pattern=r"^[a-zA-Z0-9_-]{3,40}$")
    ref: str = Field(pattern=r"^[a-zA-Z0-9_-]{2,36}$")
    note: str = Field(max_length=240, pattern=r"^[^\r\n\x00]*$")


class Receipt(Strict):
    key: str
    status: Literal["stored"]
    ticket: str = Field(pattern=r"^[A-Za-z0-9_-]{1,50}$")
    payload: dict
    created: bool


def audit(db, key, run_id, status, attempts):
    db.execute(
        "INSERT INTO delivery_log VALUES(?,?,?,?,?)",
        (key, run_id, time.time(), status, json.dumps(attempts)),
    )


async def execute(action, cfg, r):
    if action not in ("send", "lookup"):
        raise HTTPException(404)
    key = cfg.source + "/" + cfg.key
    path = "/qa/" + cfg.profile
    body = dict(ref=cfg.ref, note=cfg.note)
    fingerprint = hashlib.sha256(json.dumps([path, body]).encode()).hexdigest()
    r.update(key=cfg.key, ref=cfg.ref)
    with connect(True) as db:
        db.execute(
            "CREATE TABLE IF NOT EXISTS delivery (id TEXT PRIMARY KEY,fingerprint TEXT,ticket TEXT)"
        )
        db.execute(
            "CREATE TABLE IF NOT EXISTS delivery_log(id TEXT,run TEXT,at REAL,status TEXT,attempts TEXT)"
        )
        old = db.execute("SELECT * FROM delivery WHERE id=?", (key,)).fetchone()
        if old and old["fingerprint"] != fingerprint:
            audit(db, key, r["run_id"], "CONFLICT", [])
            return dict(r, decision="CONFLICT")
        if not old and action == "send":
            db.execute("INSERT INTO delivery VALUES(?,?,NULL)", (key, fingerprint))
        audit(db, key, r["run_id"], "START", [])
    r["decision"] = "UNCERTAIN"
    async with target(cfg) as base:
        method = "GET" if action == "lookup" or old else "POST"
        for attempt in range(3):
            data = await call(
                cfg, base, method, path, r, body if method == "POST" else None, cfg.key
            )
            row = r["attempts"][-1]
            code = row["http"]
            if code == 409:
                r["decision"] = "CONFLICT"
                break
            if code in (200, 201) and data is not None:
                try:
                    receipt = Receipt.model_validate(data)
                except ValidationError:
                    row["status"] = "format"
                    break
                if (
                    receipt.key != cfg.key
                    or receipt.payload != body
                    or (old and old["ticket"] and old["ticket"] != receipt.ticket)
                ):
                    r["decision"] = "CONFLICT"
                    break
                r.update(
                    decision=(
                        "DELIVERED"
                        if method == "POST" and receipt.created
                        else "CONFIRMED"
                    ),
                    ticket=receipt.ticket,
                )
                break
            if (
                method == "GET"
                and code == 404
                and data == {"status": "absent", "key": cfg.key}
            ):
                if old and old["ticket"]:
                    break
                if action == "lookup":
                    r["decision"] = "ABSENT"
                    break
                if attempt == 2:
                    break
                method = "POST"
                await asyncio.sleep(0.15)
                continue
            if (
                method == "POST"
                and row["status"] in ("connection", "timeout", "http")
                and (code is None or code in (502, 503, 504))
            ):
                method = "GET"
                continue
            break
    with connect(True) as db:
        if "ticket" in r:
            db.execute(
                "INSERT OR REPLACE INTO delivery VALUES(?,?,?)",
                (key, fingerprint, r["ticket"]),
            )
        audit(db, key, r["run_id"], r["decision"], r["attempts"])
        r["history"] = [
            dict(row)
            for row in db.execute(
                "SELECT run,at,status FROM delivery_log WHERE id=? ORDER BY rowid DESC LIMIT 12",
                (key,),
            )
        ]
    return r


def register(app):
    install(app, Config, execute)
