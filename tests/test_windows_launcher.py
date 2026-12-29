"""Portable checks for Windows launcher contracts. cmd.exe needs native QA."""
from pathlib import Path
import re
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
MODES = {"INICIAR": "", "MIS-EJEMPLOS": " --personal", "CONECTAR": " --conector"}


class LauncherContract(unittest.TestCase):
    def test_three_entry_points(self):
        for name, mode in MODES.items():
            data = (ROOT / (name + "-WINDOWS.cmd")).read_bytes()
            self.assertNotIn(b"\n", data.replace(b"\r\n", b""))
            lines = data.decode("ascii").splitlines()
            self.assertIn('"%selected%" "INICIAR.py"' + mode + " %*", lines)
            self.assertIn('if not "%rc%"=="0" if "%~1"=="" pause', lines)
            self.assertEqual(lines[-1], "exit /b %rc%")

    def test_inventory_and_override(self):
        for name in MODES:
            script = (ROOT / (name + "-WINDOWS.cmd")).read_text()
            self.assertLess(script.index("if defined PYTHON_EXECUTABLE"), script.index("py.exe -0p"))
            self.assertIn('set "candidate=%%J"', script)
            self.assertIn("where.exe $PATH:", script)
            self.assertNotIn("py -3.12", script)
            self.assertNotIn("py.exe -V:", script)
            self.assertNotIn("py install", script)
            self.assertIn('set "rc=2"', script)

    def test_actual_version_predicate(self):
        script = (ROOT / "INICIAR-WINDOWS.cmd").read_text()
        code = re.search(r'-I -S -c "([^"]+)"', script)[1]
        for version, expected in [((3, 12, 16), 0), ((3, 15, 0), 1), ((3, 11, 9), 1)]:
            # Exercise the predicate in an isolated child, with synthetic version tuples.
            fake = "import sys; sys.version_info=" + repr(version) + "; "
            rc = subprocess.run([sys.executable, "-I", "-S", "-c", fake + code]).returncode
            self.assertEqual(rc, expected)

