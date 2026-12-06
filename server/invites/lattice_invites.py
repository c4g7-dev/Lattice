#!/usr/bin/env python3
"""Lattice Server: the invite service, Discord-style invite links for spaces.

    python3 lattice_invites.py                  serve (configured from the environment)
    python3 lattice_invites.py snapshot FILE    write a consistent copy of the database to FILE
    python3 lattice_invites.py healthcheck      exit 0 if the service answers (Compose healthcheck)

One file and Python's standard library only, on purpose: Lattice Server runs it on the official
python image with this file mounted read-only, so there is no image of its own to build, pin
or update.

What it serves (the contract Lattice's apps are built against, version 1):
- an API under /_lattice/invites/v1 that creates, lists, revokes, previews and redeems links.
  Creating, listing and revoking take the caller's Matrix access token, checked with this
  server's Synapse (so only its own users manage links); redeeming takes an OpenID token, so
  users of any server can join. An OpenID token is never enough to manage links: the apps hand
  one to the invite service of whichever server a link comes from;
- a small self-contained page at /invite/{code};
- the helper account @lattice-invites:<domain>, a Synapse application service. It joins a space
  when someone who may invite there invites it, and forgets the space and revokes its links when
  it is kicked or banned. It invites the people who redeem a link. It never sends messages.

Environment (Lattice Server's compose.yaml sets all of it):
  LATTICE_INVITES_SERVER_NAME      the homeserver's server name, e.g. example.org
  LATTICE_INVITES_HOMESERVER       Synapse inside the network, e.g. http://synapse:8008
  LATTICE_INVITES_LINK_BASE        e.g. https://matrix.example.org/invite/
  LATTICE_INVITES_AS_TOKEN_FILE    the application service's as_token (or _AS_TOKEN)
  LATTICE_INVITES_HS_TOKEN_FILE    its hs_token (or _HS_TOKEN)
  LATTICE_INVITES_DB               the SQLite database, e.g. /data/invites.sqlite3
  LATTICE_INVITES_BIND             address and port to listen on (0.0.0.0:8080)
  LATTICE_INVITES_FEDERATION       no: only users of this server may use the API
  LATTICE_INVITES_INSECURE_TLS     yes: accept any certificate of other servers (test setups)
  LATTICE_INVITES_ALLOW_PRIVATE_SERVERS  yes: other servers may resolve to private addresses
  LATTICE_INVITES_RELEASES_URL     where people without Lattice get it
"""

from __future__ import annotations

import collections
import hashlib
import html
import http.client
import ipaddress
import json
import logging
import os
import queue
import re
import secrets
import signal
import socket
import sqlite3
import ssl
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any, Callable, Dict, List, Mapping, Optional, Tuple

log = logging.getLogger("lattice-invites")

API_VERSION = 1
API_PREFIX = "/_lattice/invites"
PAGE_PREFIX = "/invite/"
APP_PREFIX = "/_matrix/app/v1"

ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz23456789"
CODE_LENGTH = 8
CODE_RE = re.compile("^[" + ALPHABET + "]{%d}$" % CODE_LENGTH)
EXPIRES_IN_S = (1800, 3600, 21600, 43200, 86400, 604800)
MAX_USES = (1, 5, 10, 25, 50, 100)

MINUTE_MS = 60_000
HOUR_MS = 60 * MINUTE_MS
DAY_MS = 24 * HOUR_MS
RETENTION_MS = 30 * DAY_MS          # expired, revoked and used-up links are kept this long
TXN_RETENTION_MS = 7 * DAY_MS       # application service transaction IDs, for duplicates
# The userinfo answer does not say when the OpenID token expires (Synapse's last an hour), so a
# verified token is trusted for this long; the apps send the same token until shortly before
# its expiry, so this saves most look-ups.
OPENID_CACHE_MS = 10 * MINUTE_MS
OPENID_REFUSED_CACHE_MS = MINUTE_MS
# Access tokens (the management calls): a token that is logged out stops working within this time
ACCESS_TOKEN_CACHE_MS = 5 * MINUTE_MS
ACCESS_TOKEN_REFUSED_CACHE_MS = MINUTE_MS
PREVIEW_CACHE_MS = 30_000
# State events that change a preview: they drop the cached previews of their space
PREVIEW_EVENTS = ("m.room.member", "m.room.name", "m.room.topic", "m.room.canonical_alias")
WELLKNOWN_CACHE_MS = HOUR_MS
WELLKNOWN_FAILED_CACHE_MS = 5 * MINUTE_MS
HEALTH_MAX_AGE_MS = 30_000

MAX_BODY = 64 * 1024
MAX_RESPONSE = 1024 * 1024
HTTP_TIMEOUT = 15
# Room versions in which the creators outrank every power level (MSC4289)
PRIVILEGED_CREATOR_VERSIONS = {"12", "org.matrix.hydra.11"}
INFINITE = float("inf")

SERVER_NAME_RE = re.compile(r"^(\[[0-9A-Fa-f:.]{2,45}\]|[A-Za-z0-9.-]{1,253})(:[0-9]{1,5})?$")
ROOM_ID_RE = re.compile(r"^![\x21-\x2e\x30-\x7e]{1,254}$")  # printable, no "/" and no spaces
USER_ID_RE = re.compile(r"^@[\x21-\x39\x3b-\x7e]+:[\x21-\x7e]+$")
ACCESS_TOKEN_RE = re.compile(r"[\x21-\x7e]{1,4096}")  # printable, no spaces: safe in a header (fullmatch)

DEFAULT_RELEASES_URL = "https://github.com/c4g7-dev/Lattice/releases/latest"
USER_AGENT = "lattice-invites/1"

CORS_HEADERS = {
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Methods": "GET, POST, DELETE, OPTIONS",
    "Access-Control-Allow-Headers": "Authorization, Content-Type, X-Matrix-Server-Name",
    "Access-Control-Max-Age": "86400",
}


def now_ms() -> int:
    return int(time.time() * 1000)


def yes(value: Optional[str]) -> bool:
    return (value or "").strip().lower() in ("1", "y", "yes", "true", "on")


def q(value: str) -> str:
    """One path segment, percent-encoded."""
    return urllib.parse.quote(value, safe="")


def server_of(user_id: str) -> str:
    return user_id.split(":", 1)[1] if ":" in user_id else ""


def split_server_name(name: str) -> Tuple[str, Optional[int]]:
    """'example.org:8448' -> ('example.org', 8448); '[::1]' -> ('::1', None)."""
    if name.startswith("["):
        end = name.index("]")
        host, rest = name[1:end], name[end + 1:]
    else:
        host, sep, port = name.partition(":")
        rest = ":" + port if sep else ""
    return host, (int(rest[1:]) if rest.startswith(":") else None)


def is_ip_literal(host: str) -> bool:
    try:
        ipaddress.ip_address(host)
        return True
    except ValueError:
        return False


def host_for_url(host: str) -> str:
    return f"[{host}]" if ":" in host else host


# --------------------------------------------------------------------------------------------
# Errors


class ApiError(Exception):
    """An error answer: {"errcode": ..., "error": ...} with an HTTP status."""

    def __init__(self, status: int, errcode: str, error: str, **extra: Any):
        super().__init__(error)
        self.status = status
        self.errcode = errcode
        self.error = error
        self.extra = extra

    def body(self) -> Dict[str, Any]:
        return {"errcode": self.errcode, "error": self.error, **self.extra}


def unauthorized(error: str) -> ApiError:
    return ApiError(401, "M_UNAUTHORIZED", error)


def forbidden(error: str) -> ApiError:
    return ApiError(403, "M_FORBIDDEN", error)


def unknown_token() -> ApiError:
    return ApiError(401, "M_UNKNOWN_TOKEN",
                    "Managing invite links needs the Matrix access token of an account on this server")


def bad_json(error: str) -> ApiError:
    return ApiError(400, "M_BAD_JSON", error)


