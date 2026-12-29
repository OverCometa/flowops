"""Second review, full path from browser to loopback and back."""

import json, os, socket, subprocess, sys, tempfile, time, urllib.request
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1]
AXE = Path(os.getenv("AXE", ROOT / "node_modules/axe-core/axe.min.js")).read_text(
    encoding="utf-8"
)
OUT = ROOT / "evidence"
NAME = "FlowOps"


def journey(p, url, width):
    L = p.locator

    def check(stage):
        assert p.evaluate("document.documentElement.scrollWidth<=innerWidth"), stage
        if os.getenv("CAPTURE"):
            OUT.mkdir(exist_ok=True)
            p.screenshot(path=OUT / f"{stage}-{width}.png")
        p.evaluate(AXE + "\n;void 0")
        issues = p.evaluate(
            """async()=> (await axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa']}})).violations.map(v=>[v.id,v.nodes.map(n=>n.target)])"""
        )
        print(width, stage, "axe", issues, flush=True)
        assert not issues, issues

    p.goto(url)
    p.keyboard.press("Tab")
    expect(L(".skip")).to_be_focused()
    expect(L(".row").first).to_be_visible()

    def discard(route):
        saved = route.fetch()
        assert saved.status == 200
        route.abort()

    p.route("**/api/jobs", discard, times=1)
    L("#new").click()
    L("#id").fill("norte-202")
    L("#ref").fill("NORTE-202")
    L("#mode").select_option("lost")
    check("entrada")
    L("#submit").click()
    expect(L("#notice")).to_contain_text("Respuesta perdida")
    expect(L("#detail")).to_contain_text("sin duplicar", timeout=8000)
    expect(L("#detail")).to_contain_text("Efectos 1")
    if width > 900:
        p.evaluate("scrollTo(0,0)")
    else:
        L("#detail").evaluate("e=>e.scrollIntoView()")
    check("confirmado")
    L("#new").click()
    L("#id").fill("norte-202")
    L("#ref").fill("OTRA-REF")
    L("#submit").click()
    expect(L("#error")).to_contain_text("otros parámetros")
    expect(L("#error")).to_be_focused()
    p.keyboard.press("Escape")
    L("#filter").select_option("active")
    expect(L(".empty")).to_be_visible()
    L("#filter").select_option("dead")
    L("#repair").click()
    L("#reason").select_option("mapping")
    L("#submit").click()
    expect(L("#detail")).to_contain_text("Ruta corregida")
    expect(L("#detail")).to_contain_text("Efecto local confirmado")
    L("#new").click()
    L("#id").fill("norte-fail")
    p.route("**/api/jobs", lambda r: r.abort(), times=1)
    L("#submit").click()
    expect(L("#error")).to_contain_text("Estado incierto")
    expect(L("#id")).to_have_value("norte-fail")
    L("#submit").click()
    expect(L("#detail h2")).to_have_text("norte-fail")
    expect(L("#detail")).to_contain_text("sin duplicar", timeout=8000)

    def slow(route):
        time.sleep(1.3)
        route.continue_()

    p.route("**/api/state", slow, times=1)
    L("#refresh").click()
    expect(L("#notice")).to_contain_text("Vista actualizada", timeout=5000)
    assert L("#desk").get_attribute("aria-busy") is None
    print(
        "response dropped after commit, collision, repair reason, empty, no commit, retry, slow read OK"
    )


with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM"))
    print(browser.version)
    for width in (1440, 390, 320):
        with tempfile.TemporaryDirectory() as tmp:
            with socket.socket() as s:
                s.bind(("127.0.0.1", 0))
                port = s.getsockname()[1]
            url = f"http://127.0.0.1:{port}"
            logfile = Path(tmp) / "server.log"
            with logfile.open("w") as log:
                srv = subprocess.Popen(
                    [
                        sys.executable,
                        "-m",
                        "uvicorn",
                        "app:app",
                        "--port",
                        str(port),
                        "--no-proxy-headers",
                        "--no-access-log",
                    ],
                    cwd=ROOT,
                    env={**os.environ, "APP_DB": tmp + "/test.db", "SEED": "1"},
                    stdout=log,
                    stderr=log,
                )
                try:
                    for i in range(100):
                        try:
                            with urllib.request.urlopen(url + "/health", timeout=1):
                                break
                        except OSError:
                            time.sleep(0.1)
                    p = browser.new_page(
                        viewport={
                            "width": width,
                            "height": 1000 if width > 900 else 844,
                        },
                        locale="es-CO",
                    )
                    p.set_default_timeout(5000)
                    errors = []
                    p.on("pageerror", lambda e: errors.append(str(e)))
                    journey(p, url, width)
                    assert not errors, errors
                    p.close()
                finally:
                    srv.terminate()
                    srv.wait(timeout=8)
            content = logfile.read_text(encoding="utf-8")
            assert not any(
                marker in content
                for marker in [
                    "demo@example.invalid",
                    "norte-202",
                    "no.existe",
                    "Traceback",
                ]
            ), content
            print("OK", width, "logs clean for sample markers")
    browser.close()
