"""Offline reference adapter. No provider access."""

import os, json, sqlite3, stat
from contextlib import closing
from pathlib import Path
from datetime import datetime, timezone
from fastapi import FastAPI, Request, Response

PRODUCT = "FlowOps"
PORT = 39773
server = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)


def dispatch(method, path, payload, key, dbfile, variant):
    if (
        path not in ("/qa/tickets", "/qa/requests")
        or method not in ("POST", "GET")
        or not key
    ):
        return 400, {}
    with closing(sqlite3.connect(dbfile)) as db:
        db.execute("BEGIN IMMEDIATE")
        db.execute(
            "CREATE TABLE IF NOT EXISTS tickets (n INTEGER PRIMARY KEY,route TEXT,key TEXT,payload TEXT,UNIQUE(route,key))"
        )
        row = db.execute(
            "SELECT n,payload FROM tickets WHERE route=? AND key=?", (path, key)
        ).fetchone()
        created = False
        if not row:
            if method == "GET":
                return 404, {"status": "absent", "key": key}
            n = db.execute(
                "INSERT INTO tickets(route,key,payload) VALUES(?,?,?)",
                (path, key, json.dumps(payload)),
            ).lastrowid
            db.commit()
            created = True
        else:
            n, original = row
            if method == "POST" and payload != json.loads(original):
                return 409, {"status": "conflict"}
            payload = json.loads(original)
        return (201 if created else 200), dict(
            key=key,
            ticket=f"QA-{n:04d}",
            payload=payload,
            status="stored",
            created=created,
        )


@server.api_route("/{path:path}", methods=["GET", "POST"])
async def answer(request: Request, path: str):
    if (
        request.headers.get("host") != f"127.0.0.1:{PORT}"
        or request.headers.get("x-qa-contract") != PRODUCT + "/1"
        or "origin" in request.headers
        or "authorization" in request.headers
    ):
        return Response(status_code=403)
    if request.method == "GET" and path == "qa/contract":
        return Response(PRODUCT + "/1", media_type="text/plain")
    try:
        length = int(request.headers.get("content-length", "0"))
        if not 0 <= length <= 16384 or "transfer-encoding" in request.headers:
            return Response(status_code=413)
        raw = await request.body()
        if len(raw) > 16384:
            return Response(status_code=413)
        status, obj = dispatch(
            request.method,
            "/" + path,
            json.loads(raw) if raw else {},
            request.headers.get("idempotency-key"),
            ".qa/tickets.sqlite3",
            "reference",
        )
        return Response(
            json.dumps(obj, ensure_ascii=False),
            status_code=status,
            media_type="application/json",
        )
    except Exception:
        return Response(status_code=422)


if __name__ == "__main__":
    import uvicorn, socket

    if PRODUCT == "FlowOps":
        folder = Path(".qa")
        folder.mkdir(exist_ok=True, mode=0o700)
        if folder.is_symlink() or (folder / "tickets.sqlite3").is_symlink():
            raise SystemExit("Comprueba la carpeta local .qa")
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", PORT))
        sock.listen(16)
        print(f"{PRODUCT} / QA / 127.0.0.1:{PORT}", flush=True)
        uvicorn.Server(
            uvicorn.Config(
                server, access_log=False, log_level="error", proxy_headers=False
            )
        ).run(sockets=[sock])
