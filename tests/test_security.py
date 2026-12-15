"""Security fixes before the public demo: the shared demo cannot be wiped, its accounts have no built-in password, forwarded
headers are only believed when TRUST_PROXY=1, the Bolna webhook token is compared in constant time and kept out of access logs,
and the invite response is never cached."""
from __future__ import annotations

import io
import logging
import os
import unittest
from unittest import mock

from support import DEMO_PASSWORD, client, sandbox, signed_in

from starlette.requests import Request

from backend.app.core.auth import SHARED_DEMO_BUSINESS, client_ip, limiter, request_is_https
from backend.app.core.db import query_one
from backend.app.services import demo as demo_service
from backend.app.voice import bolna_client  # noqa: F401  (imported so the voice router is fully loaded)


def _request(headers: dict[str, str] | None = None, peer: str = "10.0.0.9", scheme: str = "http") -> Request:
    return Request({
        "type": "http", "method": "GET", "path": "/", "query_string": b"", "scheme": scheme, "server": ("testserver", 80),
        "client": (peer, 5000), "headers": [(k.lower().encode(), v.encode()) for k, v in (headers or {}).items()],
    })


# (method, path, body). Every one is destructive or bulk on the shared demo: replacing all data, changing the settings the
# forecast depends on, managing the team, or placing a call. Normal demo use (recording a payment, editing a party, running a
# scenario) stays allowed; the full classification is in docs/API.md.
GUARDED = [
    ("POST", "/api/data/load-demo", None),
    ("POST", "/api/data/reset", {"confirm": "x"}),
    ("POST", "/api/setup/approve", {"draft_id": "d", "draft_version": 1, "approval": "APPROVE"}),
    ("POST", "/api/setup/csv/approve", {"draft_id": "d", "draft_version": 1, "mode": "replace", "approval": "APPROVE"}),
    ("PUT", "/api/settings/business", {"name": "Hijacked Fabrics"}),
    ("PUT", "/api/settings/money", {"safety_buffer_paise": 100}),
    ("POST", "/api/settings/recurring", {"label": "Rent", "amount_paise": 100000, "day_of_month": 5}),
    ("DELETE", "/api/settings/recurring/nope", None),
    ("POST", "/api/settings/facilities", {"label": "Loan", "approved_limit_paise": 100000, "annual_rate_bps": 1000,
                                          "available_from": "2026-11-01", "repayment_date": "2026-12-01"}),
    ("DELETE", "/api/settings/facilities/nope", None),
    ("POST", "/api/team", {"email": "new.person@example.com", "name": "New Person", "role": "OWNER"}),
    ("DELETE", "/api/team/nope", None),
    ("POST", "/api/voice/calls", {"invoice_id": "nope", "approved": True}),
]


class SharedDemoGuardTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.shared = signed_in("owner@ripple.demo")
        cls.sbx = sandbox()

    def test_every_destructive_route_is_refused_on_the_shared_demo(self):
        for method, path, body in GUARDED:
            with self.subTest(route=f"{method} {path}"):
                response = self.shared.request(method, path, json=body)
                self.assertEqual(response.status_code, 403, response.text)
                self.assertEqual(response.json()["error"]["code"], "SHARED_DEMO_PROTECTED")

    def test_the_same_routes_are_not_refused_for_a_private_sandbox(self):
        for method, path, body in GUARDED:
            with self.subTest(route=f"{method} {path}"):
                response = self.sbx.request(method, path, json=body)
                code = response.json().get("error", {}).get("code") if response.headers.get("content-type", "").startswith("application/json") else None
                self.assertNotEqual(code, "SHARED_DEMO_PROTECTED", response.text)

    def test_shared_demo_keeps_its_data_after_every_refused_call(self):
        before = query_one("SELECT COUNT(*) AS c FROM party WHERE business_id = ?", (SHARED_DEMO_BUSINESS,))["c"]
        for method, path, body in GUARDED:
            self.shared.request(method, path, json=body)
        after = query_one("SELECT COUNT(*) AS c FROM party WHERE business_id = ?", (SHARED_DEMO_BUSINESS,))["c"]
        self.assertEqual(before, after)
        self.assertGreater(after, 0)

    def test_normal_demo_use_stays_allowed_on_the_shared_demo(self):
        self.assertEqual(self.shared.get("/api/today").status_code, 200)
        check = self.shared.post("/api/guard/payment-check", json={"amount_paise": 100000, "date": "2026-10-20"})
        self.assertEqual(check.status_code, 200, check.text)
        created = self.shared.post("/api/parties", json={"kind": "CUSTOMER", "name": "Naidu Textiles", "phone": "9876500002"})
        self.assertEqual(created.status_code, 200, created.text)


