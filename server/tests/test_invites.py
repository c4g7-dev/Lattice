#!/usr/bin/env python3
"""Tests of Lattice Server's invite service (server/invites/lattice_invites.py).

    python3 -m unittest discover -s server/tests -v

Standard library only. The service runs in-process on a free port, against a fake homeserver:
a small HTTP server that answers the client-server API the helper account uses (as the
application service), the federation OpenID endpoint and .well-known/matrix/server.
"""

from __future__ import annotations

import hashlib
import http.client
import json
import logging
import os
import re
import sys
import tempfile
import threading
import unittest
import urllib.error
import urllib.parse
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any, Dict, Optional

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "invites"))
import lattice_invites as inv  # noqa: E402

logging.disable(logging.CRITICAL)  # the service logs what it does; the tests check it instead

AS_TOKEN = "as-secret"
HS_TOKEN = "hs-secret"
DOMAIN = "example.org"
BOT = f"@lattice-invites:{DOMAIN}"
ADA, BOB, CAROL, DAVE, ERIN = (f"@{n}:{DOMAIN}" for n in ("ada", "bob", "carol", "dave", "erin"))
SPACE = "!space:example.org"
START = 1_764_950_000_000


class Clock:
    def __init__(self) -> None:
        self.now = START

    def __call__(self) -> int:
        return self.now

    def advance(self, ms: int) -> None:
        self.now += ms


# --------------------------------------------------------------------------------------------
# The fake homeserver


class Room:
    def __init__(self, room_id: str, creator: str, room_type: Optional[str], version: str):
        content: Dict[str, Any] = {"room_version": version}
        if room_type:
            content["type"] = room_type
        self.create = {"type": "m.room.create", "state_key": "", "sender": creator, "room_id": room_id,
                       "content": content}
        self.state: Dict[tuple, Dict[str, Any]] = {}
        self.members: Dict[str, str] = {}
        self.bot_was_joined = False


class FakeHomeserver:
    def __init__(self, server_name: str):
        self.server_name = server_name
        self.rooms: Dict[str, Room] = {}
        self.openid: Dict[str, str] = {}
        self.userinfo_calls = 0
        self.access: Dict[str, str] = {}  # Matrix access tokens of people (the helper's is AS_TOKEN)
        self.whoami_calls = 0
        self.whoami_failure: Optional[tuple] = None
        self.registered = False
        self.displayname: Optional[str] = None
        self.service_url: Optional[str] = None
        self.hs_token_for_ping = HS_TOKEN
        self.wellknown: Optional[Dict[str, Any]] = None
        self.invites: list = []
        self.joins: list = []
        self.forgotten: list = []
        self.invite_failure: Optional[tuple] = None
        self.lock = threading.Lock()
        fake = self

        class H(BaseHTTPRequestHandler):
            def log_message(self, *args: Any) -> None:
                pass

            def _serve(self) -> None:
                size = int(self.headers.get("Content-Length") or 0)
                body = json.loads(self.rfile.read(size) or b"null") if size else None
                status, data = fake.dispatch(self.command, self.path, self.headers, body)
                raw = json.dumps(data).encode()
                self.send_response(status)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(raw)))
                self.end_headers()
                self.wfile.write(raw)

            do_GET = do_POST = do_PUT = do_DELETE = _serve

        self.httpd = ThreadingHTTPServer(("127.0.0.1", 0), H)
        self.httpd.daemon_threads = True
        self.port = self.httpd.server_address[1]
        self.url = f"http://127.0.0.1:{self.port}"
        self.thread = threading.Thread(target=self.httpd.serve_forever, args=(0.05,), daemon=True)

    def start(self) -> "FakeHomeserver":
        self.thread.start()
        return self

    def stop(self) -> None:
        self.httpd.shutdown()
        self.httpd.server_close()

    # --- set-up helpers
    def add_room(self, room_id: str, creator: str, *, members: Dict[str, str], users: Dict[str, int],
                 invite: int = 0, state_default: int = 50, room_type: Optional[str] = "m.space",
                 version: str = "10", name: Optional[str] = None, topic: Optional[str] = None,
                 power_levels: bool = True) -> Room:
        room = Room(room_id, creator, room_type, version)
        room.members.update(members)
        room.bot_was_joined = members.get(BOT) == "join"
        if power_levels:
            room.state[("m.room.power_levels", "")] = {"users": dict(users), "users_default": 0,
                                                       "invite": invite, "state_default": state_default}
        if name is not None:
            room.state[("m.room.name", "")] = {"name": name}
        if topic is not None:
            room.state[("m.room.topic", "")] = {"topic": topic}
        self.rooms[room_id] = room
        return room

    def level(self, room: Room, user: str) -> float:
        return inv.user_level(room.create, room.state.get(("m.room.power_levels", "")), user)

    # --- the API
    def dispatch(self, method: str, target: str, headers: Any, body: Any) -> tuple:
        parts = urllib.parse.urlsplit(target)
        path, query = parts.path, urllib.parse.parse_qs(parts.query)
        seg = [urllib.parse.unquote(s) for s in path.strip("/").split("/")]
        if path == "/.well-known/matrix/server":
            return (200, self.wellknown) if self.wellknown else (404, {"errcode": "M_NOT_FOUND"})
        if path == "/_matrix/federation/v1/openid/userinfo":
            with self.lock:
                self.userinfo_calls += 1
            user = self.openid.get((query.get("access_token") or [""])[0])
            if user:
                return 200, {"sub": user}
            return 401, {"errcode": "M_UNKNOWN_TOKEN", "error": "Access Token unknown or expired"}
        auth = headers.get("Authorization") or ""
        if path == "/_matrix/client/v3/account/whoami" and auth != f"Bearer {AS_TOKEN}":
            with self.lock:
                self.whoami_calls += 1
            if self.whoami_failure:
                return self.whoami_failure
            user = self.access.get(auth[7:]) if auth.startswith("Bearer ") else None
            if user:
                return 200, {"user_id": user, "device_id": "DEVICE", "is_guest": False}
            return 401, {"errcode": "M_UNKNOWN_TOKEN", "error": "Invalid access token passed."}
        if auth != f"Bearer {AS_TOKEN}":
            return 401, {"errcode": "M_UNKNOWN_TOKEN", "error": "Invalid access token"}
        if seg[:3] != ["_matrix", "client", "v3"] and seg[:3] != ["_matrix", "client", "v1"]:
            return 404, {"errcode": "M_UNRECOGNIZED"}
        seg = seg[3:]
        if seg == ["register"] and method == "POST":
            if body.get("type") != "m.login.application_service" or body.get("username") != "lattice-invites":
                return 400, {"errcode": "M_EXCLUSIVE"}
            if self.registered:
                return 400, {"errcode": "M_USER_IN_USE", "error": "User ID already taken."}
            self.registered = True
            return 200, {"user_id": BOT}
        if seg == ["account", "whoami"]:
            return 200, {"user_id": BOT}
        if seg[:1] == ["profile"] and seg[2:] == ["displayname"] and method == "PUT":
            self.displayname = body.get("displayname")
            return 200, {}
        if seg[:1] == ["appservice"] and seg[2:] == ["ping"] and method == "POST":
            if not self.service_url:
                return 400, {"errcode": "M_URL_NOT_SET"}
            req = urllib.request.Request(self.service_url + "/_matrix/app/v1/ping", method="POST",
                                         data=b"{}", headers={"Authorization": f"Bearer {self.hs_token_for_ping}",
                                                              "Content-Type": "application/json"})
            try:
                with urllib.request.urlopen(req, timeout=5):
                    return 200, {"duration_ms": 3}
            except urllib.error.HTTPError as e:
                e.close()
                return 502, {"errcode": "M_BAD_STATUS", "error": "The application service returned an error"}
            except Exception:
                return 502, {"errcode": "M_BAD_STATUS", "error": "The application service returned an error"}
        if seg[:1] == ["join"] and method == "POST":
            room = self.rooms.get(seg[1])
            if room is None or room.members.get(BOT) not in ("invite", "join"):
                return 403, {"errcode": "M_FORBIDDEN", "error": "You are not invited to this room."}
            self.joins.append((seg[1], query.get("server_name"), query.get("via")))
            room.members[BOT] = "join"
            room.bot_was_joined = True
            return 200, {"room_id": seg[1]}
        if seg[:1] != ["rooms"] or len(seg) < 3:
            return 404, {"errcode": "M_UNRECOGNIZED"}
        room = self.rooms.get(seg[1])
        action = seg[2]
        if room is None:
            return 403, {"errcode": "M_FORBIDDEN", "error": "You are not in this room"}
        if action == "leave":
            room.members[BOT] = "leave"
            return 200, {}
        if action == "forget":
            self.forgotten.append(seg[1])
            return 200, {}
        if room.members.get(BOT) != "join" and not (action == "state" and room.bot_was_joined):
            return 403, {"errcode": "M_FORBIDDEN", "error": f"User {BOT} not in room {seg[1]}"}
        if action == "state" and method == "GET":
            etype = seg[3]
            key = seg[4] if len(seg) > 4 else ""
            if etype == "m.room.create":
                return 200, (room.create if query.get("format") == ["event"] else room.create["content"])
            if etype == "m.room.member":
                m = room.members.get(key)
                return (200, {"membership": m}) if m else (404, {"errcode": "M_NOT_FOUND"})
            content = room.state.get((etype, key))
            return (200, content) if content is not None else (404, {"errcode": "M_NOT_FOUND"})
        if action == "joined_members":
            return 200, {"joined": {u: {} for u, m in room.members.items() if m == "join"}}
        if action == "invite" and method == "POST":
            if self.invite_failure:
                return self.invite_failure
            target = body["user_id"]
            power = room.state.get(("m.room.power_levels", ""))
            if self.level(room, BOT) < inv.required_level(power, "invite"):
                return 403, {"errcode": "M_FORBIDDEN", "error": "You don't have permission to invite users"}
            if room.members.get(target) == "ban":
                return 403, {"errcode": "M_FORBIDDEN", "error": f"{target} is banned from the room"}
            if room.members.get(target) == "join":
                return 403, {"errcode": "M_FORBIDDEN", "error": f"{target} is already in the room."}
            room.members[target] = "invite"
            self.invites.append((seg[1], target, body.get("reason")))
            return 200, {}
        return 404, {"errcode": "M_UNRECOGNIZED"}


