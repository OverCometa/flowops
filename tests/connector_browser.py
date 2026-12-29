"""Run QA from the shipped launcher, including the separate reference service."""

from pathlib import Path
import os, sys, subprocess, json, time
from playwright.sync_api import sync_playwright, expect

root = Path(__file__).resolve().parents[1]
os.chdir(root)
dg = (root / "app/engine.py").exists()
kg = (root / "fuente-manual.json").exists()
fo = not dg and not kg
axe = Path(os.getenv("AXE", root / "node_modules/axe-core/axe.min.js")).read_text(
    encoding="utf8"
)
out = root / "evidence"
out.mkdir(exist_ok=True)


def journey(browser, w, adapter):
    proc = subprocess.Popen(
        [
            sys.executable,
            "INICIAR.py",
            "--no-browser",
            "--adaptador" if adapter else "--conector",
        ],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        encoding="utf8",
        env={**os.environ, "PYTHONUTF8": "1"},
    )
    try:
        for line in proc.stdout:
            if line.startswith("http://127.0.0.1:"):
                break
        else:
            raise RuntimeError("No se recibió la dirección")
        url = line.strip()
        assert url.endswith("/conector")
        p = browser.new_page(
            viewport={"width": w, "height": 1000 if w == 1440 else 844},
            accept_downloads=True,
        )
        errors = []
        p.on("pageerror", lambda err: errors.append(str(err)))
        urls = []
        p.on("request", lambda req: urls.append(req.url))
        p.goto(url)
        L = p.locator
        S = L("#status")
        expect(L("#cap")).not_to_contain_text("Comprobando")

        def check(stage):
            assert p.evaluate("document.documentElement.scrollWidth<=innerWidth"), stage
            p.evaluate(axe + "\n;void 0")
            issues = p.evaluate(
                """async()=> (await axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa']}})).violations.map(v=>[v.id,v.nodes.map(n=>[n.target,n.failureSummary])])"""
            )
            print(w, stage, "axe", issues, flush=True)
            assert not issues
            if os.getenv("CAPTURE"):
                if w == 1440:
                    p.evaluate("scrollTo(0,0)")
                p.screenshot(path=out / f"api-{stage}-{w}.png")

        def click(button, text):
            L("#" + button).click()
            expect(S).to_contain_text(text, timeout=10000)
            expect(L("#settings")).to_be_enabled()

        def fault(f):
            L("#fault").select_option(f)

        if adapter:
            L("#source").select_option("adapter", timeout=5000)
            click("run", "Confirma")
            L("#consent").check()
            click(
                "run", "Bloqueado" if dg else "Vista previa" if kg else "Ticket creado"
            )
            check("adaptador")
            if dg:
                L("#profile").select_option("simple")
                L("#consent").check()
                click("run", "Bloqueado")
            elif kg:
                L("#consent").check()
                click("apply", "Importación guardada")
            else:
                L("#consent").check()
                click("lookup", "existente")
        else:
            assert L("#external").evaluate("el=>el.disabled && el.matches(':disabled')")
            p.keyboard.press("Tab")
            expect(L("header a")).to_be_focused()
            check("config")
            if dg:
                click("check", "Validación correcta")
                click("run", "Bloqueado")
                expect(L("#evidence")).to_contain_text("15 días")
                check("resultado")
                L("#fix").click()
                expect(L("#download")).to_be_disabled()
                click("run", "Aprobado")
                L("#file").set_input_files(
                    dict(name="lote.json", mimeType="application/json", buffer=b"{")
                )
                expect(S).to_contain_text("Archivo cargado")
                click("check", "JSON UTF-8")
                data = {
                    "cases": [
                        {
                            "id": "bici-4",
                            "question": "¿Dónde está mi bicicleta?",
                            "required": ["andén ñandú"],
                            "mock": {
                                "before": "otro lugar",
                                "after": "Ande\u0301n Ñandú <i>🚲</i>",
                            },
                        }
                    ]
                }
                L("#file").set_input_files(
                    dict(
                        name="lote.json",
                        mimeType="application/json",
                        buffer=json.dumps(data).encode(),
                    )
                )
                expect(S).to_contain_text("Archivo cargado")
                L("#profile").select_option("simple")
                click("run", "Aprobado")
                assert not L("#evidence i").count()
            elif kg:
                click("run", "Vista previa")
                expect(L("#evidence")).to_contain_text("Cubierto → Conflicto")
                check("resultado")
                click("apply", "Importación guardada")
                click("run", "Sin cambios")
                fault("fixed")
                click("run", "Vista previa")
                expect(L("#evidence")).to_contain_text("Conflicto → Cubierto")
                click("apply", "Importación guardada")
            else:
                click("run", "Ticket existente")
                expect(S).to_contain_text("QA-0001")
                check("resultado")
                click("run", "Ticket existente")
                L("#ref").fill("otro")
                click("run", "Conflicto")
                L("#ref").fill("BICI-82")
                L("#key").fill("otro-89")
                fault("uncertain")
                click("run", "Entrega incierta")
                fault("none")
                click("lookup", "Ticket existente")
                expect(S).to_contain_text("QA-0002")
            with p.expect_download() as saved:
                L("#download").click()
            report = json.loads(saved.value.path().read_bytes())
            assert "token" not in report and report["source"] == "mock"
            if dg:
                assert report["comparison"]["improvements"] == 1
            if kg:
                assert report["documents"][0]["version"] == 2
            if fo:
                assert report["ticket"] == "QA-0002"
            fault("invalid")
            click("run", "incierta" if fo else "Formato inválido")
            check("fallo")
            if fo:
                L("#key").fill("recuperado")
            if kg:
                L("#profile").select_option("tienda")
            fault("recover")
            click(
                "run", "Aprobado" if dg else "Vista previa" if kg else "Ticket creado"
            )
            expect(L("#evidence")).to_contain_text("503")
            check("recuperacion")
            p.route(
                "**/api/connector/" + ("run" if dg else "preview" if kg else "send"),
                lambda route: route.abort(),
                times=1,
            )
            click("run", "Sin confirmación")
            expect(L("#download")).to_be_disabled()
            L("header a").click()
            expect(L('a[href="/conector"]')).to_be_visible()
        assert not errors, errors
        assert all(
            x.startswith(url.split("/conector")[0] + "/") or x.startswith("blob:")
            for x in urls
        )
        p.close()
    finally:
        logs, _ = proc.communicate("\n", timeout=15)
        assert (
            proc.returncode == 0
            and "Traceback" not in logs
            and "taller-208" not in logs
        ), logs
    print(w, adapter, "completed", flush=True)


with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path=os.getenv("CHROMIUM"))
    for w in [1440, 390, 320]:
        journey(b, w, False)
    import tempfile, shutil

    with tempfile.TemporaryDirectory() as t:
        folder = Path(t)
        for f in ("adaptador.py", "fuente-manual.json"):
            if Path(f).exists():
                shutil.copy(f, folder)
        svc = subprocess.Popen(
            [sys.executable, "adaptador.py"],
            cwd=folder,
            stdout=subprocess.PIPE,
            text=True,
        )
        try:
            assert "127.0.0.1:" in svc.stdout.readline()
            journey(b, 1440, True)
        finally:
            svc.terminate()
            svc.wait(timeout=10)
    b.close()