class DemoPasswordTests(unittest.TestCase):
    def test_shared_accounts_cannot_sign_in_when_demo_password_is_unset(self):
        c = client()
        c.__enter__()
        env = {k: v for k, v in os.environ.items() if k != "DEMO_PASSWORD"}
        with mock.patch.dict(os.environ, env, clear=True):
            for email in ("owner@ripple.demo", "accountant@ripple.demo", "supervisor@ripple.demo"):
                real_password = c.post("/api/auth/login", json={"email": email, "password": DEMO_PASSWORD})
                self.assertEqual(real_password.status_code, 401, email)
            unknown = c.post("/api/auth/login", json={"email": "nobody@example.com", "password": DEMO_PASSWORD})
            wrong = c.post("/api/auth/login", json={"email": "owner@ripple.demo", "password": "not-it"})
            self.assertEqual(real_password.json(), unknown.json())  # same answer: no account enumeration
            self.assertEqual(real_password.json(), wrong.json())

    def test_empty_demo_password_is_the_same_as_unset(self):
        c = client()
        c.__enter__()
        with mock.patch.dict(os.environ, {"DEMO_PASSWORD": ""}):
            self.assertEqual(c.post("/api/auth/login", json={"email": "owner@ripple.demo", "password": ""}).status_code, 422)
            self.assertEqual(c.post("/api/auth/login", json={"email": "owner@ripple.demo", "password": DEMO_PASSWORD}).status_code, 401)

    def test_sandbox_demo_still_works_without_demo_password(self):
        c = client()
        c.__enter__()
        env = {k: v for k, v in os.environ.items() if k != "DEMO_PASSWORD"}
        with mock.patch.dict(os.environ, env, clear=True):
            response = c.post("/api/auth/demo")
            self.assertEqual(response.status_code, 200, response.text)
            self.assertTrue(response.json()["business"]["is_sandbox"])

    def test_shared_accounts_sign_in_when_demo_password_is_set(self):
        c = client()
        c.__enter__()
        self.assertEqual(c.post("/api/auth/login", json={"email": "owner@ripple.demo", "password": DEMO_PASSWORD}).status_code, 200)

    def test_the_source_has_no_built_in_demo_password(self):
        from pathlib import Path
        root = Path(__file__).resolve().parents[1]
        for path in (root / "backend").rglob("*.py"):
            self.assertNotIn("ripple-demo-2026", path.read_text(encoding="utf-8"), str(path))