# --------------------------------------------------------------------------------------------
# Harness


class Base(unittest.TestCase):
    federation = True
    allow_private = True

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.clock = Clock()
        self.home = FakeHomeserver(DOMAIN).start()
        self.remote = FakeHomeserver("remote").start()
        for user in (ADA, BOB, CAROL, DAVE, ERIN):
            self.home.openid["tok-" + user[1:].split(":")[0]] = user
            self.home.access["acc-" + user[1:].split(":")[0]] = user
        self.cfg = inv.Config(DOMAIN, self.home.url, AS_TOKEN, HS_TOKEN, "https://matrix.example.org/invite/",
                              os.path.join(self.tmp.name, "invites.sqlite3"), federation=self.federation,
                              federation_scheme="http", wellknown_port=self.remote.port,
                              allow_private_servers=self.allow_private)
        self.svc = inv.Service(self.cfg, clock=self.clock)
        self.server = inv.make_server(self.svc, "127.0.0.1", 0)
        self.port = self.server.server_address[1]
        threading.Thread(target=self.server.serve_forever, args=(0.05,), daemon=True).start()
        self.home.service_url = f"http://127.0.0.1:{self.port}"
        self.svc.start(maintenance=False)
        self.space = self.home.add_room(
            SPACE, ADA, members={ADA: "join", BOB: "join", BOT: "join", ERIN: "ban"},
            users={ADA: 100}, name="Harbour", topic="Boats and tea")

    def tearDown(self) -> None:
        self.svc.stop()
        self.server.shutdown()
        self.server.server_close()
        self.home.stop()
        self.remote.stop()
        self.svc.store.db.close()
        self.tmp.cleanup()

    def call(self, method: str, path: str, body: Any = None, user: Optional[str] = None,
             server: str = DOMAIN, token: Optional[str] = None, raw: Optional[bytes] = None,
             headers: Optional[Dict[str, str]] = None, prefix: str = inv.API_PREFIX, openid: bool = False):
        """An API call. With a user or token it authenticates as the apps do: with the Matrix
        access token for managing links, with an OpenID token and the server name (openid=True)
        for redeeming."""
        hdrs = dict(headers or {})
        if user is not None or token is not None:
            if openid:
                hdrs["Authorization"] = "Bearer " + (token or "tok-" + user[1:].split(":")[0])
                hdrs["X-Matrix-Server-Name"] = server
            else:
                hdrs["Authorization"] = "Bearer " + (token or "acc-" + user[1:].split(":")[0])
        data = raw
        if body is not None:
            data = json.dumps(body).encode()
            hdrs["Content-Type"] = "application/json"
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=10)
        conn.request(method, prefix + path, body=data, headers=hdrs)
        resp = conn.getresponse()
        payload = resp.read()
        conn.close()
        ctype = resp.getheader("Content-Type") or ""
        parsed = json.loads(payload) if ctype.startswith("application/json") and payload else payload.decode()
        return resp.status, parsed, resp

    def create(self, user: str = ADA, expires: Optional[int] = 604800, uses: Optional[int] = None,
               space: str = SPACE) -> Dict[str, Any]:
        status, data, _ = self.call("POST", f"/v1/spaces/{urllib.parse.quote(space)}/links",
                                    {"expires_in_s": expires, "max_uses": uses}, user=user)
        self.assertEqual(status, 201, data)
        return data

    def redeem(self, code: str, user: str, ip: str = "203.0.113.1", **kw):
        return self.call("POST", f"/v1/links/{code}/redeem", user=user, headers={"X-Real-Ip": ip}, openid=True, **kw)

    def transaction(self, txn: str, events: list, token: str = HS_TOKEN):
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=10)
        conn.request("PUT", f"/_matrix/app/v1/transactions/{txn}", body=json.dumps({"events": events}),
                     headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"})
        resp = conn.getresponse()
        data = json.loads(resp.read())
        conn.close()
        self.svc.events.join()
        return resp.status, data

    def assertError(self, result, status: int, errcode: str, reason: Optional[str] = None) -> None:
        got_status, data, _ = result
        self.assertEqual((got_status, data.get("errcode")), (status, errcode), data)
        self.assertIsInstance(data.get("error"), str)
        if reason is not None:
            self.assertEqual(data.get("reason"), reason)


# --------------------------------------------------------------------------------------------
# Tests


class InfoTests(Base):
    def test_info(self):
        status, data, resp = self.call("GET", "/v1/info")
        self.assertEqual(status, 200)
        self.assertEqual(data, {"version": 1, "bot_user_id": BOT, "link_base": "https://matrix.example.org/invite/"})
        self.assertEqual(resp.getheader("Access-Control-Allow-Origin"), "*")

    def test_cors_preflight(self):
        status, _, resp = self.call("OPTIONS", f"/v1/spaces/{SPACE}/links")
        self.assertEqual(status, 204)
        self.assertEqual(resp.getheader("Access-Control-Allow-Origin"), "*")
        allowed = resp.getheader("Access-Control-Allow-Headers")
        for header in ("Authorization", "Content-Type", "X-Matrix-Server-Name"):
            self.assertIn(header, allowed)
        self.assertIn("DELETE", resp.getheader("Access-Control-Allow-Methods"))

    def test_unknown_endpoint(self):
        self.assertError(self.call("GET", "/v1/nothing"), 404, "M_NOT_FOUND")
        self.assertError(self.call("GET", "/v2/info"), 404, "M_NOT_FOUND")


class CreateTests(Base):
    def test_link_object(self):
        link = self.create(expires=604800, uses=10)
        self.assertRegex(link["code"], "^[ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz23456789]{8}$")
        self.assertEqual(link, {
            "code": link["code"], "url": "https://matrix.example.org/invite/" + link["code"], "space_id": SPACE,
            "created_by": ADA, "created_at": START, "expires_at": START + 604800 * 1000, "max_uses": 10, "uses": 0})

    def test_codes_differ(self):
        codes = {self.create()["code"] for _ in range(10)}
        self.assertEqual(len(codes), 10)

    def test_no_limits(self):
        link = self.create(expires=None, uses=None)
        self.assertIsNone(link["expires_at"])
        self.assertIsNone(link["max_uses"])
        status, data, _ = self.call("POST", f"/v1/spaces/{SPACE}/links", {}, user=ADA)
        self.assertEqual((status, data["expires_at"], data["max_uses"]), (201, None, None))

    def test_every_allowed_value(self):
        for seconds in (1800, 3600, 21600, 43200, 86400, 604800):
            self.assertEqual(self.create(expires=seconds)["expires_at"], START + seconds * 1000)
        for uses in (1, 5, 10, 25, 50, 100):
            self.assertEqual(self.create(uses=uses)["max_uses"], uses)

    def test_bad_values(self):
        path = f"/v1/spaces/{SPACE}/links"
        for bad in (0, -1, 1, 100, 1799, 604801, 1209600, "3600", 3600.0, True, [3600], {"s": 1}):
            self.assertError(self.call("POST", path, {"expires_in_s": bad, "max_uses": None}, user=ADA),
                             400, "M_BAD_JSON")
        for bad in (0, -1, 2, 7, 101, 1000, "5", 5.0, True, False):
            self.assertError(self.call("POST", path, {"expires_in_s": None, "max_uses": bad}, user=ADA),
                             400, "M_BAD_JSON")
        for raw in (b"not json", b"[]", b"3600", b"", b"\xff\xfe"):
            self.assertError(self.call("POST", path, raw=raw, user=ADA), 400, "M_BAD_JSON")
        self.assertEqual(self.svc.store.count(), 0)

    def test_needs_authentication(self):
        path = f"/v1/spaces/{SPACE}/links"
        self.assertError(self.call("POST", path, {}), 401, "M_MISSING_TOKEN")
        self.assertError(self.call("POST", path, {}, headers={"Authorization": "Basic acc-ada"}),
                         401, "M_MISSING_TOKEN")
        self.assertError(self.call("POST", path, {}, token="wrong"), 401, "M_UNKNOWN_TOKEN")
        self.assertEqual(self.svc.store.count(), 0)

    def test_bot_must_be_in_space_and_may_invite(self):
        self.space.members[BOT] = "leave"
        self.assertError(self.call("POST", f"/v1/spaces/{SPACE}/links", {}, user=ADA), 409, "LATTICE_BOT_NOT_IN_SPACE")
        self.assertError(self.call("GET", f"/v1/spaces/{SPACE}/links", user=ADA), 409, "LATTICE_BOT_NOT_IN_SPACE")
        self.space.members[BOT] = "join"
        self.space.state[("m.room.power_levels", "")]["invite"] = 50
        self.assertError(self.call("POST", f"/v1/spaces/{SPACE}/links", {}, user=ADA), 409, "LATTICE_BOT_NOT_IN_SPACE")
        self.space.state[("m.room.power_levels", "")]["users"][BOT] = 50
        self.create()

    def test_unknown_room(self):
        self.assertError(self.call("POST", "/v1/spaces/!nowhere:example.org/links", {}, user=ADA),
                         409, "LATTICE_BOT_NOT_IN_SPACE")
        self.assertError(self.call("POST", "/v1/spaces/nonsense/links", {}, user=ADA), 404, "M_NOT_FOUND")

    def test_requester_must_be_member_with_invite_power(self):
        self.assertError(self.call("POST", f"/v1/spaces/{SPACE}/links", {}, user=CAROL), 403, "M_FORBIDDEN")
        self.create(user=BOB)  # invite level 0: every member may invite
        self.space.state[("m.room.power_levels", "")]["invite"] = 50
        self.space.state[("m.room.power_levels", "")]["users"][BOT] = 50
        self.assertError(self.call("POST", f"/v1/spaces/{SPACE}/links", {}, user=BOB), 403, "M_FORBIDDEN")
        self.assertError(self.call("GET", f"/v1/spaces/{SPACE}/links", user=BOB), 403, "M_FORBIDDEN")
        self.create(user=ADA)

    def test_room_version_12_creator(self):
        room = self.home.add_room("!v12", ADA, members={ADA: "join", BOT: "join"}, users={}, invite=50,
                                  version="12")
        room.state[("m.room.power_levels", "")]["users"][BOT] = 50
        self.create(space="!v12")  # Ada is not in the users list, but created the room

    def test_no_power_levels_event(self):
        self.home.add_room("!old:example.org", ADA, members={ADA: "join", BOB: "join", BOT: "join"}, users={},
                           power_levels=False)
        self.create(space="!old:example.org")
        self.create(user=BOB, space="!old:example.org")

    def test_only_spaces(self):
        self.home.add_room("!chat:example.org", ADA, members={ADA: "join", BOT: "join"}, users={ADA: 100},
                           room_type=None)
        self.assertError(self.call("POST", "/v1/spaces/!chat:example.org/links", {}, user=ADA),
                         409, "LATTICE_BOT_NOT_IN_SPACE")

    def test_rate_limit_20_an_hour(self):
        for _ in range(20):
            self.create()
            self.clock.advance(1000)
        result = self.call("POST", f"/v1/spaces/{SPACE}/links", {}, user=ADA)
        self.assertError(result, 429, "M_LIMIT_EXCEEDED")
        self.assertEqual(result[1]["retry_after_ms"], 3600_000 - 20_000)
        self.create(user=BOB)  # per user
        self.clock.advance(3600_000 - 20_000)
        self.create()


class ListTests(Base):
    def test_active_newest_first(self):
        old = self.create()
        self.clock.advance(1000)
        short = self.create(expires=1800)
        self.clock.advance(1000)
        single = self.create(expires=None, uses=1)
        self.clock.advance(1000)
        revoked = self.create()
        self.clock.advance(1000)
        new = self.create(user=BOB)
        self.assertEqual(self.call("DELETE", f"/v1/links/{revoked['code']}", user=ADA)[0], 200)
        self.assertEqual(self.redeem(single["code"], CAROL)[0], 200)
        status, data, _ = self.call("GET", f"/v1/spaces/{SPACE}/links", user=ADA)
        self.assertEqual(status, 200)
        self.assertEqual([l["code"] for l in data["links"]], [new["code"], short["code"], old["code"]])
        self.clock.advance(1800 * 1000)
        _, data, _ = self.call("GET", f"/v1/spaces/{SPACE}/links", user=BOB)
        self.assertEqual([l["code"] for l in data["links"]], [new["code"], old["code"]])
        self.assertEqual(data["links"][0], {**new, "uses": 0})

    def test_other_spaces_are_separate(self):
        self.home.add_room("!other:example.org", ADA, members={ADA: "join", BOT: "join"}, users={ADA: 100})
        self.create(space="!other:example.org")
        _, data, _ = self.call("GET", f"/v1/spaces/{SPACE}/links", user=ADA)
        self.assertEqual(data["links"], [])


class RevokeTests(Base):
    def test_creator_revokes(self):
        link = self.create(user=BOB)
        status, data, _ = self.call("DELETE", f"/v1/links/{link['code']}", user=BOB)
        self.assertEqual((status, data), (200, {}))
        self.assertError(self.call("GET", f"/v1/links/{link['code']}"), 410, "LATTICE_INVITE_INVALID", "revoked")
        self.assertError(self.redeem(link["code"], CAROL), 410, "LATTICE_INVITE_INVALID", "revoked")
        self.assertEqual(self.call("DELETE", f"/v1/links/{link['code']}", user=BOB)[0], 200)  # again: no harm

    def test_state_default_revokes_others(self):
        link = self.create(user=BOB)
        self.assertEqual(self.call("DELETE", f"/v1/links/{link['code']}", user=ADA)[0], 200)

    def test_others_may_not(self):
        link = self.create(user=ADA)
        self.assertError(self.call("DELETE", f"/v1/links/{link['code']}", user=BOB), 403, "M_FORBIDDEN")
        self.assertError(self.call("DELETE", f"/v1/links/{link['code']}", user=CAROL), 403, "M_FORBIDDEN")
        self.assertError(self.call("DELETE", f"/v1/links/{link['code']}"), 401, "M_MISSING_TOKEN")
        self.assertEqual(self.call("GET", f"/v1/links/{link['code']}")[0], 200)

    def test_unknown(self):
        self.assertError(self.call("DELETE", "/v1/links/AAAAAAAA", user=ADA), 404, "M_NOT_FOUND")
        self.assertError(self.call("DELETE", "/v1/links/nonsense", user=ADA), 404, "M_NOT_FOUND")


class RedeemTests(Base):
    def test_invites_and_counts(self):
        link = self.create(uses=5)
        status, data, resp = self.redeem(link["code"], CAROL)
        self.assertEqual((status, data), (200, {"space_id": SPACE, "via": [DOMAIN]}))
        self.assertEqual(resp.getheader("Access-Control-Allow-Origin"), "*")
        self.assertEqual(self.space.members[CAROL], "invite")
        self.assertEqual(self.home.invites, [(SPACE, CAROL, f"Invite link of {ADA}")])
        self.assertEqual(self.svc.store.get(link["code"])["uses"], 1)

    def test_already_invited_is_invited_again_without_counting(self):
        link = self.create()
        self.redeem(link["code"], CAROL)
        status, _, _ = self.redeem(link["code"], CAROL)
        self.assertEqual(status, 200)
        self.assertEqual(len(self.home.invites), 2)
        self.assertEqual(self.svc.store.get(link["code"])["uses"], 1)

    def test_already_joined_is_not_counted(self):
        link = self.create(uses=1)
        status, data, _ = self.redeem(link["code"], BOB)
        self.assertEqual((status, data["space_id"]), (200, SPACE))
        self.assertEqual(self.home.invites, [])
        self.assertEqual(self.svc.store.get(link["code"])["uses"], 0)

    def test_ban_wins(self):
        link = self.create()
        result = self.redeem(link["code"], ERIN)
        self.assertError(result, 403, "M_FORBIDDEN")
        self.assertIn("banned", result[1]["error"])
        self.assertEqual(self.svc.store.get(link["code"])["uses"], 0)

    def test_failed_invite_is_not_counted(self):
        link = self.create()
        self.home.invite_failure = (500, {"errcode": "M_UNKNOWN", "error": "boom"})
        self.assertError(self.redeem(link["code"], CAROL), 502, "M_UNKNOWN")
        self.assertEqual(self.svc.store.get(link["code"])["uses"], 0)
        self.home.invite_failure = None
        self.assertEqual(self.redeem(link["code"], CAROL)[0], 200)
        self.assertEqual(self.svc.store.get(link["code"])["uses"], 1)

    def test_used_up(self):
        link = self.create(uses=1)
        self.assertEqual(self.redeem(link["code"], CAROL)[0], 200)
        self.assertError(self.redeem(link["code"], DAVE), 410, "LATTICE_INVITE_INVALID", "used_up")
        self.assertError(self.call("GET", f"/v1/links/{link['code']}"), 410, "LATTICE_INVITE_INVALID", "used_up")
        self.assertIsNotNone(self.svc.store.get(link["code"])["used_up_at"])

    def test_expired(self):
        link = self.create(expires=1800)
        self.clock.advance(1800 * 1000 - 1)
        self.assertEqual(self.call("GET", f"/v1/links/{link['code']}")[0], 200)
        self.clock.advance(1)
        self.assertError(self.redeem(link["code"], CAROL), 410, "LATTICE_INVITE_INVALID", "expired")
        self.assertError(self.call("GET", f"/v1/links/{link['code']}"), 410, "LATTICE_INVITE_INVALID", "expired")
        self.assertNotIn(CAROL, self.space.members)

    def test_unknown(self):
        self.assertError(self.redeem("AAAAAAAA", CAROL), 410, "LATTICE_INVITE_INVALID", "unknown")
        self.assertError(self.redeem("bad-code", CAROL, ip="203.0.113.2"), 410, "LATTICE_INVITE_INVALID", "unknown")
        self.assertError(self.call("GET", "/v1/links/AAAAAAAA"), 410, "LATTICE_INVITE_INVALID", "unknown")

    def test_needs_authentication(self):
        link = self.create()
        self.assertError(self.call("POST", f"/v1/links/{link['code']}/redeem"), 401, "M_UNAUTHORIZED")
        self.assertError(self.redeem(link["code"], None, token="nope"), 401, "M_UNAUTHORIZED")

    def test_bot_gone(self):
        link = self.create()
        self.space.members[BOT] = "leave"  # removed without the service noticing
        self.assertError(self.redeem(link["code"], CAROL), 409, "LATTICE_BOT_NOT_IN_SPACE")

    def test_via_lists_busy_servers(self):
        for i in range(3):
            self.space.members[f"@u{i}:big.example"] = "join"
        self.space.members["@x:small.example"] = "join"
        link = self.create()
        _, data, _ = self.redeem(link["code"], CAROL)
        self.assertEqual(data["via"], [DOMAIN, "big.example", "small.example"])

    def test_rate_limit_per_user(self):
        link = self.create()
        for i in range(10):
            self.assertEqual(self.redeem(link["code"], CAROL, ip=f"203.0.113.{i}")[0], 200)
        result = self.redeem(link["code"], CAROL, ip="203.0.113.50")
        self.assertError(result, 429, "M_LIMIT_EXCEEDED")
        self.assertTrue(0 < result[1]["retry_after_ms"] <= 60_000)
        self.assertEqual(self.redeem(link["code"], DAVE, ip="203.0.113.51")[0], 200)
        self.clock.advance(60_000)
        self.assertEqual(self.redeem(link["code"], CAROL, ip="203.0.113.52")[0], 200)

    def test_rate_limit_per_ip(self):
        link = self.create()
        users = [CAROL, DAVE, BOB]
        for i in range(10):
            self.assertEqual(self.redeem(link["code"], users[i % 3], ip="198.51.100.7")[0], 200)
        self.assertError(self.redeem(link["code"], CAROL, ip="198.51.100.7"), 429, "M_LIMIT_EXCEEDED")
        # Attempts without a valid token count too, before the token is checked
        self.assertError(self.redeem(link["code"], None, token="nope", ip="198.51.100.7"), 429, "M_LIMIT_EXCEEDED")
        self.assertEqual(self.redeem(link["code"], CAROL, ip="198.51.100.8")[0], 200)
        # Behind Traefik the address comes from X-Real-Ip, else X-Forwarded-For, else the peer
        self.assertEqual(self.svc.client_ip({"X-Forwarded-For": "192.0.2.1, 10.0.0.1"}, "10.0.0.2"), "192.0.2.1")
        self.assertEqual(self.svc.client_ip({}, "10.0.0.2"), "10.0.0.2")


class OpenIDTests(Base):
    def test_cache(self):
        link = self.create()
        self.assertEqual(self.redeem(link["code"], CAROL)[0], 200)
        self.assertEqual(self.redeem(link["code"], CAROL)[0], 200)  # already invited: invited again
        self.assertEqual(self.home.userinfo_calls, 1)
        self.clock.advance(inv.OPENID_CACHE_MS)
        self.assertEqual(self.redeem(link["code"], CAROL)[0], 200)
        self.assertEqual(self.home.userinfo_calls, 2)

    def test_bad_token_and_its_cache(self):
        link = self.create()
        self.assertError(self.redeem(link["code"], None, token="stolen"), 401, "M_UNAUTHORIZED")
        self.assertError(self.redeem(link["code"], None, token="stolen"), 401, "M_UNAUTHORIZED")
        self.assertEqual(self.home.userinfo_calls, 1)
        self.clock.advance(inv.OPENID_REFUSED_CACHE_MS)
        self.assertError(self.redeem(link["code"], None, token="stolen"), 401, "M_UNAUTHORIZED")
        self.assertEqual(self.home.userinfo_calls, 2)

    def test_token_of_one_server_is_not_valid_for_another(self):
        self.remote.openid["tok-remote"] = "@mallory:remote"
        link = self.create()
        self.assertError(self.redeem(link["code"], None, token="tok-ada", server=f"127.0.0.1:{self.remote.port}"),
                         401, "M_UNAUTHORIZED")

    def test_other_server_with_port(self):
        server = f"127.0.0.1:{self.remote.port}"
        carol = f"@carol:{server}"
        self.remote.openid["tok-remote-carol"] = carol
        link = self.create()
        status, data, _ = self.redeem(link["code"], None, token="tok-remote-carol", server=server)
        self.assertEqual(status, 200, data)
        self.assertEqual(self.space.members[carol], "invite")
        self.assertEqual(self.remote.userinfo_calls, 1)
        self.assertEqual(self.home.userinfo_calls, 0)  # Ada made the link with her access token

    def test_other_server_with_a_lying_answer(self):
        server = f"127.0.0.1:{self.remote.port}"
        self.remote.openid["tok-x"] = ADA  # claims a user of example.org
        link = self.create()
        self.assertError(self.redeem(link["code"], None, token="tok-x", server=server), 401, "M_UNAUTHORIZED")

    def test_wellknown_delegation(self):
        self.remote.wellknown = {"m.server": f"127.0.0.1:{self.remote.port}"}
        self.remote.openid["tok-dave"] = "@dave:localhost"
        link = self.create()
        status, data, _ = self.redeem(link["code"], None, token="tok-dave", server="localhost")
        self.assertEqual(status, 200, data)
        self.assertEqual(self.space.members["@dave:localhost"], "invite")

    def test_no_wellknown_means_port_8448(self):
        verifier = self.svc.openid
        self.assertEqual(verifier.federation_base("localhost"), "http://localhost:8448")
        self.assertEqual(verifier.federation_base("[::1]"), "http://[::1]:8448")
        self.assertEqual(verifier.federation_base("192.0.2.1:8000"), "http://192.0.2.1:8000")


class AccessTokenTests(Base):
    """Create, list and revoke take the Matrix access token, checked with the own homeserver's
    whoami. An OpenID token, which the apps hand to the invite service of whichever server a link
    comes from, is refused there: a malicious server could otherwise replay it here."""

    spaces = f"/v1/spaces/{SPACE}/links"

    def test_openid_token_refused_for_managing(self):
        link = self.create()
        for method, path, body in (("POST", self.spaces, {}), ("GET", self.spaces, None),
                                   ("DELETE", f"/v1/links/{link['code']}", None)):
            # Ada's valid OpenID token, sent the way the redeem call sends it
            self.assertError(self.call(method, path, body, token="tok-ada", headers={"X-Matrix-Server-Name": DOMAIN}),
                             401, "M_UNKNOWN_TOKEN")
        self.assertEqual(self.home.userinfo_calls, 0)
        self.assertEqual(self.svc.store.count(), 1)
        self.assertIsNone(self.svc.store.get(link["code"])["revoked_at"])
        # The same token still redeems: that only ever invites its own user
        self.assertEqual(self.redeem(link["code"], ADA)[0], 200)
        self.assertEqual(self.home.userinfo_calls, 1)

    def test_access_token_refused_for_redeeming(self):
        link = self.create()
        self.assertError(self.redeem(link["code"], None, token="acc-carol"), 401, "M_UNAUTHORIZED")
        self.assertNotIn(CAROL, self.space.members)

    def test_access_token_manages_without_server_name(self):
        status, data, resp = self.call("POST", self.spaces, {"expires_in_s": 3600, "max_uses": 5}, token="acc-ada")
        self.assertEqual((status, data["created_by"]), (201, ADA), data)
        self.assertEqual(resp.getheader("Access-Control-Allow-Origin"), "*")
        status, data, _ = self.call("GET", self.spaces, token="acc-ada")
        self.assertEqual((status, [link["created_by"] for link in data["links"]]), (200, [ADA]))
        self.assertEqual(self.call("DELETE", f"/v1/links/{data['links'][0]['code']}", token="acc-ada")[0], 200)
        self.assertEqual(self.home.whoami_calls, 1)

    def test_cache_keeps_only_hashes(self):
        for _ in range(2):
            self.assertEqual(self.call("GET", self.spaces, user=ADA)[0], 200)
        self.assertEqual(self.home.whoami_calls, 1)
        self.clock.advance(inv.ACCESS_TOKEN_CACHE_MS - 1)
        self.assertEqual(self.call("GET", self.spaces, user=ADA)[0], 200)
        self.assertEqual(self.home.whoami_calls, 1)
        self.clock.advance(1)
        self.assertEqual(self.call("GET", self.spaces, user=ADA)[0], 200)
        self.assertEqual(self.home.whoami_calls, 2)
        self.assertEqual(list(self.svc.access.verified), [hashlib.sha256(b"acc-ada").hexdigest()])
        self.assertNotIn("acc-ada", repr(vars(self.svc.access)))

    def test_logged_out_token_and_the_refusal_cache(self):
        self.assertEqual(self.call("GET", self.spaces, user=ADA)[0], 200)
        del self.home.access["acc-ada"]  # logged out: trusted for at most the rest of 5 minutes
        self.assertEqual(self.call("GET", self.spaces, user=ADA)[0], 200)
        self.clock.advance(inv.ACCESS_TOKEN_CACHE_MS)
        self.assertError(self.call("GET", self.spaces, user=ADA), 401, "M_UNKNOWN_TOKEN")
        self.assertError(self.call("GET", self.spaces, user=ADA), 401, "M_UNKNOWN_TOKEN")
        self.assertEqual(self.home.whoami_calls, 2)  # the refusal is kept for a minute
        self.assertNotIn("acc-ada", repr(vars(self.svc.access)))
        self.home.access["acc-ada"] = ADA  # (only to show when the homeserver is asked again)
        self.clock.advance(inv.ACCESS_TOKEN_REFUSED_CACHE_MS)
        self.assertEqual(self.call("GET", self.spaces, user=ADA)[0], 200)
        self.assertEqual(self.home.whoami_calls, 3)

    def test_only_people_of_this_server(self):
        self.home.access["acc-eve"] = "@eve:remote"
        self.assertError(self.call("GET", self.spaces, token="acc-eve"), 401, "M_UNKNOWN_TOKEN")
        # whoami says the helper account for its own token: it manages nothing either
        self.assertError(self.call("GET", self.spaces, token=AS_TOKEN), 401, "M_UNKNOWN_TOKEN")

    def test_odd_tokens_never_reach_the_homeserver(self):
        for token in ("acc ada", "x" * 4097, "acc-äda"):
            self.assertError(self.call("GET", self.spaces, headers={"Authorization": "Bearer " + token}),
                             401, "M_UNKNOWN_TOKEN")
        self.assertEqual(self.home.whoami_calls, 0)

    def test_homeserver_down_is_not_a_refusal(self):
        self.home.whoami_failure = (500, {"errcode": "M_UNKNOWN"})
        self.assertError(self.call("GET", self.spaces, user=ADA), 502, "M_UNKNOWN")
        self.home.whoami_failure = None
        self.assertEqual(self.call("GET", self.spaces, user=ADA)[0], 200)


class PrivateServerTests(Base):
    allow_private = False

    def test_private_addresses_refused(self):
        self.remote.openid["tok-r"] = f"@r:127.0.0.1:{self.remote.port}"
        link = self.create()
        self.assertError(self.redeem(link["code"], None, token="tok-r", server=f"127.0.0.1:{self.remote.port}"),
                         401, "M_UNAUTHORIZED")
        self.assertEqual(self.remote.userinfo_calls, 0)
        # The own server is asked inside the network, whatever its address
        self.assertEqual(self.redeem(link["code"], CAROL)[0], 200)


class NoFederationTests(Base):
    federation = False

    def test_only_own_users(self):
        self.remote.openid["tok-r"] = f"@r:127.0.0.1:{self.remote.port}"
        link = self.create()
        self.assertError(self.redeem(link["code"], None, token="tok-r", server=f"127.0.0.1:{self.remote.port}"),
                         403, "M_FORBIDDEN")
        self.assertEqual(self.redeem(link["code"], CAROL)[0], 200)


class AppserviceTests(Base):
    def member_event(self, room: str, sender: str, membership: str, stripped: Optional[list] = None) -> dict:
        event = {"type": "m.room.member", "state_key": BOT, "sender": sender, "room_id": room,
                 "event_id": f"$e{len(self.home.joins)}{membership}", "content": {"membership": membership}}
        if stripped is not None:
            event["unsigned"] = {"invite_room_state": stripped}
        return event

    def test_authentication(self):
        self.assertEqual(self.transaction("t1", [], token="wrong")[0], 403)
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=10)
        conn.request("PUT", "/_matrix/app/v1/transactions/t2", body=b'{"events": []}')
        self.assertEqual(conn.getresponse().status, 401)
        conn.close()
        self.assertEqual(self.transaction("t3", []), (200, {}))

    def test_joins_when_invited_by_someone_who_may_invite(self):
        room = self.home.add_room("!new:example.org", ADA, members={ADA: "join", BOT: "invite"},
                                  users={ADA: 100}, invite=50)
        stripped = [{"type": "m.room.create", "state_key": "", "sender": ADA, "content": {"type": "m.space"}}]
        self.transaction("t1", [self.member_event("!new:example.org", ADA, "invite", stripped)])
        self.assertEqual(room.members[BOT], "join")
        self.assertEqual(self.home.joins, [("!new:example.org", [DOMAIN], [DOMAIN])])

    def test_leaves_when_the_inviter_may_not_invite(self):
        room = self.home.add_room("!new:example.org", ADA, members={ADA: "join", BOB: "join", BOT: "invite"},
                                  users={ADA: 100}, invite=50)
        self.transaction("t1", [self.member_event("!new:example.org", BOB, "invite")])
        self.assertEqual(room.members[BOT], "leave")
        self.assertIn("!new:example.org", self.home.forgotten)

    def test_declines_rooms_that_are_not_spaces(self):
        room = self.home.add_room("!chat:example.org", ADA, members={ADA: "join", BOT: "invite"},
                                  users={ADA: 100}, room_type=None)
        stripped = [{"type": "m.room.create", "state_key": "", "sender": ADA, "content": {}}]
        self.transaction("t1", [self.member_event("!chat:example.org", ADA, "invite", stripped)])
        self.assertEqual(room.members[BOT], "leave")
        self.assertEqual(self.home.joins, [])

    def test_leaves_rooms_that_turn_out_not_to_be_spaces(self):
        room = self.home.add_room("!chat:example.org", ADA, members={ADA: "join", BOT: "invite"},
                                  users={ADA: 100}, room_type=None)
        self.transaction("t1", [self.member_event("!chat:example.org", ADA, "invite")])
        self.assertEqual(len(self.home.joins), 1)
        self.assertEqual(room.members[BOT], "leave")

    def test_duplicate_transactions(self):
        self.home.add_room("!new:example.org", ADA, members={ADA: "join", BOT: "invite"}, users={ADA: 100})
        event = self.member_event("!new:example.org", ADA, "invite")
        self.transaction("same", [event])
        self.home.rooms["!new:example.org"].members[BOT] = "invite"
        self.transaction("same", [event])
        self.assertEqual(len(self.home.joins), 1)

    def test_kick_revokes_and_forgets(self):
        links = [self.create(), self.create()]
        self.home.add_room("!other:example.org", ADA, members={ADA: "join", BOT: "join"}, users={ADA: 100})
        other = self.create(space="!other:example.org")
        self.space.members[BOT] = "leave"
        self.transaction("t1", [self.member_event(SPACE, ADA, "leave")])
        self.assertIn(SPACE, self.home.forgotten)
        for link in links:
            self.assertError(self.call("GET", f"/v1/links/{link['code']}"), 410, "LATTICE_INVITE_INVALID", "revoked")
        self.assertEqual(self.call("GET", f"/v1/links/{other['code']}")[0], 200)

    def test_ban_revokes(self):
        link = self.create()
        self.space.members[BOT] = "ban"
        self.transaction("t1", [self.member_event(SPACE, ADA, "ban")])
        self.assertError(self.redeem(link["code"], CAROL), 410, "LATTICE_INVITE_INVALID", "revoked")

    def test_own_leave_and_other_events_change_nothing(self):
        link = self.create()
        self.transaction("t1", [
            self.member_event(SPACE, BOT, "leave"),
            {"type": "m.room.member", "state_key": BOB, "sender": ADA, "room_id": SPACE,
             "content": {"membership": "leave"}},
            {"type": "m.room.message", "sender": ADA, "room_id": SPACE, "content": {"body": "hi"}},
            "not an event"])
        self.assertEqual(self.call("GET", f"/v1/links/{link['code']}")[0], 200)

    def test_user_query_and_ping(self):
        headers = {"Authorization": f"Bearer {HS_TOKEN}"}
        status, _, _ = self.call("GET", "/users/" + urllib.parse.quote(BOT), prefix="/_matrix/app/v1", headers=headers)
        self.assertEqual(status, 200)
        result = self.call("GET", "/users/" + urllib.parse.quote(ADA), prefix="/_matrix/app/v1", headers=headers)
        self.assertEqual(result[0], 404)
        self.assertEqual(self.call("POST", "/ping", {}, prefix="/_matrix/app/v1", headers=headers)[0], 200)


