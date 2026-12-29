from test_product import Fixture, HEAD
from core import connect
from app import app, initialize, enqueue, tick, Job, snapshot
from fastapi.testclient import TestClient
from concurrent.futures import ThreadPoolExecutor
from backup import copy_database
import os


class Recovery(Fixture):
    def setUp(self):
        super().setUp()
        with connect(True) as db:
            initialize(db, False)
            enqueue(db, Job(id="evt", plan="return", ref="RT-44", mode="permanent"), 0)
            tick(db, 0)

    def client(self):
        return self.enterContext(TestClient(app, base_url="http://localhost"))

    def test_reason(self):
        client = self.client()
        r = client.post(
            "/api/jobs/evt/redrive", headers=HEAD, json={"reason": "mapping"}
        )
        self.assertEqual(r.status_code, 200)
        with connect() as db:
            self.assertIn("Ruta corregida", str(snapshot(db)))

    def test_bad_reason(self):
        client = self.client()
        self.assertEqual(
            client.post(
                "/api/jobs/evt/redrive", headers=HEAD, json={"reason": "ABC"}
            ).status_code,
            422,
        )
        self.assertEqual(client.get("/api/jobs/evt").json()["cycle"], 1)

    def test_race_repair(self):
        client = self.client()

        def run(i):
            return client.post(
                "/api/jobs/evt/redrive", headers=HEAD, json={}
            ).status_code

        with ThreadPoolExecutor(4) as pool:
            self.assertEqual(sorted(pool.map(run, range(8))), [200] + [409] * 7)
        with connect() as db:
            self.assertEqual(
                db.execute("SELECT count(*) FROM audit WHERE kind='repair'").fetchone()[
                    0
                ],
                1,
            )

    def test_absent(self):
        self.assertEqual(self.client().get("/api/jobs/absent").status_code, 404)

    def test_bad_extra(self):
        self.assertEqual(
            self.client()
            .post("/api/jobs/evt/redrive", headers=HEAD, json={"extra": "omit"})
            .status_code,
            422,
        )

    def test_copy_during_lost(self):
        src = os.environ["APP_DB"]
        with connect(True) as db:
            enqueue(db, Job(id="lost", ref="ZZ", plan="handoff", mode="lost"), 10)
            tick(db, 10)
        copy_database(src, src + ".bak")
        with self.assertRaises(FileExistsError):
            copy_database(src, src + ".bak")
        os.environ["APP_DB"] = src + ".restore"
        copy_database(src + ".bak", os.environ["APP_DB"])
        with connect(True) as db:
            initialize(db, False)
            self.assertTrue(tick(db, 11))
            self.assertEqual(
                db.execute("SELECT count(*) FROM effects").fetchone()[0], 1
            )
            self.assertEqual(snapshot(db)["jobs"][0]["effect"]["at"], 10)

    def test_identifier_limit(self):
        client = self.client()
        for size, status in [(40, 200), (41, 422)]:
            self.assertEqual(
                client.post(
                    "/api/jobs",
                    headers=HEAD,
                    json=dict(id="x" * size, plan="handoff", ref="ABC", mode="lost"),
                ).status_code,
                status,
            )
