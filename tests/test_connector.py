import unittest, tempfile, os, json, sqlite3, time
from unittest.mock import patch
from fastapi.testclient import TestClient
from concurrent.futures import ThreadPoolExecutor
from app import app
import bridge as module

mutex = module.lock
HEAD = {"X-Local-UI": "1", "X-DialogGuard": "qa"}
BASE = dict(
    source="mock",
    profile="tickets",
    fault="none",
    key="abc-987",
    ref="ROD-2",
    note="🏔️ Bogotá",
)
ACTION = "send"


class QA(unittest.TestCase):
    def setUp(self):
        d = self.enterContext(tempfile.TemporaryDirectory())
        self.db = d + "/qa.db"
        self.enterContext(
            patch.dict(
                os.environ,
                APP_DB=self.db,
                BLANK_CATALOG="0",
                SEED="1",
                HTTP_PROXY="http://127.0.0.1:1",
                NO_PROXY="",
            )
        )
        self.enterContext(patch.object(module, "enabled", False))
        self.c = self.enterContext(TestClient(app, base_url="http://127.0.0.1"))

    def post(self, action=ACTION, **opts):
        return self.c.post(
            "/api/connector/" + action, headers=HEAD, json={**BASE, **opts}
        )

    def test_default_off(self):
        self.assertFalse(self.c.get("/api/connector").json()["adapter"])
        self.assertIn(
            self.post(source="adapter", consent=True).status_code, [403, 409, 422]
        )
        self.assertEqual(self.post(source="https://invalid.example").status_code, 422)

    def test_reject_other_origin_or_credentials(self):
        for h in (
            {},
            {"Origin": "https://example.invalid", **HEAD},
            {"Authorization": "Bearer dummy", **HEAD},
            {"Host": "example.invalid", **HEAD},
        ):
            r = self.c.post("/api/connector/" + ACTION, headers=h, json=BASE)
            self.assertIn(r.status_code, [403, 400])
            self.assertNotIn("dummy", r.text)

    def test_unknown_and_duplicate_fields(self):
        for v in ("url", "tokenSecret", "headers", "access_key"):
            r = self.post(**{v: "do-not-record"})
            self.assertEqual(r.status_code, 422)
            self.assertNotIn("do-not-record", r.text)
        for raw in (b"\xff", b"{", b'{"source":"mock","source":"adapter"}'):
            r = self.c.post(
                "/api/connector/" + ACTION,
                headers={**HEAD, "Content-Type": "application/json"},
                content=raw,
            )
            self.assertEqual(r.status_code, 422)

    def test_body_limit(self):
        r = self.c.post(
            "/api/connector/" + ACTION,
            content=b"x" * 65537,
            headers={**HEAD, "Content-Type": "application/json"},
        )
        self.assertEqual(r.status_code, 413)

    def test_http_failures(self):
        for fault, reason in (
            ("invalid", "format"),
            ("redirect", "redirect"),
            ("oversize", "oversize"),
            ("timeout", "timeout"),
            ("http", "http"),
        ):
            with self.subTest(fault=fault):
                data = self.post(
                    fault=fault,
                    **(dict(key="test_" + fault) if ACTION == "send" else {}),
                ).json()
                self.assertIn(data["decision"], ["UNCERTAIN", "INCOMPLETE"])
                self.assertIn(reason, [r["status"] for r in data["attempts"]])
                self.assertLessEqual(len(data["attempts"]), 3)
                if fault == "redirect":
                    self.assertEqual(data["attempts"][-1]["http"], 302)

    def test_recover(self):
        r = self.post(fault="recover").json()
        self.assertEqual(r["decision"], "DELIVERED")
        self.assertIn(503, [a["http"] for a in r["attempts"]])

    def test_single_execution(self):
        with ThreadPoolExecutor(2) as pool:
            f = pool.submit(self.post, fault="timeout")
            for i in range(150):
                if mutex.locked():
                    break
                time.sleep(0.01)
            self.assertTrue(mutex.locked())
            self.assertEqual(self.post().status_code, 429)
            self.assertEqual(f.result().status_code, 200)

    def count(self):
        from contextlib import closing

        with closing(sqlite3.connect(self.db + ".tickets")) as db:
            return db.execute("SELECT COUNT(*) FROM tickets").fetchone()[0]

    def test_loss(self):
        first = self.post(fault="lost").json()
        self.assertEqual(first["decision"], "CONFIRMED")
        self.assertEqual([x["method"] for x in first["attempts"]], ["POST", "GET"])
        self.assertEqual(self.post().json()["ticket"], first["ticket"])
        self.assertEqual(self.count(), 1)

    def test_uncertain(self):
        self.assertEqual(self.post(fault="uncertain").json()["decision"], "UNCERTAIN")
        self.assertEqual(self.post("lookup").json()["decision"], "CONFIRMED")
        for opts in [dict(ref="AB"), dict(note="otra"), dict(profile="requests")]:
            r = self.post(**opts).json()
            self.assertEqual(r["decision"], "CONFLICT")
            self.assertEqual(r["attempts"], [])
        self.assertEqual(self.count(), 1)

    def test_absent(self):
        self.assertEqual(self.post("lookup").json()["decision"], "ABSENT")
        self.assertEqual(self.post().json()["decision"], "DELIVERED")
        self.assertEqual(self.count(), 1)

    def test_destination_idempotency(self):
        send = lambda i: module.dispatch(
            "POST", "/qa/tickets", dict(ref="X"), "clave", self.db + ".tickets", "none"
        )[0]
        with ThreadPoolExecutor(5) as pool:
            self.assertEqual(sorted(pool.map(send, range(10))), [200] * 9 + [201])
        self.assertEqual(
            module.dispatch(
                "POST",
                "/qa/tickets",
                dict(ref="Y"),
                "clave",
                self.db + ".tickets",
                "none",
            )[0],
            409,
        )
        self.assertEqual(self.count(), 1)

    def test_mismatch_receipt(self):
        with patch.object(
            module,
            "dispatch",
            return_value=(
                200,
                dict(
                    key="invalid",
                    ticket="XA8",
                    payload={},
                    status="stored",
                    created=False,
                ),
            ),
        ):
            self.assertEqual(self.post().json()["decision"], "CONFLICT")

    def test_adapter_contract_required(self):
        from unittest.mock import AsyncMock

        args = dict(source="adapter", consent=True)
        if ACTION == "run":
            args["suite"] = dict(cases=[dict(BASE["suite"]["cases"][0], mock=None)])
        with patch.object(module, "enabled", True), patch.object(
            module, "verify_contract", new=AsyncMock(return_value=False)
        ) as proof:
            self.assertEqual(self.post(**args).status_code, 409)
            proof.assert_awaited_once()
        with patch.object(module, "enabled", True), patch.object(
            module, "checks_left", 0
        ):
            self.assertEqual(self.post(**args).status_code, 429)
        with patch.object(module, "enabled", True), patch.object(
            module, "remaining", 0
        ):
            self.assertEqual(self.post(**args).status_code, 429)

    def test_reference_boundary(self):
        from adaptador import server, PRODUCT, PORT

        with TestClient(server, base_url=f"http://127.0.0.1:{PORT}") as c:
            head = {"X-QA-Contract": PRODUCT + "/1"}
            self.assertEqual(c.get("/qa/contract").status_code, 403)
            self.assertEqual(c.get("/qa/contract", headers=head).text, PRODUCT + "/1")
            for h in (
                {"Origin": "http://example.invalid"},
                {"Authorization": "Bearer placeholder"},
                {"Host": "untrusted.invalid"},
            ):
                self.assertEqual(
                    c.get("/qa/contract", headers={**head, **h}).status_code, 403
                )