class HealthTests(Base):
    def test_bootstrap_registers_once(self):
        self.svc.bootstrap()
        self.assertTrue(self.home.registered)
        self.assertEqual(self.home.displayname, "Lattice invite links")
        self.home.displayname = None
        self.svc.bootstrap()  # M_USER_IN_USE is fine; the name is set only once
        self.assertIsNone(self.home.displayname)
        status, data, _ = self.call("GET", "/v1/health")
        self.assertEqual((status, data["ok"], data["homeserver"], data["appservice"]), (200, True, "ok", "ok"))

    def test_homeserver_cannot_reach_the_service(self):
        self.home.hs_token_for_ping = "wrong"
        status, data, _ = self.call("GET", "/v1/health")
        self.assertEqual((status, data["ok"], data["homeserver"]), (503, False, "ok"))
        self.assertIn("cannot reach", data["appservice"])

    def test_wrong_as_token(self):
        self.svc.hs.as_token = "wrong"
        with self.assertRaises(RuntimeError):
            self.svc.bootstrap()
        status, data, _ = self.call("GET", "/v1/health")
        self.assertEqual((status, data["ok"]), (503, False))


class CleanupTests(Base):
    def test_ended_links_go_after_30_days(self):
        revoked = self.create()
        expired = self.create(expires=1800)
        used = self.create(expires=None, uses=1)
        active = self.create(expires=None)
        self.redeem(used["code"], CAROL)
        self.call("DELETE", f"/v1/links/{revoked['code']}", user=ADA)
        self.clock.advance(inv.RETENTION_MS)
        self.assertEqual(self.svc.cleanup(), 0)  # exactly 30 days: kept
        self.assertEqual(self.svc.store.count(), 4)
        self.clock.advance(1)
        recent = self.create(expires=1800)
        self.assertEqual(self.svc.cleanup(), 2)  # revoked and used up 30 days and 1 ms ago
        self.clock.advance(1800 * 1000)
        self.assertEqual(self.svc.cleanup(), 1)  # expired 30 days after its expiry
        left = {code for code in (revoked["code"], expired["code"], used["code"], active["code"], recent["code"])
                if self.svc.store.get(code)}
        self.assertEqual(left, {active["code"], recent["code"]})
        self.assertError(self.call("GET", f"/v1/links/{revoked['code']}"), 410, "LATTICE_INVITE_INVALID", "unknown")