class SharedDemoSelfHealTests(unittest.TestCase):
    def _parties(self) -> int:
        return query_one("SELECT COUNT(*) AS c FROM party WHERE business_id = ?", (SHARED_DEMO_BUSINESS,))["c"]

    def test_a_modified_shared_demo_is_restored_and_data_version_only_goes_up(self):
        owner = signed_in("owner@ripple.demo")
        demo_service.reseed_if_modified()
        seeded = self._parties()
        version_before = query_one("SELECT data_version FROM business WHERE id = ?", (SHARED_DEMO_BUSINESS,))["data_version"]
        created = owner.post("/api/parties", json={"kind": "CUSTOMER", "name": "Zaveri Traders", "phone": "9876500000"})
        self.assertEqual(created.status_code, 200, created.text)
        self.assertEqual(self._parties(), seeded + 1)

        self.assertTrue(demo_service.reseed_if_modified())
        row = query_one("SELECT data_version, seeded_data_version FROM business WHERE id = ?", (SHARED_DEMO_BUSINESS,))
        self.assertEqual(self._parties(), seeded)
        self.assertGreater(row["data_version"], version_before)
        self.assertEqual(row["data_version"], row["seeded_data_version"])
        self.assertFalse(demo_service.reseed_if_modified())  # nothing changed since: nothing to do
        self.assertEqual(owner.get("/api/me").status_code, 200)  # signed-in users keep their session

    def test_startup_restores_a_modified_shared_demo_when_self_heal_is_on(self):
        owner = signed_in("owner@ripple.demo")
        demo_service.reseed_if_modified()
        seeded = self._parties()
        owner.post("/api/parties", json={"kind": "CUSTOMER", "name": "Pillai Stores", "phone": "9876500003"})
        self.assertEqual(self._parties(), seeded + 1)
        with mock.patch.dict(os.environ, {"SHARED_DEMO_RESEED_HOURS": "24"}):
            self.assertTrue(demo_service.ensure_seeded())  # what the app does at startup
        self.assertEqual(self._parties(), seeded)

    def test_self_heal_off_leaves_a_modified_demo_alone_at_startup(self):
        owner = signed_in("owner@ripple.demo")
        demo_service.reseed_if_modified()
        owner.post("/api/parties", json={"kind": "CUSTOMER", "name": "Mehra Brothers", "phone": "9876500001"})
        demo_service.stop_reseeder()  # an earlier app startup in this process may have started it
        with mock.patch.dict(os.environ, {"SHARED_DEMO_RESEED_HOURS": "0"}):
            self.assertFalse(demo_service.ensure_seeded())
            demo_service.start_reseeder()
            self.assertIsNone(demo_service._thread)
        self.assertTrue(demo_service.reseed_if_modified())  # clean up for the other tests

    def test_a_missing_shared_demo_is_always_seeded(self):
        signed_in("owner@ripple.demo")
        self.assertIsNotNone(query_one("SELECT id FROM business WHERE id = ?", (SHARED_DEMO_BUSINESS,)))


