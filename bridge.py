"""Small QA-only boundary for a local HTTP sandbox and an opt-in loopback adapter."""

import os, asyncio, time, json, stat, threading, uuid
from datetime import datetime, timezone
from contextlib import asynccontextmanager
from pathlib import Path
from fastapi import HTTPException, Request
from pydantic import BaseModel, ConfigDict, ValidationError
import httpx

PRODUCT = "FlowOps"
BASE = "http://127.0.0.1:39773"
from adaptador import dispatch

enabled = os.environ.get("DG_LOCAL_ADAPTER") == "1"
lock = threading.Lock()
remaining = 20
checks_left = 20


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


def ready():
    return enabled


async def verify_contract():
    global checks_left
    if checks_left <= 0:
        raise HTTPException(
            429, "Se agotaron las verificaciones de contrato de este proceso."
        )
    checks_left -= 1
    try:
        async with asyncio.timeout(1.5):
            async with httpx.AsyncClient(trust_env=False, follow_redirects=False) as c:
                async with c.stream(
                    "GET",
                    BASE + "/qa/contract",
                    headers={
                        "X-QA-Contract": PRODUCT + "/1",
                        "Accept-Encoding": "identity",
                    },
                ) as r:
                    if r.status_code != 200:
                        return False
                    body = bytearray()
                    async for chunk in r.aiter_raw():
                        if len(body) + len(chunk) > 64:
                            return False
                        body.extend(chunk)
                    return body == (PRODUCT + "/1").encode()
    except (TimeoutError, httpx.HTTPError, OSError):
        return False


def pairs(items):
    obj = {}
    for k, v in items:
        if k in obj:
            raise ValueError()
        obj[k] = v
    return obj


def decode(raw):
    obj = json.loads(raw.decode("utf-8-sig"), object_pairs_hook=pairs)
    json.dumps(obj, ensure_ascii=False, allow_nan=False).encode()
    return obj


@asynccontextmanager
async def target(cfg):
    if cfg.source == "adapter":
        yield BASE
        return
    tasks = set()
    failed = False

    async def handle(reader, writer):
        nonlocal failed
        tasks.add(asyncio.current_task())
        try:
            async with asyncio.timeout(2):
                head = (
                    (await reader.readuntil(b"\r\n\r\n")).decode("ascii").split("\r\n")
                )
                method, path, _ = head[0].split()
                headers = {
                    h.split(":", 1)[0].lower(): h.split(":", 1)[1].strip()
                    for h in head[1:]
                    if ":" in h
                }
                n = int(headers.get("content-length", "0"))
                if not 0 <= n <= 8192:
                    return
                body = decode(await reader.readexactly(n)) if n else {}
                fault = cfg.fault
                if fault == "timeout":
                    await asyncio.sleep(1.6)
                if fault == "http" or (fault == "recover" and not failed):
                    failed = True
                    code, data = 503, b"{}"
                elif fault == "invalid":
                    code, data = 200, b'{"damaged":'
                elif fault == "oversize":
                    code, data = 200, b"x" * 16385
                elif fault == "redirect":
                    code, data = 302, b""
                elif fault == "uncertain" and method == "GET":
                    code, data = 503, b"{}"
                else:
                    code, obj = dispatch(
                        method,
                        path,
                        body,
                        headers.get("idempotency-key"),
                        os.getenv("APP_DB", "local.sqlite3") + ".tickets",
                        fault,
                    )
                    if (
                        method == "POST"
                        and fault in ("lost", "uncertain")
                        and code in (200, 201)
                    ):
                        return
                    data = json.dumps(obj).encode()
                extra = "Location: /blocked\r\n" if code == 302 else ""
                writer.write(
                    (
                        f"HTTP/1.1 {code} QA\r\nContent-Type: application/json\r\n{extra}Content-Length: {len(data)}\r\nConnection: close\r\n\r\n"
                    ).encode()
                    + data
                )
                await writer.drain()
        except (Exception, asyncio.CancelledError):
            pass
        finally:
            writer.close()
            tasks.discard(asyncio.current_task())

    server = await asyncio.start_server(handle, "127.0.0.1", 0, limit=16384)
    try:
        async with server:
            yield "http://127.0.0.1:" + str(server.sockets[0].getsockname()[1])
    finally:
        pending = list(tasks)
        for t in pending:
            t.cancel()
        await asyncio.gather(*pending, return_exceptions=True)


