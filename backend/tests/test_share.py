import os
import tempfile

os.environ["SCHEDULER"] = "false"
os.environ["DATABASE_URL"] = "sqlite:///" + os.path.join(tempfile.mkdtemp(), "s.db")

from fastapi.testclient import TestClient  # noqa: E402

from app.config import settings  # noqa: E402
from app.main import app  # noqa: E402


def test_share(monkeypatch, tmp_path):
    monkeypatch.setattr(settings, "static_dir", tmp_path)

    with TestClient(app) as anon:
        assert anon.get("/api/share/backup").status_code == 401
        assert anon.post("/api/share", json={"title": "x", "html": "<h1>x</h1>"}).status_code == 401

    with TestClient(app) as c:
        c.post("/api/auth/register", json={"login": "sharer", "password": "1234"})

        r = c.post(
            "/api/share",
            json={"title": "расписание группы", "html": "<h1>Привет</h1>"},
        ).json()
        assert r["url"] == "/p/расписание-группы.html"
        assert (tmp_path / "p" / "расписание-группы.html").read_text() == "<h1>Привет</h1>"

        c.post("/api/share", json={"title": "главная", "html": "<h1>Новая главная</h1>", "name": "../index"})
        assert (tmp_path / "index.html").read_text() == "<h1>Новая главная</h1>"

        b = c.get("/api/share/backup")
        assert b.status_code == 200
        assert b.content.startswith(b"SQLite format 3\x00")
        assert b.headers["x-backup-for"] == "sharer"