class ForwardedHeaderTests(unittest.TestCase):
    def setUp(self):
        limiter._hits.clear()

    def test_client_ip_ignores_forwarded_for_when_proxy_is_not_trusted(self):
        with mock.patch.dict(os.environ, {"TRUST_PROXY": "0"}):
            self.assertEqual(client_ip(_request({"X-Forwarded-For": "6.6.6.6"})), "10.0.0.9")

    def test_client_ip_uses_the_right_most_entry_and_ignores_what_the_client_wrote(self):
        with mock.patch.dict(os.environ, {"TRUST_PROXY": "1", "TRUSTED_PROXY_HOPS": "1"}):
            self.assertEqual(client_ip(_request({"X-Forwarded-For": "6.6.6.6, 1.2.3.4"})), "1.2.3.4")
            self.assertEqual(client_ip(_request({"X-Forwarded-For": "1.2.3.4"})), "1.2.3.4")
        with mock.patch.dict(os.environ, {"TRUST_PROXY": "1", "TRUSTED_PROXY_HOPS": "2"}):
            self.assertEqual(client_ip(_request({"X-Forwarded-For": "6.6.6.6, 1.2.3.4, 10.1.1.1"})), "1.2.3.4")

    def test_without_the_header_the_peer_address_is_used(self):
        with mock.patch.dict(os.environ, {"TRUST_PROXY": "1"}):
            self.assertEqual(client_ip(_request()), "10.0.0.9")

    def test_forwarded_proto_is_ignored_when_proxy_is_not_trusted(self):
        with mock.patch.dict(os.environ, {"TRUST_PROXY": "0"}):
            self.assertFalse(request_is_https(_request({"X-Forwarded-Proto": "https"})))
        with mock.patch.dict(os.environ, {"TRUST_PROXY": "1"}):
            self.assertTrue(request_is_https(_request({"X-Forwarded-Proto": "https"})))
            self.assertFalse(request_is_https(_request({"X-Forwarded-Proto": "https, http"})))  # right-most is ours
            self.assertFalse(request_is_https(_request()))

    def _login_attempts(self, c, header_for, count=11):
        statuses = []
        for i in range(count):
            statuses.append(c.post("/api/auth/login", json={"email": f"guess{i}@example.com", "password": "wrong-password"},
                                   headers={"X-Forwarded-For": header_for(i)}).status_code)
        return statuses

    def test_rate_limit_cannot_be_dodged_with_a_forged_header_when_proxy_is_not_trusted(self):
        c = client()
        with mock.patch.dict(os.environ, {"TRUST_PROXY": "0"}):
            statuses = self._login_attempts(c, lambda i: f"9.9.9.{i}")
        self.assertEqual(statuses[:10], [401] * 10)
        self.assertEqual(statuses[10], 429)

    def test_rate_limit_cannot_be_dodged_by_a_forged_left_entry_when_proxy_is_trusted(self):
        c = client()
        with mock.patch.dict(os.environ, {"TRUST_PROXY": "1", "TRUSTED_PROXY_HOPS": "1"}):
            statuses = self._login_attempts(c, lambda i: f"9.9.9.{i}, 203.0.113.7")
        self.assertEqual(statuses[10], 429)

    def test_cookie_and_hsts_follow_trust_proxy(self):
        c = client()
        with mock.patch.dict(os.environ, {"TRUST_PROXY": "0", "COOKIE_SECURE": "auto"}):
            r = c.post("/api/auth/demo", headers={"X-Forwarded-Proto": "https"})
            self.assertNotIn("secure", r.headers["set-cookie"].lower())
            self.assertNotIn("strict-transport-security", r.headers)
        limiter._hits.clear()
        with mock.patch.dict(os.environ, {"TRUST_PROXY": "1", "COOKIE_SECURE": "auto"}):
            r = c.post("/api/auth/demo", headers={"X-Forwarded-Proto": "https"})
            self.assertIn("secure", r.headers["set-cookie"].lower())
            self.assertIn("strict-transport-security", r.headers)

    def test_webhook_source_allowlist_cannot_be_bypassed_with_a_forged_header(self):
        c = client()
        bolna_ip = "13.203.39.153"
        env = {"BOLNA_WEBHOOK_SECRET": "s3cret", "BOLNA_IP_ALLOWLIST": "true"}
        with mock.patch.dict(os.environ, {**env, "TRUST_PROXY": "0"}):
            r = c.post("/webhooks/bolna?token=s3cret", json={}, headers={"X-Forwarded-For": bolna_ip})
            self.assertEqual((r.status_code, r.json()["error"]["code"]), (403, "UNKNOWN_SOURCE"))
        with mock.patch.dict(os.environ, {**env, "TRUST_PROXY": "1", "TRUSTED_PROXY_HOPS": "1"}):
            forged = c.post("/webhooks/bolna?token=s3cret", json={}, headers={"X-Forwarded-For": f"{bolna_ip}, 6.6.6.6"})
            self.assertEqual(forged.status_code, 403)
            genuine = c.post("/webhooks/bolna?token=s3cret", json={}, headers={"X-Forwarded-For": f"6.6.6.6, {bolna_ip}"})
            self.assertEqual(genuine.status_code, 200, genuine.text)

    def test_debug_ip_endpoint_is_off_by_default(self):
        c = client()
        self.assertEqual(c.get("/api/debug/ip").status_code, 404)
        with mock.patch.dict(os.environ, {"RIPPLE_DEBUG_IP": "1", "TRUST_PROXY": "1", "TRUSTED_PROXY_HOPS": "1"}):
            body = c.get("/api/debug/ip", headers={"X-Forwarded-For": "6.6.6.6, 1.2.3.4"}).json()
        self.assertEqual(body["client_ip"], "1.2.3.4")
        self.assertEqual(body["x_forwarded_for"], "6.6.6.6, 1.2.3.4")

    def test_dockerfile_does_not_let_uvicorn_trust_every_sender(self):
        from pathlib import Path
        text = (Path(__file__).resolve().parents[1] / "Dockerfile").read_text(encoding="utf-8")
        cmd = [line for line in text.splitlines() if line.startswith("CMD")][0]
        self.assertNotIn("forwarded-allow-ips", cmd)
        self.assertIn("--no-proxy-headers", cmd)

    def test_no_security_decision_reads_the_raw_peer_address(self):
        from pathlib import Path
        for path in (Path(__file__).resolve().parents[1] / "backend" / "app").rglob("*.py"):
            text = path.read_text(encoding="utf-8")
            if path.name == "auth.py":
                continue  # client_ip itself falls back to the peer address
            if path.name == "main.py":  # the env-gated /api/debug/ip endpoint reports the raw values on purpose
                text = text.replace('"peer": request.client.host', "").replace('request.headers.get("x-forwarded-for")', "").replace('request.headers.get("x-forwarded-proto")', "")
            self.assertNotIn("request.client.host", text, str(path))
            self.assertNotIn('headers.get("x-forwarded', text, str(path))


