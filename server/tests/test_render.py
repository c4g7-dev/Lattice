#!/usr/bin/env python3
"""Tests of the configuration Lattice Server generates (server/lib/render.py and the templates),
and of the doctor's reading of it.

    python3 -m unittest discover -s server/tests -v

Standard library only. Nothing runs: the templates are rendered into a temporary directory.
"""

from __future__ import annotations

import base64
import contextlib
import importlib.machinery
import importlib.util
import io
import json
import os
import re
import shutil
import sys
import tempfile
import unittest
from typing import Dict

SERVER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
TEMPLATES = os.path.join(SERVER, "templates")
sys.path.insert(0, os.path.join(SERVER, "lib"))
import render  # noqa: E402


def load_doctor():
    path = os.path.join(SERVER, "doctor")
    loader = importlib.machinery.SourceFileLoader("lattice_doctor", path)
    spec = importlib.util.spec_from_loader("lattice_doctor", loader)
    module = importlib.util.module_from_spec(spec)
    loader.exec_module(module)
    return module


doctor = load_doctor()

SETTINGS = {
    "DOMAIN": "example.org",
    "MATRIX_HOST": "matrix.example.org",
    "NTFY_ENABLED": "yes",
    "NTFY_HOST": "ntfy.example.org",
    "NTFY_PRIVATE": "no",
}


def rendered(template: str, **settings: str) -> str:
    values = render.derive({**SETTINGS, **settings})
    with open(os.path.join(TEMPLATES, template), encoding="utf-8") as f:
        return render.render_text(f.read(), values, template)


def client_wellknown(**settings: str) -> Dict:
    return json.loads(rendered("wellknown/client.json.tmpl", **settings))


class ClientWellKnown(unittest.TestCase):
    def test_advertises_ntfy_for_the_apps_own_push_connection(self):
        data = client_wellknown()
        self.assertEqual(data["org.lattice.push"], {"ntfy_url": "https://ntfy.example.org"})

    def test_the_url_carries_the_https_port(self):
        data = client_wellknown(HTTPS_PORT="8443")
        self.assertEqual(data["org.lattice.push"], {"ntfy_url": "https://ntfy.example.org:8443"})

    def test_private_ntfy_is_advertised_too(self):
        data = client_wellknown(NTFY_PRIVATE="yes")
        self.assertEqual(data["org.lattice.push"]["ntfy_url"], "https://ntfy.example.org")

    def test_nothing_without_ntfy(self):
        data = client_wellknown(NTFY_ENABLED="no")
        self.assertNotIn("org.lattice.push", data)
        self.assertIn("io.lattice.media", data)

    def test_valid_json_with_every_optional_part_on_or_off(self):
        for ntfy in ("yes", "no"):
            for invites in ("yes", "no"):
                data = client_wellknown(NTFY_ENABLED=ntfy, INVITES_ENABLED=invites)
                self.assertEqual(data["m.homeserver"], {"base_url": "https://matrix.example.org"})
                self.assertEqual("io.lattice.invites" in data, invites == "yes")
                self.assertEqual("org.lattice.push" in data, ntfy == "yes")

    def test_the_url_is_one_the_app_takes(self):
        for port in ("443", "8443"):
            url = client_wellknown(HTTPS_PORT=port)["org.lattice.push"]["ntfy_url"]
            self.assertEqual(doctor.ntfy_url_problem(url), "")


class Ntfy(unittest.TestCase):
    def test_open_server(self):
        text = rendered("ntfy/server.yml.tmpl")
        self.assertIn("auth-default-access: read-write\n", text)
        self.assertNotIn("auth-access:", text)
        self.assertNotIn("enable-login", text)

    def test_private_server_lets_anyone_use_unifiedpush_topics_only(self):
        text = rendered("ntfy/server.yml.tmpl", NTFY_PRIVATE="yes")
        self.assertIn("auth-default-access: deny-all\n", text)
        self.assertIn('auth-access:\n  - "*:up*:read-write"\n', text)
        self.assertNotIn("write-only", text)
        self.assertIn("enable-login: true\n", text)
        entries = [line.strip() for line in text.splitlines() if line.strip().startswith('- "')]
        self.assertEqual(entries, ['- "*:up*:read-write"'])

    def test_rate_limits_stay_in_both_modes(self):
        for private in ("yes", "no"):
            text = rendered("ntfy/server.yml.tmpl", NTFY_PRIVATE=private)
            self.assertIn("visitor-subscriber-rate-limiting: true\n", text)
            self.assertIn('visitor-request-limit-exempt-hosts: "172.31.250.0/24"\n', text)
            self.assertIn("enable-signup: false\n", text)
            self.assertIn('base-url: "https://ntfy.example.org"\n', text)


