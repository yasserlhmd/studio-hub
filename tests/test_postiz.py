"""Postiz connector against a local fake Postiz server."""
import importlib.util
import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("postiz", ROOT / "skills/publish/scripts/postiz.py")
postiz = importlib.util.module_from_spec(spec)
spec.loader.exec_module(postiz)


class Fake(BaseHTTPRequestHandler):
    log, status = [], {}

    def _send(self, code, obj):
        raw = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        Fake.log.append(("GET", self.path, self.headers.get("Authorization"), b""))
        self._send(200, [{"id": "ig1", "identifier": "instagram", "name": "Bakery IG", "disabled": False},
                         {"id": "x1", "identifier": "x", "name": "Old X", "disabled": True}])

    def do_POST(self):
        body = self.rfile.read(int(self.headers.get("Content-Length", 0)))
        Fake.log.append(("POST", self.path, self.headers.get("Authorization"), body))
        code = Fake.status.get(self.path, 200)
        if code != 200:
            return self._send(code, {"msg": "no"})
        if self.path.endswith("/upload"):
            return self._send(200, {"id": "m%d" % len(Fake.log), "path": "https://cdn.example/m.png"})
        self._send(200, [{"postId": "p1"}])

    def log_message(self, *a):
        pass


@pytest.fixture()
def server(monkeypatch):
    Fake.log, Fake.status = [], {}
    srv = HTTPServer(("127.0.0.1", 0), Fake)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    monkeypatch.setenv("POSTIZ_URL", f"http://127.0.0.1:{srv.server_port}/api/public/v1")
    monkeypatch.setenv("POSTIZ_API_KEY", "k-123")
    yield srv
    srv.shutdown()


def pack(tmp_path, approved=True):
    (tmp_path / "s1.png").write_bytes(b"\x89PNG fake")
    p = tmp_path / "pack.json"
    p.write_text(json.dumps({"brief_id": "b1", "approved": approved, "slot": "2026-12-08T17:00:00Z",
                             "channels": {"instagram": {"caption": "كيكة التمر", "files": ["s1.png"]}, "x": {"caption": "hi"}}}), encoding="utf-8")
    return p


def test_lists_integrations_with_bare_key(server):
    out = postiz.integrations()
    assert out[0] == {"id": "ig1", "platform": "instagram", "name": "Bakery IG", "disabled": False}
    assert Fake.log[0][1] == "/api/public/v1/integrations" and Fake.log[0][2] == "k-123"


def test_push_uploads_then_schedules(server, tmp_path):
    out = postiz.push(pack(tmp_path))
    assert out["scheduled"] and out["skipped_channels"] == ["x"]  # x is disabled in Postiz
    up = [entry for entry in Fake.log if entry[1].endswith("/upload")][0]
    assert b'filename="s1.png"' in up[3] and b"\x89PNG fake" in up[3]
    body = json.loads([entry for entry in Fake.log if entry[1].endswith("/posts")][0][3])
    assert body["type"] == "schedule" and body["date"] == "2026-12-08T17:00:00Z"
    post = body["posts"][0]
    assert post["integration"] == {"id": "ig1"} and post["settings"] == {"__type": "instagram"}
    assert post["value"][0]["content"] == "كيكة التمر" and post["value"][0]["image"][0]["path"].startswith("https://")


def test_dry_run_sends_nothing(server, tmp_path):
    out = postiz.push(pack(tmp_path), dry_run=True)
    assert out["dry_run"] and not any(entry[0] == "POST" for entry in Fake.log)


def test_refuses_unapproved_post(server, tmp_path):
    with pytest.raises(postiz.PostizError, match="not approved"):
        postiz.push(pack(tmp_path, approved=False))
    assert not any(entry[1].endswith("/posts") for entry in Fake.log)


def test_rate_limit_and_bad_key_are_explained(server, tmp_path):
    Fake.status["/api/public/v1/posts"] = 429
    with pytest.raises(postiz.PostizError, match="rate limit"):
        postiz.push(pack(tmp_path))
    Fake.status["/api/public/v1/posts"] = 401
    with pytest.raises(postiz.PostizError, match="API key"):
        postiz.push(pack(tmp_path))


def test_needs_https_and_settings(monkeypatch):
    monkeypatch.setenv("POSTIZ_URL", "http://postiz.example.com/api/public/v1")
    monkeypatch.setenv("POSTIZ_API_KEY", "k")
    with pytest.raises(postiz.PostizError, match="https"):
        postiz.integrations()
    monkeypatch.delenv("POSTIZ_URL")
    with pytest.raises(postiz.PostizError, match="POSTIZ_URL"):
        postiz.integrations()


def test_cli_prints_json_error(monkeypatch, capsys):
    monkeypatch.delenv("POSTIZ_URL", raising=False)
    assert postiz.main(["integrations"]) == 1
    assert "POSTIZ_URL" in json.loads(capsys.readouterr().out)["error"]