class PreviewAndPageTests(Base):
    def test_preview(self):
        link = self.create(expires=3600)
        status, data, resp = self.call("GET", f"/v1/links/{link['code']}")
        self.assertEqual(status, 200)
        self.assertEqual(data, {"code": link["code"], "space_id": SPACE, "name": "Harbour", "topic": "Boats and tea",
                                "member_count": 2, "expires_at": START + 3600_000})  # the helper is not counted
        self.assertEqual(resp.getheader("Access-Control-Allow-Origin"), "*")

    def test_preview_follows_member_and_name_events(self):
        link = self.create(expires=3600)
        _, data, _ = self.call("GET", f"/v1/links/{link['code']}")
        self.assertEqual(data["member_count"], 2)
        # Cached: a change in the space alone doesn't show yet
        self.space.members[CAROL] = "join"
        self.space.state[("m.room.name", "")] = {"name": "Harbour two"}
        _, data, _ = self.call("GET", f"/v1/links/{link['code']}")
        self.assertEqual((data["name"], data["member_count"]), ("Harbour", 2))
        # The event of the join reaches the helper and drops the cached preview
        self.transaction("p1", [{"type": "m.room.member", "state_key": CAROL, "room_id": SPACE, "sender": CAROL,
                                 "event_id": "$j", "content": {"membership": "join"}}])
        _, data, _ = self.call("GET", f"/v1/links/{link['code']}")
        self.assertEqual((data["name"], data["member_count"]), ("Harbour two", 3))

    def test_preview_without_name(self):
        room = self.home.add_room("!bare:example.org", ADA, members={ADA: "join", BOT: "join"}, users={ADA: 100})
        room.state[("m.room.canonical_alias", "")] = {"alias": "#bare:example.org"}
        link = self.create(space="!bare:example.org")
        _, data, _ = self.call("GET", f"/v1/links/{link['code']}")
        self.assertEqual((data["name"], data["topic"], data["member_count"]), ("#bare:example.org", None, 1))

    def test_page(self):
        self.space.state[("m.room.name", "")] = {"name": '<b>Harbour & "Co"</b>'}
        self.space.state[("m.room.topic", "")] = {"topic": "<script>alert('x')</script>"}
        link = self.create()
        status, page, resp = self.call("GET", link["code"], prefix="/invite/")
        self.assertEqual(status, 200)
        self.assertTrue(resp.getheader("Content-Type").startswith("text/html"))
        self.assertIn("default-src 'none'", resp.getheader("Content-Security-Policy"))
        self.assertEqual(resp.getheader("Referrer-Policy"), "no-referrer")
        self.assertIn("&lt;b&gt;Harbour &amp; &quot;Co&quot;&lt;/b&gt;", page)
        self.assertIn("&lt;script&gt;alert(&#x27;x&#x27;)&lt;/script&gt;", page)
        self.assertNotIn("<script", page)
        self.assertNotIn("<b>", page)
        self.assertIn("2 members", page)
        url = urllib.parse.quote("https://matrix.example.org/invite/" + link["code"], safe="")
        self.assertIn(f'href="lattice://invite?url={url}"', page)
        self.assertIn("Open in Lattice", page)
        self.assertIn("Join a space</strong> → paste this link", page)
        self.assertIn('href="https://github.com/c4g7-dev/Lattice/releases/latest"', page)
        self.assertIsNone(re.search(r"(src|href)=\"https?://(?!github\.com/c4g7-dev)", page))  # no external assets

    def test_page_for_an_invalid_code(self):
        for code in ("AAAAAAAA", "x", ""):
            status, page, resp = self.call("GET", code, prefix="/invite/")
            self.assertEqual(status, 410)
            self.assertTrue(resp.getheader("Content-Type").startswith("text/html"))
            self.assertIn("This invite is invalid or has expired", page)
            self.assertNotIn("lattice://", page)
        link = self.create(expires=1800)
        self.clock.advance(1800 * 1000)
        self.assertEqual(self.call("GET", link["code"], prefix="/invite/")[0], 410)