class WholeInstance(unittest.TestCase):
    """render.py's main() on a fresh instance: every template renders, the files are where the
    well-known server reads them."""

    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="lattice-render-test-")
        shutil.copy(os.path.join(SERVER, "versions.env"), os.path.join(self.dir, "versions.env"))
        # The secrets the installer generates (generate_secrets in lattice-server), made up
        with open(os.path.join(SERVER, "lattice-server"), encoding="utf-8") as f:
            keys = set(re.findall(r"^\s*gen ([A-Z][A-Z0-9_]*) ", f.read(), re.MULTILINE))
        keys |= {key for _name, key in render.SECRET_FILES}
        secrets = {key: "test-secret" for key in sorted(keys)}
        for key in secrets:
            if key.endswith("_B64"):
                secrets[key] = base64.b64encode(b"-----TEST KEY-----\n").decode("ascii")
        self.write_env("secrets.env", secrets)

    def tearDown(self):
        shutil.rmtree(self.dir, ignore_errors=True)

    def write_env(self, name: str, values: Dict[str, str]) -> None:
        with open(os.path.join(self.dir, name), "w", encoding="utf-8") as f:
            f.writelines(f"{k}={v}\n" for k, v in values.items())

    def run_render(self, **settings: str) -> None:
        self.write_env("settings.env", {**SETTINGS, **settings})
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(render.main(["--templates", TEMPLATES, "--instance", self.dir]), 0)

    def read_json(self, rel: str) -> Dict:
        with open(os.path.join(self.dir, rel), encoding="utf-8") as f:
            return json.load(f)

    def test_ntfy_on(self):
        self.run_render(NTFY_PRIVATE="yes")
        data = self.read_json("config/wellknown/matrix/client")
        self.assertEqual(data["org.lattice.push"], {"ntfy_url": "https://ntfy.example.org"})
        with open(os.path.join(self.dir, "config/ntfy/server.yml"), encoding="utf-8") as f:
            self.assertIn('"*:up*:read-write"', f.read())

    def test_ntfy_turned_off_takes_the_key_away(self):
        self.run_render()
        self.assertIn("org.lattice.push", self.read_json("config/wellknown/matrix/client"))
        self.run_render(NTFY_ENABLED="no")
        self.assertNotIn("org.lattice.push", self.read_json("config/wellknown/matrix/client"))


class DoctorNtfyUrl(unittest.TestCase):
    def test_urls_the_app_takes(self):
        for url in ("https://ntfy.example.org", "https://ntfy.example.org/", "https://ntfy.example.org:8443",
                    "HTTPS://ntfy.example.org", "https://[2001:db8::1]:8443"):
            self.assertEqual(doctor.ntfy_url_problem(url), "", url)

    def test_urls_the_app_ignores(self):
        for url in (None, "", 443, ["https://ntfy.example.org"], "http://ntfy.example.org", "ntfy.example.org",
                    "https://ntfy.example.org/ntfy", "https://ntfy.example.org/../x", "https://user@ntfy.example.org",
                    "https://ntfy.example.org?x=1", "https://ntfy.example.org/?", "https://ntfy.example.org#x",
                    "https://ntfy.example.org:notaport", "https:// ntfy.example.org", "https://ntfy.example.org\\x",
                    "https://"):
            self.assertNotEqual(doctor.ntfy_url_problem(url), "", url)

    def test_topics_look_like_unifiedpush_ones(self):
        topic = doctor.unifiedpush_topic()
        self.assertEqual(len(topic), 14)
        self.assertTrue(topic.startswith("up"))
        self.assertTrue(topic.isalnum())
        self.assertNotEqual(topic, doctor.unifiedpush_topic())


class StubHttp:
    """Answers the doctor's requests from a table of URL prefixes; records what it was asked."""

    def __init__(self, answers: Dict[str, tuple]):
        self.answers = answers
        self.urls = []

    def get(self, url, **_kw):
        self.urls.append(url)
        for prefix, (status, body) in self.answers.items():
            if url.startswith(prefix):
                return doctor.Response(status, {"access-control-allow-origin": "*"}, json.dumps(body).encode())
        return doctor.Response(0, {}, b"", "connection refused")


