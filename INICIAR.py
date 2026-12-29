"""Double click. Private temporary demo. Does not edit the user's project DB."""

import os, sys, subprocess, webbrowser, tempfile, socket, time, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
os.chdir(ROOT)
adapter = "--adaptador" in sys.argv
connector = adapter or "--conector" in sys.argv
personal = "--personal" in sys.argv
venv = ROOT / ".demo-env"
python = venv / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
if sys.version_info[:2] != (3, 12):
    sys.exit("Instala Python 3.12 y vuelve a abrir INICIAR.")
if not python.is_file():
    print("Preparando un entorno local para FlowOps…", flush=True)
    subprocess.run([sys.executable, "-m", "venv", str(venv)], check=True)
if not (venv / "ready").exists():
    print(
        "Instalando las dependencias públicas. Esta primera vez necesitas conexión.",
        flush=True,
    )
    subprocess.run(
        [
            str(python),
            "-m",
            "pip",
            "install",
            "--disable-pip-version-check",
            "-r",
            "requirements.txt",
            "-c",
            "versiones-qa.txt",
        ],
        check=True,
    )
    (venv / "ready").touch()
with tempfile.TemporaryDirectory(prefix="FlowOps-") as tmp:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    url = f"http://127.0.0.1:{port}"
    srv = subprocess.Popen(
        [
            str(python),
            "-m",
            "uvicorn",
            "app:app",
            "--host",
            "127.0.0.1",
            "--port",
            str(port),
            "--no-proxy-headers",
            "--no-access-log",
            "--log-level",
            "error",
        ],
        env={
            **os.environ,
            "DG_LOCAL_ADAPTER": "1" if adapter else "0",
            "APP_DB": tmp + "/demo.db",
            "SEED": "0" if personal else "1",
            "BLANK_CATALOG": "1" if personal else "0",
            "PYTHONUTF8": "1",
        },
    )
    try:
        for attempt in range(150):
            if srv.poll() is not None:
                raise RuntimeError("El servidor se detuvo.")
            try:
                with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(
                    url + "/health", timeout=1
                ) as response:
                    if response.status == 200:
                        break
            except OSError:
                time.sleep(0.15)
        else:
            raise RuntimeError("No se pudo iniciar el servidor.")
        url += (
            "/conector" if connector else "/?personal=1" if personal else "/#practica"
        )
        print(url, flush=True)
        if "--check" not in sys.argv:
            if "--no-browser" not in sys.argv:
                webbrowser.open(url)
            input(
                "Deja esta ventana abierta. Pulsa Intro aquí para terminar y descartar la práctica. "
            )
    except KeyboardInterrupt:
        pass
    finally:
        srv.terminate()
        srv.wait(timeout=10)
