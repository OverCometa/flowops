"""Launch through the wrapper, test each real guided action and exit cleanly."""

from pathlib import Path
import os, sys, subprocess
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
            [sys.executable, "INICIAR.py", "--no-browser"],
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
            page.locator(".row").first.wait_for()
            expect(page.locator("#guide")).to_be_visible()
            for step in range(4):
                if step:
                    page.locator("#execute").focus()
                    page.keyboard.press("Enter")
                    expect(page.locator("#observed")).to_contain_text(
                        f"Paso {step} verificado", timeout=11500
                    )
                page.evaluate("scrollTo(0,0)")
                assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
                if os.getenv("CAPTURE"):
                    page.screenshot(path=out / f"paso-{step}-{width}.png")
                page.evaluate(axe + "\n; void 0")
                issues = page.evaluate(
                    """async()=> (await axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa']}})).violations.map(v=>[v.id,v.nodes.map(n=>n.target)])"""
                )
                print(width, step, "axe", issues, flush=True)
                assert not issues, issues
            page.locator("#execute").click()
            expect(page.locator("#guideCount")).to_contain_text("Paso 1")
            page.locator("#execute").click()
            expect(page.locator("#observed")).to_contain_text(
                "Paso 1 verificado", timeout=8000
            )
            assert not errors, errors
            page.close()
        finally:
            proc.communicate("\n", timeout=15)
            assert proc.returncode == 0
    b.close()
