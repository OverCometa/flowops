"""Launch through the wrapper, test each real guided action and exit cleanly."""

from pathlib import Path
import json, os, sys, subprocess
from playwright.sync_api import sync_playwright, expect

root = Path(__file__).resolve().parents[1]
axe = Path(os.getenv("AXE", root / "node_modules/axe-core/axe.min.js")).read_text(
    encoding="utf-8"
)
out = root / "evidence"
out.mkdir(exist_ok=True)
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path=os.getenv("CHROMIUM"))
    for width in [1440, 390, 320]:
        proc = subprocess.Popen(
            [sys.executable, "INICIAR.py", "--no-browser", "--personal"],
            cwd=root,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            text=True,
            encoding="utf-8",
            env={**os.environ, "PYTHONUTF8": "1"},
        )
        try:
            for row in proc.stdout:
                if row.startswith("http://127.0.0.1:"):
                    break
            else:
                raise RuntimeError("No se recibió la dirección de inicio.")
            page = b.new_page(
                viewport={"width": width, "height": 1000 if width > 800 else 844}
            )
            errors = []
            page.on("pageerror", lambda err: errors.append(str(err)))
            page.goto(row.strip())
            page.set_default_timeout(5500)
            L = page.locator

            def capture(step):
                page.evaluate("scrollTo(0,0)")
                assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
                if os.getenv("CAPTURE"):
                    page.screenshot(path=out / f"personal-{step}-{width}.png")
                page.evaluate(axe + "\n; void 0")
                issues = page.evaluate(
                    """async()=> (await axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa']}})).violations.map(v=>[v.id,v.nodes.map(n=>n.target)])"""
                )
                print(width, step, "axe", issues, flush=True)
                assert not issues, issues

            expect(L("#personal")).to_be_visible()
            with page.expect_download() as template:
                L("#template").click()
            assert template.value.path().stat().st_size > 20
            expect(L(".empty")).to_be_visible()

            def upload(buf):
                L("#jobfile").set_input_files(
                    dict(name="ensayo.json", mimeType="application/json", buffer=buf)
                )

            for buf, msg in [
                (b"{", "inválido"),
                (b"{}", "id debe"),
                (b"x" * 8193, "8 KiB"),
                (b'{"id":"abc","ref":"AA","plan":"http"}', "plan debe"),
            ]:
                upload(buf)
                expect(L("#result")).to_contain_text(msg)
            job = dict(
                id="taller-89",
                ref="BICI-056",
                plan="return",
                mode="temporary",
                note="Reparación Ñandú 🚲 <b>ficticia</b>",
            )
            upload(json.dumps(job).encode())
            expect(L("#note")).to_have_value(job["note"])
            expect(L(".empty")).to_be_visible()
            L("#submit").click()
            expect(L("#detail")).to_contain_text(
                "Efecto local confirmado", timeout=8000
            )
            expect(L("#detail")).to_contain_text(job["note"])
            assert L("#detail b").count() == 0
            L("#repeat").click()
            expect(L("#notice")).to_contain_text("Duplicado registrado")
            upload(json.dumps({**job, "note": "otro contenido"}).encode())
            L("#submit").click()
            expect(L("#error")).to_contain_text("otros parámetros")
            capture("bloqueo")
            page.keyboard.press("Escape")
            with page.expect_download() as download:
                L("a[download]").click()
            data = json.loads(download.value.path().read_bytes())
            assert len(data["jobs"]) == 1 and data["jobs"][0]["note"] == job["note"]
            assert data["jobs"][0]["attempt"] == 2 and data["counts"]["duplicates"] == 1
            capture("propio")
            print(width, "blank, new data, template, failure, outcome and download OK")
            assert not errors, errors
            page.close()
        finally:
            proc.communicate("\n", timeout=15)
            assert proc.returncode == 0
    b.close()
