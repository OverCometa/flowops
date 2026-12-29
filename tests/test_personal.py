"""Personal mode payload and idempotency boundaries."""
from test_product import HEAD, Fixture
from fastapi.testclient import TestClient
import app


class Input(Fixture):
    def setUp(self):
        super().setUp()
        self.c = self.enterContext(TestClient(app.app, base_url="http://localhost"))

    def submit(self, note):
        return self.c.post("/api/jobs", headers=HEAD, json=dict(
            id="feria_49", ref="REV088", plan="return", mode="ok", note=note))

    def test_single_line(self):
        for note in ("a\nb", "x\ry", "a" * 241, None):
            self.assertEqual(self.submit(note).status_code, 422)
        self.assertEqual(self.c.get("/api/state").json()["jobs"], [])

    def test_same_note_only(self):
        note = "Á" * 240
        self.assertEqual(self.submit(note).json()["result"], "new")
        self.assertEqual(self.submit(note).json()["result"], "duplicate")
        self.assertEqual(self.submit(note[:-1]).status_code, 409)
        self.assertEqual(self.c.get("/api/jobs/feria_49").json()["note"], note)

