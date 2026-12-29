"""Shared local HTTP boundary. Only the static directory is served."""

import os, sqlite3
from contextlib import contextmanager
from pathlib import Path
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, FileResponse
from fastapi.exceptions import RequestValidationError
from fastapi.staticfiles import StaticFiles
from starlette.middleware.trustedhost import TrustedHostMiddleware


@contextmanager
def connect(write=False):
    db = sqlite3.connect(
        os.getenv("APP_DB", "local.sqlite3"), timeout=3, isolation_level=None
    )
    db.row_factory = sqlite3.Row
    try:
        db.execute("PRAGMA foreign_keys=ON")
        db.execute("BEGIN IMMEDIATE" if write else "BEGIN")
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


def application(name, lifespan, snapshot):
    app = FastAPI(
        title=name, version="1.2.1", docs_url=None, redoc_url=None, lifespan=lifespan
    )
    public = Path(__file__).parent / "static"
    app.mount("/static", StaticFiles(directory=public))
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=["localhost", "127.0.0.1"])

    @app.middleware("http")
    async def local(request: Request, call_next):
        h = request.headers
        if request.method == "POST":
            if (
                h.get("origin", str(request.base_url).rstrip("/"))
                != str(request.base_url).rstrip("/")
                or h.get("content-type", "").split(";")[0] != "application/json"
                or h.get("x-local-ui") != "1"
            ):
                return JSONResponse({"detail": "Solicitud local inválida."}, 403)
            length = h.get("content-length", "")
            if (
                not length.isdigit()
                or len(length) > 5
                or int(length) > 32768
                or "transfer-encoding" in h
            ):
                return JSONResponse({"detail": "Límite de 32 KiB por solicitud."}, 413)
        response = await call_next(request)
        response.headers.update(
            {
                "Cache-Control": "no-store",
                "X-Content-Type-Options": "nosniff",
                "Referrer-Policy": "no-referrer",
                "Content-Security-Policy": "default-src 'self'; object-src 'none'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'",
            }
        )
        return response

    @app.exception_handler(RequestValidationError)
    def invalid(request, exc):
        fields = {
            "key": "Clave",
            "label": "Título",
            "question": "Pregunta",
            "domain": "Unidad u opciones",
            "name": "Documento",
            "body": "Texto",
            "effective": "Fecha",
            "base": "Versión",
            "plan": "Flujo",
            "ref": "Referencia",
            "id": "Clave",
            "mode": "Modo",
            "note": "Descripción",
            "reason": "Motivo",
        }
        first = exc.errors()[0]
        field = fields.get(first["loc"][-1], "Entrada")
        code = first["type"]
        problem = {
            "missing": "falta el campo",
            "string_too_long": "supera el máximo",
            "string_too_short": "texto demasiado corto",
            "string_pattern_mismatch": "formato incorrecto",
            "extra_forbidden": "campo desconocido",
            "literal_error": "elige una opción admitida",
        }.get(code, "comprueba el tipo de dato y el formato")
        return JSONResponse({"detail": field + " · " + problem + "."}, 422)

    @app.exception_handler(sqlite3.Error)
    def unavailable(request, exc):
        return JSONResponse(
            {"detail": "Base no disponible. Actualiza antes de reintentar."}, 503
        )

    @app.get("/")
    def index():
        return FileResponse(public / "index.html")

    @app.get("/health")
    def health():
        with connect() as db:
            db.execute("select count(*) from sqlite_master").fetchone()
        return {"status": "ok", "app": name}

    @app.get("/api/state")
    def state():
        with connect() as db:
            return snapshot(db)

    @app.get("/api/report")
    def report():
        return JSONResponse(
            {"app": name, "version": "1.2.1", "scope": "local / synthetic", **state()},
            headers={"Content-Disposition": f'attachment; filename="{name}.json"'},
        )

    return app