class StoreTests(unittest.TestCase):
    def test_snapshot(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = inv.Store(os.path.join(tmp, "a.sqlite3"))
            store.insert({"code": "AAAAAAAA", "space_id": SPACE, "created_by": ADA, "created_at": START,
                          "expires_at": None, "max_uses": None})
            inv.snapshot(os.path.join(tmp, "a.sqlite3"), os.path.join(tmp, "b.sqlite3"))
            copy = inv.Store(os.path.join(tmp, "b.sqlite3"))
            self.assertEqual(copy.get("AAAAAAAA")["created_by"], ADA)
            store.db.close()
            copy.db.close()

    def test_power_levels(self):
        create = {"sender": ADA, "content": {"room_version": "10"}}
        self.assertEqual(inv.user_level(create, None, ADA), 100)
        self.assertEqual(inv.user_level(create, None, BOB), 0)
        self.assertEqual(inv.required_level(None, "state_default"), 0)
        power = {"users": {BOB: "25"}, "users_default": 5}
        self.assertEqual(inv.user_level(create, power, BOB), 25)
        self.assertEqual(inv.user_level(create, power, CAROL), 5)
        self.assertEqual(inv.required_level(power, "invite"), 0)
        self.assertEqual(inv.required_level(power, "state_default"), 50)
        v12 = {"sender": ADA, "content": {"room_version": "12", "additional_creators": [BOB]}}
        self.assertEqual(inv.user_level(v12, {"users": {}}, BOB), float("inf"))
        odd = {"sender": ADA, "content": {"room_version": "12", "additional_creators": [{"x": 1}, BOB]}}
        self.assertEqual(inv.user_level(odd, {"users": [BOB], "users_default": "x"}, CAROL), 0)
        self.assertEqual(inv.user_level({"content": {"room_version": "12", "additional_creators": "nope"}},
                                        {"users": "nope"}, CAROL), 0)


if __name__ == "__main__":
    unittest.main()