class DoctorPush(unittest.TestCase):
    GATEWAY = {"unifiedpush": {"gateway": "matrix"}}

    def run_push(self, ntfy: str, wellknown: Dict, answers: Dict[str, tuple]):
        args = doctor.argparse.Namespace(domain="example.org", ntfy=ntfy, insecure=False, homeserver=None,
                                         wellknown_port=443, no_federation=False)
        report = doctor.Report(color=False)
        d = doctor.Doctor(args, report)
        d.http = StubHttp({
            "https://example.org/.well-known/matrix/server": (200, {"m.server": "matrix.example.org:443"}),
            "https://example.org/.well-known/matrix/client": (200, wellknown),
            **answers,
        })
        with contextlib.redirect_stdout(io.StringIO()):
            d.wellknown()
            d.push()
        lines = {line["check"]: line["result"] for line in report.lines}
        return lines, d.http.urls

    def ntfy_answers(self, base: str, subscribe_status: int = 200) -> Dict[str, tuple]:
        return {
            f"{base}/_matrix/push/v1/notify": (200, self.GATEWAY),
            f"{base}/v1/health": (200, {"healthy": True}),
            f"{base}/up": (subscribe_status, {"code": 40301, "error": "forbidden"} if subscribe_status != 200 else {}),
        }

    def a_wellknown(self, **extra) -> Dict:
        return {"m.homeserver": {"base_url": "https://matrix.example.org"}, **extra}

    def test_lattice_server_with_its_ntfy_advertised(self):
        lines, urls = self.run_push(
            "https://ntfy.example.org",
            self.a_wellknown(**{"org.lattice.push": {"ntfy_url": "https://ntfy.example.org"}}),
            self.ntfy_answers("https://ntfy.example.org"),
        )
        self.assertEqual(lines[".well-known org.lattice.push"], "PASS")
        self.assertEqual(lines["ntfy Matrix gateway"], "PASS")
        self.assertEqual(lines["ntfy subscription without an account"], "PASS")
        subscription = [u for u in urls if u.startswith("https://ntfy.example.org/up")][0]
        self.assertRegex(subscription, r"^https://ntfy\.example\.org/up[A-Za-z0-9]{12}/json\?poll=1$")

    def test_private_ntfy_which_refuses_phones(self):
        lines, _urls = self.run_push(
            "https://ntfy.example.org",
            self.a_wellknown(**{"org.lattice.push": {"ntfy_url": "https://ntfy.example.org"}}),
            self.ntfy_answers("https://ntfy.example.org", subscribe_status=403),
        )
        self.assertEqual(lines["ntfy subscription without an account"], "FAIL")

    def test_key_missing(self):
        lines, _urls = self.run_push("https://ntfy.example.org", self.a_wellknown(), self.ntfy_answers("https://ntfy.example.org"))
        self.assertEqual(lines[".well-known org.lattice.push"], "WARN")
        self.assertEqual(lines["ntfy Matrix gateway"], "PASS")

    def test_key_names_another_server(self):
        lines, _urls = self.run_push(
            "https://ntfy.example.org",
            self.a_wellknown(**{"org.lattice.push": {"ntfy_url": "https://push.example.net"}}),
            self.ntfy_answers("https://ntfy.example.org"),
        )
        self.assertEqual(lines[".well-known org.lattice.push"], "WARN")

    def test_key_the_app_ignores(self):
        for value in ({"ntfy_url": "http://ntfy.example.org"}, {"ntfy_url": "https://ntfy.example.org/ntfy"}, {}, "x"):
            lines, _urls = self.run_push(
                "https://ntfy.example.org",
                self.a_wellknown(**{"org.lattice.push": value}),
                self.ntfy_answers("https://ntfy.example.org"),
            )
            self.assertEqual(lines[".well-known org.lattice.push"], "FAIL", value)

    def test_without_ntfy_option_the_advertised_server_is_checked(self):
        lines, urls = self.run_push(
            None,
            self.a_wellknown(**{"org.lattice.push": {"ntfy_url": "https://push.example.net/"}}),
            self.ntfy_answers("https://push.example.net"),
        )
        self.assertEqual(lines[".well-known org.lattice.push"], "PASS")
        self.assertEqual(lines["ntfy Matrix gateway"], "PASS")
        self.assertIn("https://push.example.net/_matrix/push/v1/notify", urls)

    def test_no_ntfy_anywhere(self):
        lines, _urls = self.run_push(None, self.a_wellknown(), {})
        self.assertEqual(lines["push server"], "INFO")
        self.assertNotIn("ntfy Matrix gateway", lines)


if __name__ == "__main__":
    unittest.main()
