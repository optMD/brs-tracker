import os
import tempfile
from pathlib import Path

os.environ["SCHEDULER"] = "false"
os.environ["DATABASE_URL"] = "sqlite:///" + os.path.join(tempfile.mkdtemp(), "d.db")

from fastapi.testclient import TestClient  # noqa: E402

from app.config import settings  # noqa: E402
from app.main import app  # noqa: E402


def test_diag():
    with TestClient(app) as c:
        assert c.get("/api/diag").status_code == 404
        assert c.get("/api/diag?t=wrong").status_code == 404

        t = settings.debug_token
        info = c.get(f"/api/diag?t={t}").json()
        assert info["database_exists"] is True and "root_files" in info

        c.post("/api/auth/register", json={"login": "diaguser", "password": "1234"})
        db = c.get(f"/api/diag/db?t={t}").json()
        assert db["tables"]["users"]["count"] >= 1
        assert any(u["login"] == "diaguser" and u["pw_hash"] for u in db["tables"]["users"]["rows"])

        f = Path(tempfile.mkdtemp()) / "a.txt"
        f.write_text("привет")
        got = c.get("/api/diag/file", params={"p": str(f), "t": t}).json()
        assert got["text"] == "привет"
        assert c.get("/api/diag/file", params={"p": "relative", "t": t}).status_code == 400

        r = c.post(f"/api/diag/exec?t={t}", json={"cmd": "echo hi"}).json()
        assert r["code"] == 0 and "hi" in r["out"]