class WebhookSecretTests(unittest.TestCase):
    def setUp(self):
        self.c = client()
        self.env = mock.patch.dict(os.environ, {"BOLNA_WEBHOOK_SECRET": "s3cret", "BOLNA_IP_ALLOWLIST": "false"})
        self.env.start()
        self.addCleanup(self.env.stop)

    def test_wrong_token_is_refused_and_right_token_is_accepted(self):
        wrong = self.c.post("/webhooks/bolna?token=s3creT", json={})
        self.assertEqual((wrong.status_code, wrong.json()["error"]["code"]), (403, "BAD_WEBHOOK_TOKEN"))
        self.assertEqual(self.c.post("/webhooks/bolna", json={}).status_code, 403)
        self.assertEqual(self.c.post("/webhooks/bolna?token=s3cret", json={}).status_code, 200)

    def test_token_with_non_ascii_characters_is_refused_not_a_server_error(self):
        self.assertEqual(self.c.post("/webhooks/bolna?token=s3cr%C3%A9t", json={}).status_code, 403)

    def test_token_is_compared_in_constant_time(self):
        with mock.patch("backend.app.api.voice_routes.hmac.compare_digest", wraps=__import__("hmac").compare_digest) as compare:
            self.c.post("/webhooks/bolna?token=s3cret", json={})
        compare.assert_called_once()

    def test_the_token_never_reaches_the_access_log(self):
        stream = io.StringIO()
        handler = logging.StreamHandler(stream)
        access = logging.getLogger("uvicorn.access")
        old_level = access.level
        access.setLevel(logging.INFO)
        access.addHandler(handler)
        try:
            access.info('%s - "%s %s HTTP/%s" %d', "10.0.0.1:5000", "POST", "/webhooks/bolna?token=s3cret&x=1", "1.1", 200)
            access.info("plain message with ?token=s3cret in it")
        finally:
            access.removeHandler(handler)
            access.setLevel(old_level)
        logged = stream.getvalue()
        self.assertNotIn("s3cret", logged)
        self.assertIn("token=[redacted]&x=1", logged)


class InviteResponseTests(unittest.TestCase):
    def test_invite_response_is_never_cached_and_the_password_is_not_logged(self):
        c = sandbox()
        with self.assertLogs("ripple", level="DEBUG") as captured:
            logging.getLogger("ripple").info("marker")  # assertLogs fails on zero records
            response = c.post("/api/team", json={"email": "invitee@example.com", "name": "Invitee", "role": "ACCOUNTANT"})
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(response.headers["cache-control"], "no-store")
        password = response.json()["temporary_password"]
        self.assertTrue(password)
        self.assertNotIn(password, "\n".join(captured.output))


if __name__ == "__main__":
    unittest.main()