def not_found(error: str = "Not found") -> ApiError:
    return ApiError(404, "M_NOT_FOUND", error)


def limited(retry_after_ms: int) -> ApiError:
    return ApiError(429, "M_LIMIT_EXCEEDED", "Too many requests, try again later",
                    retry_after_ms=int(retry_after_ms))


def bot_not_in_space(error: str = "The invite service's helper account is not in this space") -> ApiError:
    return ApiError(409, "LATTICE_BOT_NOT_IN_SPACE", error)


INVALID_TEXT = {
    "expired": "This invite has expired",
    "used_up": "This invite has been used up",
    "revoked": "This invite was revoked",
    "unknown": "This invite is invalid",
}


def invalid(reason: str) -> ApiError:
    return ApiError(410, "LATTICE_INVITE_INVALID", INVALID_TEXT[reason], reason=reason)


def homeserver_failed(status: int, data: Any) -> ApiError:
    if status == 0:
        return ApiError(502, "M_UNKNOWN", "Could not reach the homeserver")
    code = data.get("errcode") if isinstance(data, dict) else None
    return ApiError(502, "M_UNKNOWN", f"The homeserver answered HTTP {status}" + (f" {code}" if code else ""))


# --------------------------------------------------------------------------------------------
# HTTP client


class _CheckedRedirects(urllib.request.HTTPRedirectHandler):
    """Follows redirects only to hosts that pass a check (no private addresses)."""

    def __init__(self, check: Callable[[str], None]):
        super().__init__()
        self.check = check

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        self.check(newurl)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


