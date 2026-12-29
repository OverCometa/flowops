import json, os, tempfile, unittest
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import patch
from fastapi import HTTPException
from fastapi.testclient import TestClient
import app as product
from core import connect

HEAD = {"X-Local-UI": "1"}
POST = "/api/jobs"


class Fixture(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        env = patch.dict(os.environ, APP_DB=temp.name + "/demo.db", SEED="0")
        env.start()
        self.addCleanup(env.stop)


class HTTP(Fixture):
    def setUp(self):
        super().setUp()
        self.client = self.enterContext(
            TestClient(product.app, base_url="http://127.0.0.1")
        )

    def send(self, **data):
        return self.client.post(POST, headers=HEAD, json=data)

    def state(self):
        return self.client.get("/api/state").json()

    def test_health(self):
        self.assertEqual(self.client.get("/health").json()["status"], "ok")

    def test_csp(self):
        self.assertIn(
            "frame-ancestors 'none'",
            self.client.get("/").headers["Content-Security-Policy"],
        )

    def test_attachment(self):
        r = self.client.get("/api/report")
        self.assertIn("attachment", r.headers["content-disposition"])
        self.assertEqual(r.json()["counts"], self.state()["counts"])

    def test_bad_origin(self):
        self.assertEqual(
            self.client.post(
                POST, json={}, headers={**HEAD, "origin": "https://example.invalid"}
            ).status_code,
            403,
        )

    def test_missing_header(self):
        self.assertEqual(self.client.post(POST, json={}).status_code, 403)

    def test_host(self):
        self.assertEqual(
            self.client.get("/", headers={"host": "example.invalid"}).status_code, 400
        )

    def test_invalid_body(self):
        r = self.send(secret="discard-me")
        self.assertEqual(422, r.status_code)
        self.assertNotIn("discard-me", r.text)

    def test_size(self):
        self.assertEqual(self.send(body="x" * 33000).status_code, 413)

    def test_no_store(self):
        self.assertEqual(
            self.client.get("/api/state").headers["Cache-Control"], "no-store"
        )

    def test_rejected_identifier(self):
        self.assertEqual(
            self.send(id="bad id", ref="test", plan="return", mode="ok").status_code,
            422,
        )

    def test_duplicate_and_conflict(self):
        data = dict(id="test", ref="AB", mode="ok", plan="handoff")
        self.assertEqual(self.send(**data).json()["result"], "new")
        self.assertEqual(self.send(**data).json()["result"], "duplicate")
        self.assertEqual(self.send(**{**data, "ref": "CD"}).status_code, 409)
        state = self.state()
        self.assertEqual(len(state["jobs"]), 1)
        self.assertEqual(state["counts"]["duplicates"], 1)
        self.assertIn("conflict", [e["kind"] for e in state["jobs"][0]["events"]])

    def test_bad_repair(self):
        self.assertEqual(
            self.client.post(
                POST + "/unknown/redrive", headers=HEAD, json={}
            ).status_code,
            409,
        )

    def test_concurrent_identical(self):
        def send(i):
            return self.send(id="same", ref="RR", plan="handoff", mode="ok").json()[
                "result"
            ]

        with ThreadPoolExecutor(6) as pool:
            outcomes = list(pool.map(send, range(18)))
        self.assertEqual(outcomes.count("new"), 1)
        self.assertEqual(outcomes.count("duplicate"), 17)
        self.assertEqual(len(self.state()["jobs"]), 1)


class Transitions(unittest.TestCase):
    def test_delay(self):
        self.assertEqual(
            [product.transition("exhaust", n, 1)[1] for n in (1, 2, 3)], [1, 2, None]
        )

    def test_hard_failure(self):
        self.assertEqual(product.transition("permanent", 1, 1)[0], "dead")

    def test_temporary(self):
        self.assertEqual(product.transition("temporary", 2, 1)[0], "done")

    def test_repaired(self):
        self.assertEqual(product.transition("exhaust", 1, 2)[0], "done")


class Engine(Fixture):
    def start(self, mode="ok", plan="handoff"):
        with connect(True) as db:
            product.initialize(db, False)
            product.enqueue(
                db, product.Job(id="evt", ref="A1", mode=mode, plan=plan), 10
            )

    def step(self, t):
        with connect(True) as db:
            return product.tick(db, t)

    def current(self):
        with connect() as db:
            return product.snapshot(db)["jobs"][0]

    def test_idle(self):
        self.start()
        self.assertFalse(self.step(9))

    def test_not_before(self):
        self.start("temporary")
        self.step(10)
        self.assertFalse(self.step(10.999))
        self.assertTrue(self.step(11))
        self.assertEqual(self.current()["attempt"], 2)

    def test_lost_ack_restart(self):
        self.start("lost")
        self.step(10)
        self.assertEqual(self.current()["effect"]["at"], 10)
        self.assertEqual(self.current()["state"], "waiting")
        with connect(True) as db:
            product.initialize(db, True)
        self.step(11)
        row = self.current()
        self.assertEqual(row["state"], "done")
        self.assertEqual(row["effect"]["at"], 10)
        self.assertEqual(
            [
                (e["attempt"], e["kind"])
                for e in row["events"]
                if e["kind"] in ("waiting", "done")
            ],
            [(1, "waiting"), (2, "done")],
        )
        with connect() as db:
            self.assertEqual(
                db.execute("SELECT count(*) FROM effects").fetchone()[0], 1
            )

    def test_roll_back(self):
        self.start()
        with self.assertRaises(RuntimeError):
            with connect(True) as db:
                product.tick(db, 10)
                raise RuntimeError
        self.assertIsNone(self.current()["effect"])
        self.assertEqual(len(self.current()["events"]), 1)
        self.assertTrue(self.step(10))

    def test_permanent(self):
        self.start("permanent")
        self.step(10)
        self.assertFalse(self.step(100))
        self.assertIsNone(self.current()["effect"])

    def test_limit(self):
        self.start("exhaust")
        for t in (10, 11, 13):
            self.assertTrue(self.step(t))
        self.assertFalse(self.step(20))
        self.assertEqual(self.current()["state"], "dead")
        self.assertEqual(self.current()["attempt"], 3)

    def test_manual(self):
        self.start("permanent")
        self.step(10)
        with connect(True) as db:
            product.redrive(db, "evt", 11)
        with self.assertRaises(HTTPException), connect(True) as db:
            product.redrive(db, "evt", 12)
        self.assertTrue(self.step(12))
        self.assertEqual(self.current()["cycle"], 2)
        self.assertIsNotNone(self.current()["effect"])

    def test_route(self):
        self.start(plan="return")
        self.step(10)
        self.assertIn("solicitud", self.current()["effect"]["result"])

    def test_competing_workers(self):
        self.start()
        with ThreadPoolExecutor(4) as pool:
            self.assertEqual(sum(pool.map(self.step, [10] * 4)), 1)
        self.assertEqual(self.current()["attempt"], 1)