async def call(cfg, base, method, path, report, body=None, key=None):
    global remaining
    if cfg.source == "adapter":
        if not ready() or remaining <= 0:
            raise HTTPException(409, "Adaptador no disponible o límite agotado.")
        remaining -= 1
    row = dict(method=method, phase=path, http=None, status="connection")
    report["attempts"].append(row)
    start = time.monotonic()
    try:
        async with asyncio.timeout(2 if cfg.source == "adapter" else 0.8):
            transport = httpx.AsyncHTTPTransport(
                trust_env=False,
                retries=0,
            )
            headers = {"Accept": "application/json", "Accept-Encoding": "identity"}
            headers["X-QA-Contract"] = PRODUCT + "/1"
            if key:
                headers["Idempotency-Key"] = key
            async with httpx.AsyncClient(
                transport=transport, trust_env=False, follow_redirects=False
            ) as client:
                async with client.stream(
                    method, base + path, json=body, headers=headers
                ) as r:
                    row["http"] = r.status_code
                    if 300 <= r.status_code < 400:
                        row["status"] = "redirect"
                        return None
                    if r.status_code not in (200, 201, 404, 409):
                        row["status"] = "http"
                        return None
                    row["status"] = "format"
                    if (
                        r.headers.get("content-type", "").split(";")[0]
                        != "application/json"
                        or r.headers.get("content-encoding", "identity") != "identity"
                    ):
                        return None
                    buf = bytearray()
                    async for chunk in r.aiter_raw():
                        if len(buf) + len(chunk) > 16384:
                            row["status"] = "oversize"
                            return None
                        buf.extend(chunk)
                    data = decode(buf)
                    if not isinstance(data, dict):
                        return None
                    row["status"] = "ok" if r.status_code < 300 else "http"
                    return data
    except (TimeoutError, httpx.TimeoutException):
        row["status"] = "timeout"
    except (OSError, httpx.HTTPError):
        row["status"] = "connection"
    except (ValueError, RecursionError):
        row["status"] = "format"
    finally:
        row["ms"] = round((time.monotonic() - start) * 1000)
    return None


def install(app, model, execute):
    @app.get("/api/connector")
    def info():
        return dict(
            adapter=enabled, ready=ready(), remaining=remaining if enabled else 0
        )

    @app.get("/conector")
    def ui():
        from fastapi.responses import FileResponse

        return FileResponse(Path(__file__).parent / "static/connector.html")

    @app.post("/api/connector/{action}")
    async def run(action: str, request: Request):
        if action not in ("send", "lookup"):
            raise HTTPException(404)
        if "authorization" in request.headers:
            raise HTTPException(403, "No se admiten credenciales.")
        try:
            cfg = model.model_validate(decode(await request.body()))
        except ValidationError as e:
            k = e.errors()[0]["loc"]
            field = k[0] if k and k[0] in model.model_fields else "configuración"
            raise HTTPException(
                422, f"Revisa {field}. Comprueba el formato y los límites."
            ) from None
        except (ValueError, RecursionError):
            raise HTTPException(422, "JSON inválido o claves repetidas.") from None
        if cfg.source == "adapter" and (
            not ready() or not cfg.consent or cfg.fault != "none"
        ):
            raise HTTPException(
                403, "Activa y confirma el adaptador sin fallos simulados."
            )
        if cfg.source == "mock" and cfg.consent:
            raise HTTPException(422, "No mezcles modos.")
        if not lock.acquire(False):
            raise HTTPException(
                429, "Hay una operación en curso. Espera a que termine."
            )
        try:
            if (
                cfg.source == "adapter"
                and remaining < (1 if action == "lookup" else 3)
                and action != "apply"
            ):
                raise HTTPException(429, "Presupuesto insuficiente. Revisa la sesión.")
            report = dict(
                run_id=uuid.uuid4().hex,
                created=datetime.now(timezone.utc).isoformat(),
                source=cfg.source,
                profile=cfg.profile,
                fault=cfg.fault,
                attempts=[],
                decision="INCOMPLETE",
            )
            if (
                cfg.source == "adapter"
                and action != "apply"
                and not await verify_contract()
            ):
                raise HTTPException(
                    409, "Contrato no confirmado. Inicia el adaptador de pruebas."
                )
            return await execute(action, cfg, report)
        finally:
            lock.release()
