"""End-to-end checks with a real loopback server and an isolated database."""

import json, os, socket, subprocess, sys, time, tempfile, urllib.request
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1]
AXE = Path(os.getenv("AXE", ROOT / "node_modules/axe-core/axe.min.js")).resolve()
CAPTURE = os.getenv("CAPTURE")
NAME = "FlowOps"


def check(page, label):
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), label
    if CAPTURE:
        page.screenshot(path=str(ROOT / "demo" / f"{label}.png"), animations="disabled")
    page.evaluate(AXE.read_text() + "\n;void 0")
    issues = page.evaluate(
        """async()=> (await axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa']}})).violations.map(v=>[v.id,v.nodes.map(n=>[n.target,n.failureSummary])])"""
    )
    print(label, "axe", json.dumps(issues, ensure_ascii=False)[:1200], flush=True)
    if issues and not os.getenv("INSPECT"):
        raise AssertionError(issues[0]["id"])


def journey(page, url, width):
    page.goto(url)
    page.locator(".row").first.wait_for()
    expect(page.locator("h1")).to_be_visible()
    check(page, f"01-{width}")
    page.keyboard.press("Tab")
    expect(page.locator(".skip")).to_be_focused()
    page.locator("#new").focus()
    page.keyboard.press("Enter")
    expect(page.locator("dialog")).to_be_visible()
    page.keyboard.press("Escape")
    expect(page.locator("#new")).to_be_focused()
    if width == 320:
        return
    button = lambda title: page.get_by_role("button", name=title, exact=True)
    page.locator("#new").click()
    page.locator("#id").fill("qa-exhaust")
    page.locator("#mode").select_option("exhaust")
    check(page, f"02-{width}")
    page.locator("#submit").click()
    expect(page.locator("#detail h2")).to_have_text("qa-exhaust")
    expect(page.locator("#repair")).to_be_visible(timeout=9000)
    expect(page.locator("#detail")).to_contain_text("3/3")
    page.locator("#repeat").click()
    expect(page.locator("#notice")).to_contain_text("Duplicado registrado")
    page.locator("#repair").click()
    page.locator("#submit").click()
    expect(page.locator("#detail")).to_contain_text("Efecto local confirmado")
    page.reload()
    page.locator("#second").click()
    page.locator("#filter").select_option("repair")
    expect(page.locator(".row")).to_have_count(1)
    page.locator("#open").click()
    expect(page.locator("#detail")).to_contain_text("Ciclo 2")
    expect(page.locator("#detail")).to_contain_text("Efectos 1")

    page.evaluate("window.scrollTo(0,0)")
    check(page, f"03-{width}")
    page.locator("#new").click()
    page.locator("#id").fill("qa-lost")
    page.locator("#mode").select_option("lost")
    page.locator("#submit").click()
    expect(page.locator("#detail")).to_contain_text("sin duplicar", timeout=7000)
    expect(page.locator("#detail")).to_contain_text("Guardado sin respuesta")
    expect(page.locator("#detail")).to_contain_text("Efectos 1")
    page.evaluate("window.scrollTo(0,0)")
    check(page, f"04-{width}")
    with page.expect_download() as downloaded:
        page.get_by_text("Informe JSON", exact=True).click()
    data = json.loads(downloaded.value.path().read_text())
    assert data["app"] == NAME
    assert data["counts"]["duplicates"] == 3 and data["jobs"][0]["effect"]


def run():
    assert AXE.is_file(), AXE
    with sync_playwright() as pw:
        browser = pw.chromium.launch(
            headless=True,
            executable_path=os.getenv("CHROMIUM"),
            args=["--disable-dev-shm-usage"],
        )
        print("Chromium", browser.version, flush=True)
        for width in (1366, 390, 320):
            with tempfile.TemporaryDirectory() as tmp:
                with socket.socket() as sock:
                    sock.bind(("127.0.0.1", 0))
                    port = sock.getsockname()[1]
                url = f"http://127.0.0.1:{port}"
                proc = subprocess.Popen(
                    [
                        sys.executable,
                        "-m",
                        "uvicorn",
                        "app:app",
                        "--port",
                        str(port),
                        "--log-level",
                        "warning",
                        "--no-proxy-headers",
                    ],
                    cwd=ROOT,
                    env={**os.environ, "APP_DB": tmp + "/test.db", "SEED": "1"},
                )
                errors = []
                try:
                    for _ in range(80):
                        try:
                            with urllib.request.urlopen(url + "/health", timeout=1):
                                break
                        except OSError:
                            time.sleep(0.1)
                    page = browser.new_page(
                        viewport={
                            "width": width,
                            "height": 900 if width > 800 else 844,
                        },
                        locale="es-CO",
                        timezone_id="America/Bogota",
                    )
                    page.set_default_timeout(4500)
                    page.on("pageerror", lambda err: errors.append(str(err)))
                    journey(page, url, width)
                    assert not errors, errors
                    page.close()
                    print("OK", width, flush=True)
                finally:
                    proc.terminate()
                    proc.wait(timeout=8)
        browser.close()


if __name__ == "__main__":
    run()