class _NoRedirects(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def http_json(opener: urllib.request.OpenerDirector, method: str, url: str, body: Any = None,
              headers: Optional[Mapping[str, str]] = None, timeout: float = HTTP_TIMEOUT) -> Tuple[int, Any]:
    """(HTTP status, decoded JSON or None). Status 0: no answer (the reason in {"error": ...})."""
    data = None
    hdrs = {"Accept": "application/json", "User-Agent": USER_AGENT}
    if body is not None:
        data = json.dumps(body).encode("utf-8")
        hdrs["Content-Type"] = "application/json"
    hdrs.update(headers or {})
    req = urllib.request.Request(url, data=data, method=method, headers=hdrs)
    try:
        with opener.open(req, timeout=timeout) as resp:
            status, raw = resp.status, resp.read(MAX_RESPONSE)
    except urllib.error.HTTPError as e:
        with e:
            status = e.code
            raw = e.read(MAX_RESPONSE) if e.fp else b""
    except ApiError:
        raise
    except (urllib.error.URLError, OSError, http.client.HTTPException, ValueError) as e:
        return 0, {"error": str(getattr(e, "reason", e))}
    try:
        return status, (json.loads(raw.decode("utf-8")) if raw else {})
    except (ValueError, UnicodeDecodeError):
        return status, None


class Homeserver:
    """The client-server API of the own homeserver, as the helper account (the as_token)."""

    def __init__(self, base_url: str, as_token: str):
        self.base = base_url.rstrip("/")
        self.as_token = as_token
        self.opener = urllib.request.build_opener(_NoRedirects())

    def call(self, method: str, path: str, body: Any = None,
             query: Optional[Mapping[str, Any]] = None) -> Tuple[int, Any]:
        url = self.base + path
        if query:
            url += "?" + urllib.parse.urlencode(query, doseq=True)
        if body is None and method in ("POST", "PUT"):
            body = {}
        return http_json(self.opener, method, url, body, {"Authorization": "Bearer " + self.as_token})


# --------------------------------------------------------------------------------------------
# Configuration


class Config:
    def __init__(self, server_name: str, homeserver: str, as_token: str, hs_token: str, link_base: str,
                 db_path: str, *, bot_localpart: str = "lattice-invites", appservice_id: str = "lattice-invites",
                 federation: bool = True, insecure_tls: bool = False, allow_private_servers: bool = False,
                 federation_scheme: str = "https", wellknown_port: Optional[int] = None,
                 federation_port: int = 8448, releases_url: str = DEFAULT_RELEASES_URL,
                 redeems_per_minute: int = 10, links_per_hour: int = 20,
                 display_name: str = "Lattice invite links"):
        if not server_name or not as_token or not hs_token or not link_base:
            raise ValueError("server name, as_token, hs_token and link base are required")
        self.server_name = server_name
        self.homeserver = homeserver.rstrip("/")
        self.as_token = as_token
        self.hs_token = hs_token
        self.link_base = link_base if link_base.endswith("/") else link_base + "/"
        self.db_path = db_path
        self.bot_localpart = bot_localpart
        self.bot_user_id = f"@{bot_localpart}:{server_name}"
        self.appservice_id = appservice_id
        self.federation = federation
        self.insecure_tls = insecure_tls
        self.allow_private_servers = allow_private_servers
        self.federation_scheme = federation_scheme
        self.wellknown_port = wellknown_port
        self.federation_port = federation_port
        self.releases_url = releases_url
        self.redeems_per_minute = redeems_per_minute
        self.links_per_hour = links_per_hour
        self.display_name = display_name

    @classmethod
    def from_env(cls, env: Mapping[str, str] = os.environ) -> "Config":
        def secret(name: str) -> str:
            path = env.get(f"LATTICE_INVITES_{name}_FILE")
            if path:
                with open(path, encoding="utf-8") as f:
                    return f.read().strip()
            return env.get(f"LATTICE_INVITES_{name}", "").strip()

        return cls(
            server_name=env.get("LATTICE_INVITES_SERVER_NAME", ""),
            homeserver=env.get("LATTICE_INVITES_HOMESERVER", "http://synapse:8008"),
            as_token=secret("AS_TOKEN"),
            hs_token=secret("HS_TOKEN"),
            link_base=env.get("LATTICE_INVITES_LINK_BASE", ""),
            db_path=env.get("LATTICE_INVITES_DB", "/data/invites.sqlite3"),
            federation=yes(env.get("LATTICE_INVITES_FEDERATION", "yes")),
            insecure_tls=yes(env.get("LATTICE_INVITES_INSECURE_TLS")),
            allow_private_servers=yes(env.get("LATTICE_INVITES_ALLOW_PRIVATE_SERVERS")),
            releases_url=env.get("LATTICE_INVITES_RELEASES_URL") or DEFAULT_RELEASES_URL,
        )


# --------------------------------------------------------------------------------------------
# Storage


SCHEMA = """
CREATE TABLE IF NOT EXISTS links (
    code TEXT PRIMARY KEY,
    space_id TEXT NOT NULL,
    created_by TEXT NOT NULL,
    created_at INTEGER NOT NULL,
    expires_at INTEGER,
    max_uses INTEGER,
    uses INTEGER NOT NULL DEFAULT 0,
    used_up_at INTEGER,
    revoked_at INTEGER
);
CREATE INDEX IF NOT EXISTS links_by_space ON links (space_id, created_at);
CREATE TABLE IF NOT EXISTS transactions (
    txn_id TEXT PRIMARY KEY,
    received_at INTEGER NOT NULL
);
"""


class Store:
    """SQLite, one connection behind a lock: the service is small and writes rarely."""

    def __init__(self, path: str):
        if path != ":memory:" and os.path.dirname(path):
            os.makedirs(os.path.dirname(path), exist_ok=True)
        self.db = sqlite3.connect(path, check_same_thread=False, isolation_level=None)
        self.db.row_factory = sqlite3.Row
        self.lock = threading.RLock()
        with self.lock:
            self.db.execute("PRAGMA synchronous = FULL")
            if self.db.execute("PRAGMA user_version").fetchone()[0] < 1:
                self.db.executescript(SCHEMA)
                self.db.execute("PRAGMA user_version = 1")

    def _one(self, sql: str, args: Tuple = ()) -> Optional[Dict[str, Any]]:
        with self.lock:
            row = self.db.execute(sql, args).fetchone()
        return dict(row) if row else None

    def get(self, code: str) -> Optional[Dict[str, Any]]:
        return self._one("SELECT * FROM links WHERE code = ?", (code,))

    def insert(self, link: Dict[str, Any]) -> bool:
        """False if the code exists already."""
        try:
            with self.lock:
                self.db.execute(
                    "INSERT INTO links (code, space_id, created_by, created_at, expires_at, max_uses, uses)"
                    " VALUES (?, ?, ?, ?, ?, ?, 0)",
                    (link["code"], link["space_id"], link["created_by"], link["created_at"],
                     link["expires_at"], link["max_uses"]))
            return True
        except sqlite3.IntegrityError:
            return False

    def active(self, space_id: str, now: int) -> List[Dict[str, Any]]:
        with self.lock:
            rows = self.db.execute(
                "SELECT * FROM links WHERE space_id = ? AND revoked_at IS NULL"
                " AND (expires_at IS NULL OR expires_at > ?) AND (max_uses IS NULL OR uses < max_uses)"
                " ORDER BY created_at DESC, rowid DESC", (space_id, now)).fetchall()
        return [dict(r) for r in rows]

    def add_use(self, code: str, now: int) -> None:
        with self.lock:
            self.db.execute(
                "UPDATE links SET uses = uses + 1, used_up_at = CASE"
                " WHEN max_uses IS NOT NULL AND uses + 1 >= max_uses THEN ? ELSE used_up_at END"
                " WHERE code = ?", (now, code))

    def revoke(self, code: str, now: int) -> None:
        with self.lock:
            self.db.execute("UPDATE links SET revoked_at = COALESCE(revoked_at, ?) WHERE code = ?", (now, code))

    def revoke_space(self, space_id: str, now: int) -> int:
        with self.lock:
            cur = self.db.execute("UPDATE links SET revoked_at = ? WHERE space_id = ? AND revoked_at IS NULL",
                                  (now, space_id))
            return cur.rowcount

    def cleanup(self, now: int) -> int:
        """Deletes links that ended (expired, revoked or used up) more than 30 days ago."""
        cutoff = now - RETENTION_MS
        with self.lock:
            cur = self.db.execute(
                "DELETE FROM links WHERE revoked_at < ? OR expires_at < ? OR used_up_at < ?",
                (cutoff, cutoff, cutoff))
            self.db.execute("DELETE FROM transactions WHERE received_at < ?", (now - TXN_RETENTION_MS,))
            return cur.rowcount

    def first_time(self, txn_id: str, now: int) -> bool:
        """Records an application service transaction; False if it was seen before."""
        with self.lock:
            cur = self.db.execute("INSERT OR IGNORE INTO transactions (txn_id, received_at) VALUES (?, ?)",
                                  (txn_id, now))
            return cur.rowcount == 1

    def count(self) -> int:
        with self.lock:
            return self.db.execute("SELECT COUNT(*) FROM links").fetchone()[0]


def snapshot(db_path: str, target: str) -> None:
    """A consistent copy of the database while the service runs (SQLite's online backup)."""
    tmp = target + ".tmp"
    src = sqlite3.connect(db_path)
    try:
        dst = sqlite3.connect(tmp)
        try:
            src.backup(dst)
        finally:
            dst.close()
    finally:
        src.close()
    os.replace(tmp, target)


def link_problem(link: Mapping[str, Any], now: int) -> Optional[str]:
    """Why a link can no longer be used, or None."""
    if link["revoked_at"] is not None:
        return "revoked"
    if link["expires_at"] is not None and link["expires_at"] <= now:
        return "expired"
    if link["max_uses"] is not None and link["uses"] >= link["max_uses"]:
        return "used_up"
    return None


# --------------------------------------------------------------------------------------------
# Rate limits


class RateLimiter:
    """At most `limit` events per key within a sliding window."""

    def __init__(self, limit: int, window_ms: int, clock: Callable[[], int]):
        self.limit = limit
        self.window = window_ms
        self.clock = clock
        self.hits: Dict[str, List[int]] = {}
        self.lock = threading.Lock()

    def _recent(self, key: str, now: int) -> List[int]:
        hits = [t for t in self.hits.get(key, ()) if t > now - self.window]
        if hits:
            self.hits[key] = hits
        else:
            self.hits.pop(key, None)
        return hits

    def retry_after(self, key: str) -> int:
        """0 if one more is allowed now, else the milliseconds until it is."""
        with self.lock:
            now = self.clock()
            hits = self._recent(key, now)
            if len(hits) >= self.limit:
                return max(1, hits[-self.limit] + self.window - now)
            return 0

    def hit(self, key: str) -> None:
        with self.lock:
            now = self.clock()
            self.hits[key] = self._recent(key, now) + [now]

    def take(self, key: str) -> int:
        """Counts one if allowed (returns 0), else returns the milliseconds to wait."""
        with self.lock:
            now = self.clock()
            hits = self._recent(key, now)
            if len(hits) >= self.limit:
                return max(1, hits[-self.limit] + self.window - now)
            self.hits[key] = hits + [now]
            return 0

    def prune(self) -> None:
        with self.lock:
            now = self.clock()
            for key in list(self.hits):
                self._recent(key, now)


# --------------------------------------------------------------------------------------------
# Access tokens: who manages links


class AccessTokenVerifier:
    """Turns a Matrix access token into a user ID of this server, through Synapse's
    /_matrix/client/v3/account/whoami inside the network. The management calls (create, list,
    revoke) take one: the apps send it only to the invite service of their own homeserver,
    whereas an OpenID token goes to the service of whichever server a link comes from, which
    could replay it here. Answers are kept by the token's SHA-256; tokens themselves never are."""

    def __init__(self, cfg: Config, clock: Callable[[], int]):
        self.cfg = cfg
        self.clock = clock
        self.lock = threading.Lock()
        self.verified: Dict[str, Tuple[str, int]] = {}
        self.refused: Dict[str, int] = {}
        self.opener = urllib.request.build_opener(_NoRedirects())

    def verify(self, token: str) -> str:
        if not ACCESS_TOKEN_RE.fullmatch(token):
            raise unknown_token()
        key = hashlib.sha256(token.encode("ascii")).hexdigest()
        now = self.clock()
        with self.lock:
            hit = self.verified.get(key)
            if hit and hit[1] > now:
                return hit[0]
            if self.refused.get(key, 0) > now:
                raise unknown_token()
        status, data = http_json(self.opener, "GET", self.cfg.homeserver + "/_matrix/client/v3/account/whoami",
                                 headers={"Authorization": "Bearer " + token})
        user = data.get("user_id") if status == 200 and isinstance(data, dict) else None
        if (isinstance(user, str) and USER_ID_RE.match(user) and user != self.cfg.bot_user_id
                and server_of(user).lower() == self.cfg.server_name.lower()):
            with self.lock:
                if len(self.verified) > 10000:
                    self.verified = {k: v for k, v in self.verified.items() if v[1] > now}
                self.verified[key] = (user, now + ACCESS_TOKEN_CACHE_MS)
            return user
        if status in (200, 401, 403):
            # An unknown, expired, logged-out or locked token, an OpenID token, or the helper account's
            with self.lock:
                if len(self.refused) > 10000:
                    self.refused = {k: v for k, v in self.refused.items() if v > now}
                self.refused[key] = now + ACCESS_TOKEN_REFUSED_CACHE_MS
            raise unknown_token()
        raise homeserver_failed(status, data)


# --------------------------------------------------------------------------------------------
# OpenID: who redeems


class OpenIDVerifier:
    """Turns an OpenID token and a server name into a user ID, through that server's
    /_matrix/federation/v1/openid/userinfo. The own server is asked directly inside the network."""

    def __init__(self, cfg: Config, clock: Callable[[], int]):
        self.cfg = cfg
        self.clock = clock
        self.lock = threading.Lock()
        self.verified: Dict[Tuple[str, str], Tuple[str, int]] = {}
        self.refused: Dict[Tuple[str, str], int] = {}
        self.wellknown: Dict[str, Tuple[Optional[Tuple[str, Optional[int]]], int]] = {}
        ctx = ssl.create_default_context()
        if cfg.insecure_tls:
            ctx.check_hostname = False
            ctx.verify_mode = ssl.CERT_NONE
        self.remote = urllib.request.build_opener(urllib.request.HTTPSHandler(context=ctx),
                                                  _CheckedRedirects(self._check_url))
        self.internal = urllib.request.build_opener(_NoRedirects())

    def verify(self, server_name: str, token: str) -> str:
        if not SERVER_NAME_RE.match(server_name) or not token or len(token) > 2048:
            raise unauthorized("Invalid OpenID token or server name")
        key = (server_name.lower(), token)
        now = self.clock()
        with self.lock:
            hit = self.verified.get(key)
            if hit and hit[1] > now:
                return hit[0]
            if self.refused.get(key, 0) > now:
                raise unauthorized(f"{server_name} did not accept the OpenID token")
        if server_name.lower() == self.cfg.server_name.lower():
            base, opener = self.cfg.homeserver, self.internal
        else:
            if not self.cfg.federation:
                raise forbidden("This server's invite links are for its own users only")
            base, opener = self.federation_base(server_name), self.remote
        url = base + "/_matrix/federation/v1/openid/userinfo?" + urllib.parse.urlencode({"access_token": token})
        status, data = http_json(opener, "GET", url)
        sub = data.get("sub") if status == 200 and isinstance(data, dict) else None
        if isinstance(sub, str) and USER_ID_RE.match(sub) and server_of(sub).lower() == server_name.lower():
            with self.lock:
                if len(self.verified) > 10000:
                    self.verified = {k: v for k, v in self.verified.items() if v[1] > now}
                self.verified[key] = (sub, now + OPENID_CACHE_MS)
            return sub
        if status in (200, 401, 403):
            with self.lock:
                if len(self.refused) > 10000:
                    self.refused = {k: v for k, v in self.refused.items() if v > now}
                self.refused[key] = now + OPENID_REFUSED_CACHE_MS
            raise unauthorized(f"{server_name} did not accept the OpenID token")
        raise unauthorized(f"Could not verify the OpenID token with {server_name}")

    # --- server name resolution: .well-known/matrix/server, otherwise port 8448
    def federation_base(self, server_name: str) -> str:
        host, port = split_server_name(server_name)
        if port is None and not is_ip_literal(host):
            delegated = self._wellknown(host)
            if delegated:
                host, port = delegated
        port = port or self.cfg.federation_port
        self._check_host(host, port)
        return f"{self.cfg.federation_scheme}://{host_for_url(host)}:{port}"

    def _wellknown(self, host: str) -> Optional[Tuple[str, Optional[int]]]:
        now = self.clock()
        with self.lock:
            hit = self.wellknown.get(host.lower())
            if hit and hit[1] > now:
                return hit[0]
        port = f":{self.cfg.wellknown_port}" if self.cfg.wellknown_port else ""
        self._check_host(host, self.cfg.wellknown_port or 443)
        status, data = http_json(self.remote, "GET",
                                 f"{self.cfg.federation_scheme}://{host_for_url(host)}{port}/.well-known/matrix/server")
        result = None
        target = data.get("m.server") if status == 200 and isinstance(data, dict) else None
        if isinstance(target, str) and SERVER_NAME_RE.match(target):
            result = split_server_name(target)
        with self.lock:
            self.wellknown[host.lower()] = (result, now + (WELLKNOWN_CACHE_MS if result else WELLKNOWN_FAILED_CACHE_MS))
        return result

    def _check_host(self, host: str, port: int) -> None:
        """Other servers must have public addresses: the API must not become a way into the
        private network the service runs in."""
        if self.cfg.allow_private_servers:
            return
        try:
            infos = socket.getaddrinfo(host, port, proto=socket.IPPROTO_TCP)
        except (OSError, UnicodeError):
            raise unauthorized(f"Cannot resolve {host}")
        for info in infos:
            addr = ipaddress.ip_address(str(info[4][0]).split("%")[0])
            if not addr.is_global:
                raise unauthorized(f"{host} has a private address")

    def _check_url(self, url: str) -> None:
        u = urllib.parse.urlsplit(url)
        if u.scheme not in ("http", "https") or not u.hostname:
            raise unauthorized("Bad redirect")
        self._check_host(u.hostname, u.port or (443 if u.scheme == "https" else 80))


# --------------------------------------------------------------------------------------------
# Power levels


def _level(value: Any, default: int) -> int:
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


def user_level(create: Mapping[str, Any], power: Optional[Mapping[str, Any]], user_id: str) -> float:
    content = create.get("content") or {}
    if str(content.get("room_version", "1")) in PRIVILEGED_CREATOR_VERSIONS:
        extra = content.get("additional_creators")
        creators = {create.get("sender")} | ({c for c in extra if isinstance(c, str)} if isinstance(extra, list) else set())
        if user_id in creators:
            return INFINITE
    if power is None:  # no power levels event: the creator has 100, everybody else 0
        return 100 if user_id == (content.get("creator") or create.get("sender")) else 0
    users = power.get("users")
    if isinstance(users, dict) and user_id in users:
        return _level(users[user_id], 0)
    return _level(power.get("users_default", 0), 0)


def required_level(power: Optional[Mapping[str, Any]], action: str) -> int:
    if power is None:
        return 0
    return _level(power.get(action), 0 if action == "invite" else 50)


def is_space(create: Mapping[str, Any]) -> bool:
    return (create.get("content") or {}).get("type") == "m.space"


# --------------------------------------------------------------------------------------------
# The service


def parse_create_body(raw: bytes) -> Tuple[Optional[int], Optional[int]]:
    try:
        data = json.loads(raw.decode("utf-8")) if raw.strip() else None
    except (ValueError, UnicodeDecodeError):
        raise bad_json("The body is not valid JSON")
    if not isinstance(data, dict):
        raise bad_json("The body must be a JSON object")
    expires_in = data.get("expires_in_s")
    max_uses = data.get("max_uses")
    # bool is an int in Python: compare the exact type
    if expires_in is not None and (type(expires_in) is not int or expires_in not in EXPIRES_IN_S):
        raise bad_json("expires_in_s must be one of %s, or null" % ", ".join(map(str, EXPIRES_IN_S)))
    if max_uses is not None and (type(max_uses) is not int or max_uses not in MAX_USES):
        raise bad_json("max_uses must be one of %s, or null" % ", ".join(map(str, MAX_USES)))
    return expires_in, max_uses


Response = Tuple[int, Dict[str, str], bytes]


class Service:
    def __init__(self, cfg: Config, clock: Callable[[], int] = now_ms):
        self.cfg = cfg
        self.clock = clock
        self.store = Store(cfg.db_path)
        self.hs = Homeserver(cfg.homeserver, cfg.as_token)
        self.openid = OpenIDVerifier(cfg, clock)
        self.access = AccessTokenVerifier(cfg, clock)
        self.redeems_by_ip = RateLimiter(cfg.redeems_per_minute, MINUTE_MS, clock)
        self.redeems_by_user = RateLimiter(cfg.redeems_per_minute, MINUTE_MS, clock)
        self.links_by_user = RateLimiter(cfg.links_per_hour, HOUR_MS, clock)
        self.events: "queue.Queue[Dict[str, Any]]" = queue.Queue()
        self.code_locks = [threading.Lock() for _ in range(64)]
        self.create_lock = threading.Lock()
        self.creates: Dict[str, Dict[str, Any]] = {}  # m.room.create never changes
        self.previews: Dict[str, Tuple[Dict[str, Any], int]] = {}
        self.health: Dict[str, Any] = {"ok": False, "homeserver": "not checked yet",
                                       "appservice": "not checked yet", "checked_at": None}
        self.health_lock = threading.Lock()
        self.bootstrapped = False
        self.stopping = threading.Event()
        self.threads: List[threading.Thread] = []

    # --- life cycle
    def start(self, maintenance: bool = True) -> None:
        workers = [self._event_worker] + ([self._maintenance] if maintenance else [])
        for target in workers:
            t = threading.Thread(target=target, name=target.__name__, daemon=True)
            t.start()
            self.threads.append(t)

    def stop(self) -> None:
        self.stopping.set()

    def bootstrap(self) -> None:
        """Registers the helper account (once) and checks the connection both ways."""
        status, data = self.hs.call("POST", "/_matrix/client/v3/register", {
            "type": "m.login.application_service", "username": self.cfg.bot_localpart, "inhibit_login": True})
        if status == 200:
            log.info("registered the helper account %s", self.cfg.bot_user_id)
            st, _ = self.hs.call("PUT", f"/_matrix/client/v3/profile/{q(self.cfg.bot_user_id)}/displayname",
                                 {"displayname": self.cfg.display_name})
            if st != 200:
                log.warning("could not set the helper account's display name (HTTP %s)", st)
        elif not (status == 400 and isinstance(data, dict) and data.get("errcode") == "M_USER_IN_USE"):
            raise RuntimeError(f"registering {self.cfg.bot_user_id}: {homeserver_failed(status, data).error}")
        self.check_health()
        if not self.health["homeserver"] == "ok":
            raise RuntimeError(self.health["homeserver"])
        self.bootstrapped = True

    def check_health(self) -> Dict[str, Any]:
        """Whether Synapse accepts the as_token, and whether it reaches this service (the
        application service ping, which comes back with the hs_token)."""
        status, data = self.hs.call("GET", "/_matrix/client/v3/account/whoami")
        if status == 200 and isinstance(data, dict) and data.get("user_id") == self.cfg.bot_user_id:
            homeserver = "ok"
        else:
            homeserver = "the homeserver does not accept the application service's as_token: " + \
                homeserver_failed(status, data).error
        status, data = self.hs.call("POST", f"/_matrix/client/v1/appservice/{q(self.cfg.appservice_id)}/ping",
                                    {"transaction_id": f"lattice-invites-health-{self.clock()}"})
        if status == 200:
            appservice = "ok"
            ping_ms = data.get("duration_ms") if isinstance(data, dict) else None
        else:
            code = data.get("errcode") if isinstance(data, dict) else None
            appservice = f"the homeserver cannot reach this service: {code or homeserver_failed(status, data).error}"
            ping_ms = None
        result = {"ok": homeserver == "ok" and appservice == "ok", "homeserver": homeserver,
                  "appservice": appservice, "ping_ms": ping_ms, "bot_user_id": self.cfg.bot_user_id,
                  "checked_at": self.clock()}
        with self.health_lock:
            self.health = result
        if not result["ok"]:
            log.warning("health: %s; %s", homeserver, appservice)
        return result

    def cleanup(self) -> int:
        removed = self.store.cleanup(self.clock())
        for limiter in (self.redeems_by_ip, self.redeems_by_user, self.links_by_user):
            limiter.prune()
        if removed:
            log.info("deleted %d link(s) that ended more than 30 days ago", removed)
        return removed

    def _maintenance(self) -> None:
        delay = 2.0
        next_cleanup = next_health = 0.0
        while not self.stopping.is_set():
            if not self.bootstrapped:
                try:
                    self.bootstrap()
                    log.info("ready: %s, links at %s", self.cfg.bot_user_id, self.cfg.link_base)
                    next_health = time.monotonic() + 600
                except Exception as e:  # the homeserver may still be starting
                    log.warning("waiting for the homeserver: %s", e)
                    self.stopping.wait(delay)
                    delay = min(delay * 2, 60)
                    continue
            t = time.monotonic()
            if t >= next_cleanup:
                try:
                    self.cleanup()
                except Exception:
                    log.exception("cleanup failed")
                next_cleanup = t + 3600
            if t >= next_health:
                try:
                    self.check_health()
                except Exception:
                    log.exception("health check failed")
                next_health = t + 600
            self.stopping.wait(30)

    # --- the homeserver, as the helper account
    def state(self, room_id: str, event_type: str, state_key: str = "", event: bool = False) -> Tuple[int, Any]:
        return self.hs.call("GET", f"/_matrix/client/v3/rooms/{q(room_id)}/state/{q(event_type)}/{q(state_key)}",
                            query={"format": "event"} if event else None)

    def membership(self, room_id: str, user_id: str) -> Optional[str]:
        status, data = self.state(room_id, "m.room.member", user_id)
        if status == 200 and isinstance(data, dict):
            m = data.get("membership")
            return m if isinstance(m, str) else None
        if status in (403, 404):  # no membership, or the helper account cannot see the room
            return None
        raise homeserver_failed(status, data)

    def create_event(self, room_id: str) -> Dict[str, Any]:
        with self.create_lock:
            cached = self.creates.get(room_id)
        if cached:
            return cached
        status, data = self.state(room_id, "m.room.create", event=True)
        if status in (403, 404):
            raise bot_not_in_space()
        if status != 200 or not isinstance(data, dict):
            raise homeserver_failed(status, data)
        if "content" not in data:  # a server that ignores format=event
            data = {"content": data, "sender": data.get("creator")}
        with self.create_lock:
            self.creates[room_id] = data
        return data

    def power_levels(self, room_id: str) -> Optional[Dict[str, Any]]:
        status, data = self.state(room_id, "m.room.power_levels")
        if status == 200 and isinstance(data, dict):
            return data
        if status == 404:
            return None
        if status == 403:
            raise bot_not_in_space()
        raise homeserver_failed(status, data)

    def require_bot(self, room_id: str) -> Tuple[Dict[str, Any], Optional[Dict[str, Any]]]:
        """The helper account is joined to the space and may invite."""
        if self.membership(room_id, self.cfg.bot_user_id) != "join":
            raise bot_not_in_space()
        create = self.create_event(room_id)
        if not is_space(create):
            raise bot_not_in_space("Invite links are for spaces only")
        power = self.power_levels(room_id)
        if user_level(create, power, self.cfg.bot_user_id) < required_level(power, "invite"):
            raise bot_not_in_space("The invite service's helper account may not invite in this space")
        return create, power

    def require_member(self, room_id: str, user_id: str, create: Mapping[str, Any],
                       power: Optional[Mapping[str, Any]], action: str) -> None:
        if self.membership(room_id, user_id) != "join":
            raise forbidden("You are not a member of this space")
        if user_level(create, power, user_id) < required_level(power, action):
            raise forbidden("You may not invite people to this space" if action == "invite"
                            else "You may not revoke other people's invite links in this space")

    def joined_members(self, room_id: str) -> Optional[List[str]]:
        status, data = self.hs.call("GET", f"/_matrix/client/v3/rooms/{q(room_id)}/joined_members")
        if status == 200 and isinstance(data, dict) and isinstance(data.get("joined"), dict):
            return list(data["joined"])
        return None

    def via(self, room_id: str) -> List[str]:
        """Servers to join through: this one (the helper account is in the space), then the
        servers with the most members."""
        servers = [self.cfg.server_name]
        counts = collections.Counter(server_of(u) for u in self.joined_members(room_id) or [])
        for server, _ in counts.most_common():
            if len(servers) >= 3:
                break
            if server and server not in servers:
                servers.append(server)
        return servers

    def leave(self, room_id: str) -> None:
        self.hs.call("POST", f"/_matrix/client/v3/rooms/{q(room_id)}/leave", {})
        self.hs.call("POST", f"/_matrix/client/v3/rooms/{q(room_id)}/forget", {})

    # --- links
    def link_object(self, link: Mapping[str, Any]) -> Dict[str, Any]:
        return {"code": link["code"], "url": self.cfg.link_base + link["code"], "space_id": link["space_id"],
                "created_by": link["created_by"], "created_at": link["created_at"],
                "expires_at": link["expires_at"], "max_uses": link["max_uses"], "uses": link["uses"]}

    def create_link(self, space_id: str, user_id: str, raw_body: bytes) -> Dict[str, Any]:
        expires_in, max_uses = parse_create_body(raw_body)
        create, power = self.require_bot(space_id)
        self.require_member(space_id, user_id, create, power, "invite")
        wait = self.links_by_user.retry_after(user_id)
        if wait:
            raise limited(wait)
        now = self.clock()
        for _ in range(10):
            link = {"code": "".join(secrets.choice(ALPHABET) for _ in range(CODE_LENGTH)), "space_id": space_id,
                    "created_by": user_id, "created_at": now,
                    "expires_at": now + expires_in * 1000 if expires_in else None,
                    "max_uses": max_uses, "uses": 0}
            if self.store.insert(link):
                break
        else:
            raise ApiError(500, "M_UNKNOWN", "Could not make a unique code")
        self.links_by_user.hit(user_id)
        log.info("%s made an invite link for %s", user_id, space_id)
        return self.link_object(link)

    def list_links(self, space_id: str, user_id: str) -> Dict[str, Any]:
        create, power = self.require_bot(space_id)
        self.require_member(space_id, user_id, create, power, "invite")
        return {"links": [self.link_object(l) for l in self.store.active(space_id, self.clock())]}

    def revoke_link(self, code: str, user_id: str) -> Dict[str, Any]:
        link = self.store.get(code) if CODE_RE.match(code) else None
        if link is None:
            raise not_found("No such invite link")
        if link["created_by"] != user_id:
            space_id = link["space_id"]
            if self.membership(space_id, user_id) != "join":
                raise forbidden("You are not a member of this space")
            try:
                create = self.create_event(space_id)
                power = self.power_levels(space_id)
            except ApiError as e:
                if e.errcode == "LATTICE_BOT_NOT_IN_SPACE":
                    raise forbidden("Only the link's creator can revoke it now")
                raise
            self.require_member(space_id, user_id, create, power, "state_default")
        self.store.revoke(code, self.clock())
        self.previews.pop(code, None)
        log.info("%s revoked an invite link of %s", user_id, link["space_id"])
        return {}

    def usable_link(self, code: str) -> Dict[str, Any]:
        link = self.store.get(code) if CODE_RE.match(code) else None
        if link is None:
            raise invalid("unknown")
        problem = link_problem(link, self.clock())
        if problem:
            raise invalid(problem)
        return link

    def preview(self, code: str) -> Dict[str, Any]:
        link = self.usable_link(code)
        now = self.clock()
        cached = self.previews.get(code)
        if cached and cached[1] > now:
            return dict(cached[0], expires_at=link["expires_at"])
        space_id = link["space_id"]
        name = topic = None
        status, data = self.state(space_id, "m.room.name")
        if status == 200 and isinstance(data, dict) and isinstance(data.get("name"), str) and data["name"].strip():
            name = data["name"].strip()
        if name is None:
            status, data = self.state(space_id, "m.room.canonical_alias")
            if status == 200 and isinstance(data, dict) and isinstance(data.get("alias"), str):
                name = data["alias"]
        status, data = self.state(space_id, "m.room.topic")
        if status == 200 and isinstance(data, dict) and isinstance(data.get("topic"), str) and data["topic"].strip():
            topic = data["topic"].strip()
        members = self.joined_members(space_id)
        # The helper account is a member too, but not one of the people
        count = None if members is None else len([m for m in members if m != self.cfg.bot_user_id])
        result = {"code": code, "space_id": space_id, "name": name, "topic": topic,
                  "member_count": count, "expires_at": link["expires_at"]}
        if len(self.previews) > 5000:
            self.previews = {k: v for k, v in self.previews.items() if v[1] > now}
        self.previews[code] = (result, now + PREVIEW_CACHE_MS)
        return result

    def redeem(self, code: str, user_id: str) -> Dict[str, Any]:
        self.usable_link(code)
        lock = self.code_locks[int(hashlib.sha256(code.encode()).hexdigest()[:8], 16) % len(self.code_locks)]
        with lock:  # one redeem of a link at a time, so that max_uses holds exactly
            link = self.usable_link(code)
            space_id = link["space_id"]
            self.require_bot(space_id)
            before = self.membership(space_id, user_id)
            if before == "join":
                return {"space_id": space_id, "via": self.via(space_id)}
            status, data = self.hs.call("POST", f"/_matrix/client/v3/rooms/{q(space_id)}/invite", {
                "user_id": user_id, "reason": f"Invite link of {link['created_by']}"})
            if status == 200:
                if before != "invite":
                    self.store.add_use(code, self.clock())
                    log.info("%s redeemed an invite link of %s", user_id, space_id)
                return {"space_id": space_id, "via": self.via(space_id)}
            error = data.get("error") if isinstance(data, dict) and isinstance(data.get("error"), str) else None
            if status == 403:  # a ban, or the space's rules: the homeserver's word
                raise forbidden(error or "The homeserver refused the invite")
            if status == 429:
                retry = data.get("retry_after_ms") if isinstance(data, dict) else None
                raise limited(retry if isinstance(retry, int) else 5000)
            raise homeserver_failed(status, data)

    # --- application service: events from Synapse
    def on_transaction(self, txn_id: str, raw: bytes) -> Dict[str, Any]:
        try:
            body = json.loads(raw.decode("utf-8"))
        except (ValueError, UnicodeDecodeError):
            raise bad_json("The body is not valid JSON")
        if not isinstance(body, dict):
            raise bad_json("The body must be a JSON object")
        events = [e for e in body.get("events") or [] if isinstance(e, dict)]
        if self.store.first_time(txn_id, self.clock()):
            for event in events:
                self.events.put(event)
        return {}

    def _event_worker(self) -> None:
        while not self.stopping.is_set():
            try:
                event = self.events.get(timeout=1)
            except queue.Empty:
                continue
            try:
                self.handle_event(event)
            except Exception:
                log.exception("handling an event failed")
            finally:
                self.events.task_done()

    def forget_previews(self, room_id: str) -> None:
        for code in [c for c, v in list(self.previews.items()) if v[0].get("space_id") == room_id]:
            self.previews.pop(code, None)

    def handle_event(self, event: Mapping[str, Any]) -> None:
        if event.get("type") in PREVIEW_EVENTS and "state_key" in event and isinstance(event.get("room_id"), str):
            # Someone joined or left, or the name changed: the next preview reads it again
            self.forget_previews(event["room_id"])
        if event.get("type") != "m.room.member" or event.get("state_key") != self.cfg.bot_user_id:
            return
        room_id, sender = event.get("room_id"), event.get("sender")
        if not isinstance(room_id, str) or not isinstance(sender, str):
            return
        membership = (event.get("content") or {}).get("membership")
        if membership == "invite":
            self.on_invited(room_id, sender, event)
        elif membership in ("leave", "ban") and sender != self.cfg.bot_user_id:
            self.on_removed(room_id, sender, membership)

    def on_invited(self, room_id: str, inviter: str, event: Mapping[str, Any]) -> None:
        stripped = (event.get("unsigned") or {}).get("invite_room_state") or []
        create = next((s for s in stripped if isinstance(s, dict) and s.get("type") == "m.room.create"), None)
        if create is not None and not is_space(create):
            log.info("declining the invite of %s to %s: not a space", inviter, room_id)
            self.leave(room_id)
            return
        servers = list(dict.fromkeys(s for s in (server_of(inviter), server_of(room_id)) if s))
        status, data = self.hs.call("POST", f"/_matrix/client/v3/join/{q(room_id)}", {},
                                    query={"server_name": servers, "via": servers})
        if status != 200:
            log.warning("could not join %s (invited by %s): %s", room_id, inviter, homeserver_failed(status, data).error)
            return
        with self.create_lock:
            self.creates.pop(room_id, None)
        try:
            create_ev = self.create_event(room_id)
            power = self.power_levels(room_id)
        except ApiError as e:
            log.warning("joined %s but cannot read its state (%s): leaving", room_id, e.error)
            self.leave(room_id)
            return
        if not is_space(create_ev):
            log.info("left %s: not a space", room_id)
            self.leave(room_id)
        elif user_level(create_ev, power, inviter) < required_level(power, "invite"):
            log.info("left %s: %s may not invite there", room_id, inviter)
            self.leave(room_id)
        else:
            log.info("joined the space %s, invited by %s", room_id, inviter)

    def on_removed(self, room_id: str, sender: str, membership: str) -> None:
        revoked = self.store.revoke_space(room_id, self.clock())
        self.hs.call("POST", f"/_matrix/client/v3/rooms/{q(room_id)}/forget", {})
        with self.create_lock:
            self.creates.pop(room_id, None)
        self.forget_previews(room_id)
        log.info("%s by %s from %s: forgot the space, revoked %d link(s)",
                 "banned" if membership == "ban" else "removed", sender, room_id, revoked)

    # --- HTTP
    def handle(self, method: str, target: str, headers: Mapping[str, str], body: bytes, peer: str) -> Response:
        parts = urllib.parse.urlsplit(target)
        path = parts.path
        query = urllib.parse.parse_qs(parts.query)
        is_api = path.startswith(API_PREFIX + "/")
        try:
            if path.startswith(APP_PREFIX + "/"):
                return self.json(200, self.appservice(method, path[len(APP_PREFIX):], query, headers, body))
            if path.startswith(PAGE_PREFIX) and method in ("GET", "HEAD"):
                return self.page(urllib.parse.unquote(path[len(PAGE_PREFIX):]))
            if is_api:
                if method == "OPTIONS":
                    return 204, dict(CORS_HEADERS), b""
                status, result = self.api(method, path[len(API_PREFIX):], headers, body, peer)
                return self.json(status, result, cors=True)
            raise not_found("No such endpoint")
        except ApiError as e:
            return self.json(e.status, e.body(), cors=is_api)
        except Exception:
            log.exception("%s %s failed", method, path)
            return self.json(500, {"errcode": "M_UNKNOWN", "error": "Internal error"}, cors=is_api)

    @staticmethod
    def json(status: int, data: Any, cors: bool = False) -> Response:
        headers = {"Content-Type": "application/json", "Cache-Control": "no-store"}
        if cors:
            headers.update(CORS_HEADERS)
        return status, headers, json.dumps(data).encode("utf-8")

    def client_ip(self, headers: Mapping[str, str], peer: str) -> str:
        # Traefik, the only way in from outside, replaces both headers with what it sees
        real = (headers.get("X-Real-Ip") or "").strip()
        if real:
            return real
        forwarded = (headers.get("X-Forwarded-For") or "").split(",")[0].strip()
        return forwarded or peer

    @staticmethod
    def bearer(headers: Mapping[str, str]) -> str:
        auth = (headers.get("Authorization") or "").strip()
        return auth[7:].strip() if auth[:7].lower() == "bearer " else ""

    def authenticate_access(self, headers: Mapping[str, str]) -> str:
        """Create, list and revoke: the caller's Matrix access token, a user of this server."""
        token = self.bearer(headers)
        if not token:
            raise ApiError(401, "M_MISSING_TOKEN",
                           "A Matrix access token is needed: Authorization: Bearer <access token>")
        return self.access.verify(token)

    def authenticate_openid(self, headers: Mapping[str, str]) -> str:
        """Redeem: an OpenID token of the caller's homeserver, any server."""
        token = self.bearer(headers)
        server_name = (headers.get("X-Matrix-Server-Name") or "").strip()
        if not token:
            raise unauthorized("An OpenID token is needed: Authorization: Bearer <access_token>")
        if not server_name:
            raise unauthorized("X-Matrix-Server-Name is missing")
        return self.openid.verify(server_name, token)

    def api(self, method: str, path: str, headers: Mapping[str, str], body: bytes, peer: str) -> Tuple[int, Any]:
        seg = [urllib.parse.unquote(s) for s in path.strip("/").split("/")]
        if seg[:1] != ["v1"]:
            raise not_found("No such endpoint")
        seg = seg[1:]
        if seg == ["info"] and method == "GET":
            return 200, {"version": API_VERSION, "bot_user_id": self.cfg.bot_user_id, "link_base": self.cfg.link_base}
        if seg == ["health"] and method == "GET":
            with self.health_lock:
                health = dict(self.health)
            if health.get("checked_at") is None or self.clock() - health["checked_at"] > HEALTH_MAX_AGE_MS:
                health = self.check_health()
            return (200 if health["ok"] else 503), health
        if len(seg) == 3 and seg[0] == "spaces" and seg[2] == "links" and method in ("GET", "POST"):
            space_id = seg[1]
            if not ROOM_ID_RE.match(space_id):
                raise not_found("Not a room ID")
            user = self.authenticate_access(headers)
            if method == "POST":
                return 201, self.create_link(space_id, user, body)
            return 200, self.list_links(space_id, user)
        if len(seg) == 2 and seg[0] == "links" and method == "GET":
            return 200, self.preview(seg[1])
        if len(seg) == 2 and seg[0] == "links" and method == "DELETE":
            return 200, self.revoke_link(seg[1], self.authenticate_access(headers))
        if len(seg) == 3 and seg[0] == "links" and seg[2] == "redeem" and method == "POST":
            wait = self.redeems_by_ip.take(self.client_ip(headers, peer))
            if wait:
                raise limited(wait)
            user = self.authenticate_openid(headers)
            wait = self.redeems_by_user.take(user)
            if wait:
                raise limited(wait)
            return 200, self.redeem(seg[1], user)
        raise not_found("No such endpoint")

    def appservice(self, method: str, path: str, query: Mapping[str, List[str]], headers: Mapping[str, str],
                   body: bytes) -> Dict[str, Any]:
        auth = (headers.get("Authorization") or "").strip()
        token = auth[7:].strip() if auth[:7].lower() == "bearer " else (query.get("access_token") or [""])[0]
        if not token:
            raise ApiError(401, "M_UNAUTHORIZED", "Missing token")
        if not secrets.compare_digest(token.encode(), self.cfg.hs_token.encode()):
            raise forbidden("Wrong hs_token")
        seg = [urllib.parse.unquote(s) for s in path.strip("/").split("/")]
        if len(seg) == 2 and seg[0] == "transactions" and method == "PUT":
            return self.on_transaction(seg[1], body)
        if seg == ["ping"] and method == "POST":
            return {}
        if len(seg) == 2 and seg[0] == "users" and method == "GET":
            if seg[1] == self.cfg.bot_user_id:
                return {}
            raise not_found("No such user")
        raise not_found("Not here")

    # --- the page
    def page(self, code: str) -> Response:
        try:
            info = self.preview(code)
        except ApiError as e:
            if e.errcode != "LATTICE_INVITE_INVALID":
                raise
            info = None
        url = self.cfg.link_base + code
        body = render_page(info, url, self.cfg.releases_url).encode("utf-8")
        headers = {
            "Content-Type": "text/html; charset=utf-8",
            "Cache-Control": "no-cache",
            "Content-Security-Policy": "default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; "
                                       "form-action 'none'; frame-ancestors 'none'",
            "Referrer-Policy": "no-referrer",
            "X-Content-Type-Options": "nosniff",
        }
        return (200 if info else 410), headers, body


# --------------------------------------------------------------------------------------------
# The page at /invite/{code}

MARK_SVG = (
    '<svg class="mark" viewBox="0 0 64 64" aria-hidden="true">'
    '<rect x="2" y="2" width="60" height="60" rx="14" fill="#101013" stroke="#26262d"/>'
    '<rect x="14" y="24" width="8" height="16" rx="4" fill="#6875f5"/>'
    '<rect x="28" y="16" width="8" height="32" rx="4" fill="#eef0ff"/>'
    '<rect x="42" y="21" width="8" height="22" rx="4" fill="#6875f5"/></svg>')

PAGE_CSS = """
:root{color-scheme:dark;--bg:#0a0a0c;--card:#151518;--line:#202025;--field:#101013;--text:#f0f0f3;
--muted:#8d8d97;--accent:#6875f5;--accent-hover:#7d88f7;--speak:#3ba55d}
@media (prefers-color-scheme:light){:root{color-scheme:light;--bg:#eceef2;--card:#fff;--line:#e1e6ec;
--field:#f6f7f9;--text:#1b1d22;--muted:#656d77;--accent:#4f5bd5;--accent-hover:#3f4bc4}}
*{box-sizing:border-box}
body{margin:0;min-height:100vh;display:flex;align-items:center;justify-content:center;padding:24px;
background:var(--bg);color:var(--text);font:15px/1.5 system-ui,-apple-system,"Segoe UI",Roboto,
"Helvetica Neue",Arial,sans-serif}
main{width:100%;max-width:440px;background:var(--card);border:1px solid var(--line);border-radius:16px;
padding:32px;text-align:center}
.mark{width:56px;height:56px}
.kicker{margin:20px 0 4px;color:var(--muted);font-size:12px;font-weight:600;letter-spacing:.06em;
text-transform:uppercase}
h1{margin:0 0 8px;font-size:22px;line-height:1.3;overflow-wrap:anywhere}
.topic{margin:0 0 12px;color:var(--muted);white-space:pre-line;overflow-wrap:anywhere;
display:-webkit-box;-webkit-line-clamp:4;-webkit-box-orient:vertical;overflow:hidden}
.members{margin:0 0 24px;color:var(--muted);font-size:13px}
.members::before{content:"";display:inline-block;width:8px;height:8px;margin-right:6px;border-radius:50%;
background:var(--speak)}
.button{display:block;padding:12px 16px;border-radius:8px;background:var(--accent);color:#fff;
font-weight:600;text-decoration:none}
.button:hover,.button:focus-visible{background:var(--accent-hover)}
.button:focus-visible{outline:2px solid var(--text);outline-offset:2px}
.how{margin:16px 0 8px;color:var(--muted);font-size:13px}
.link{display:block;padding:8px 12px;border:1px solid var(--line);border-radius:8px;background:var(--field);
font:13px/1.4 ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;overflow-wrap:anywhere;user-select:all}
footer{margin-top:24px;padding-top:16px;border-top:1px solid var(--line);color:var(--muted);font-size:13px}
footer a{color:var(--accent)}
"""


def render_page(info: Optional[Mapping[str, Any]], url: str, releases_url: str) -> str:
    e = html.escape
    footer = (f'<footer>No Lattice yet? <a href="{e(releases_url)}" rel="noreferrer">Get the latest '
              f'release</a></footer>')
    if info is None:
        title = "This invite is invalid or has expired"
        description = "Ask whoever sent it for a new one."
        content = (f'{MARK_SVG}<h1 style="margin-top:20px">{e(title)}</h1>'
                   f'<p class="topic">{e(description)}</p>{footer}')
    else:
        name = info.get("name") or "a Lattice space"
        title = f"Join {name} on Lattice"
        description = info.get("topic") or "You've been invited to join a space on Lattice."
        count = info.get("member_count")
        members = ""
        if isinstance(count, int):
            members = f'<p class="members">{count} member{"" if count == 1 else "s"}</p>'
        topic = f'<p class="topic">{e(info["topic"])}</p>' if info.get("topic") else ""
        open_url = "lattice://invite?url=" + urllib.parse.quote(url, safe="")
        content = (f'{MARK_SVG}<p class="kicker">You\'ve been invited to join</p><h1>{e(name)}</h1>{topic}'
                   f'{members}<a class="button" href="{e(open_url)}">Open in Lattice</a>'
                   f'<p class="how">In Lattice: <strong>Join a space</strong> → paste this link</p>'
                   f'<span class="link">{e(url)}</span>{footer}')
    return ("<!doctype html>\n<html lang=\"en\"><head><meta charset=\"utf-8\">"
            "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">"
            "<meta name=\"referrer\" content=\"no-referrer\"><meta name=\"robots\" content=\"noindex\">"
            "<meta name=\"theme-color\" content=\"#0a0a0c\">"
            f"<title>{e(title)}</title>"
            f"<meta property=\"og:site_name\" content=\"Lattice\"><meta property=\"og:title\" content=\"{e(title)}\">"
            f"<meta property=\"og:description\" content=\"{e(description)}\">"
            f"<style>{PAGE_CSS}</style></head><body><main>{content}</main></body></html>\n")


# --------------------------------------------------------------------------------------------
# HTTP server


class Handler(BaseHTTPRequestHandler):
    server_version = "lattice-invites"
    sys_version = ""

    def _serve(self) -> None:
        length = self.headers.get("Content-Length")
        try:
            size = int(length) if length else 0
        except ValueError:
            size = -1
        if size < 0 or size > MAX_BODY:
            status, headers, body = Service.json(413 if size > MAX_BODY else 400,
                                                 {"errcode": "M_BAD_JSON", "error": "Body too large or unreadable"})
            self.close_connection = True
        else:
            raw = self.rfile.read(size) if size else b""
            service: Service = self.server.service  # type: ignore[attr-defined]
            status, headers, body = service.handle(self.command, self.path, self.headers, raw, self.client_address[0])
        self.send_response(status)
        for k, v in headers.items():
            self.send_header(k, v)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    do_GET = do_POST = do_PUT = do_DELETE = do_OPTIONS = do_HEAD = _serve

    def log_message(self, format: str, *args: Any) -> None:  # noqa: A002 (the base class's name)
        log.debug("%s %s", self.address_string(), format % args)


class Server(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = True

    def __init__(self, address: Tuple[str, int], service: Service):
        super().__init__(address, Handler)
        self.service = service


def make_server(service: Service, host: str = "0.0.0.0", port: int = 8080) -> Server:
    return Server((host, port), service)


def main(argv: List[str]) -> int:
    logging.basicConfig(level=os.environ.get("LATTICE_INVITES_LOG_LEVEL", "INFO").upper(),
                        format="%(asctime)s %(levelname)s %(message)s")
    bind = os.environ.get("LATTICE_INVITES_BIND", "0.0.0.0:8080")
    host, _, port = bind.rpartition(":")
    if argv[:1] == ["snapshot"] and len(argv) == 2:
        snapshot(os.environ.get("LATTICE_INVITES_DB", "/data/invites.sqlite3"), argv[1])
        return 0
    if argv[:1] == ["healthcheck"]:
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{port}{API_PREFIX}/v1/info", timeout=5) as r:
                return 0 if r.status == 200 else 1
        except (OSError, urllib.error.URLError):
            return 1
    if argv:
        print(__doc__, file=sys.stderr)
        return 2
    cfg = Config.from_env()
    service = Service(cfg)
    server = make_server(service, host or "0.0.0.0", int(port))

    def stop(_signum: int, _frame: Any) -> None:
        raise KeyboardInterrupt

    signal.signal(signal.SIGTERM, stop)
    service.start()
    log.info("listening on %s for %s (%d link(s) stored)", bind, cfg.server_name, service.store.count())
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        service.stop()
        server.server_close()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
