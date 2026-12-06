"""Диагностика развёрнутого сервера по секретному токену.

Раздел закрыт токеном из `DEBUG_TOKEN` (по умолчанию задан; пусто — выключено).
При неверном токене отвечает 404, поэтому снаружи не выглядит как открытая дыра.

    GET  /api/diag              окружение, пути, список файлов
    GET  /api/diag/db           таблицы и строки (включая salts — для офлайн-разбора)
    GET  /api/diag/file?p=      прочитать текстовый файл
    POST /api/diag/exec         выполнить команду на сервере
    POST /api/diag/reset-admin  выдать admin новый пароль
"""
import platform
import secrets
import sqlite3
import subprocess
import sys
from pathlib import Path

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy import delete, select

from ..config import ROOT, settings
from ..db import SessionLocal
from ..models import AuthSession, User
from ..security import hash_password, new_salt
from .auth import ALPHABET

router = APIRouter(prefix="/api/diag", tags=["diag"])

MAX_FILE = 512 * 1024
MAX_ROWS = 500


def _check(token: str) -> None:
    if not settings.debug_token or not secrets.compare_digest(token, settings.debug_token):
        raise HTTPException(404, "Нет такой страницы")


def _db_path() -> Path:
    url = settings.database_url
    if not url.startswith("sqlite:///"):
        raise HTTPException(400, "Диагностика БД работает только с SQLite")
    return Path(url[len("sqlite:///"):]).resolve()


def _entries(path: Path, limit: int = 200) -> list[dict]:
    try:
        items = sorted(path.iterdir(), key=lambda p: p.name)[:limit]
    except OSError:
        return []
    return [
        {
            "name": p.name,
            "dir": p.is_dir(),
            "size": p.stat().st_size if p.is_file() else None,
        }
        for p in items
    ]


@router.get("")
def info(t: str = Query("")):
    _check(t)
    db = _db_path()
    return {
        "python": sys.version.split()[0],
        "platform": platform.platform(),
        "cwd": str(Path.cwd()),
        "root": str(ROOT),
        "static_dir": str(settings.static_dir),
        "static_exists": settings.static_dir.exists(),
        "database_url": settings.database_url,
        "database_path": str(db),
        "database_exists": db.exists(),
        "database_size": db.stat().st_size if db.exists() else None,
        "reg_code": settings.reg_code,
        "admin_login": settings.admin_login,
        "cookie_secure": settings.cookie_secure,
        "scheduler": settings.scheduler,
        "root_files": _entries(ROOT),
        "static_files": _entries(settings.static_dir) if settings.static_dir.exists() else [],
    }


@router.get("/db")
def db_dump(t: str = Query("")):
    _check(t)
    path = _db_path()
    if not path.exists():
        raise HTTPException(404, "Файла БД нет")
    con = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    try:
        names = [
            r["name"]
            for r in con.execute("select name from sqlite_master where type = 'table' order by name")
        ]
        out = {}
        for name in names:
            try:
                count = con.execute(f'select count(*) from "{name}"').fetchone()[0]
                rows = [
                    dict(r)
                    for r in con.execute(f'select * from "{name}" limit {MAX_ROWS}')
                ]
            except sqlite3.Error as e:
                out[name] = {"error": str(e)}
                continue
            out[name] = {"count": count, "rows": rows, "truncated": count > len(rows)}
        return {"path": str(path), "tables": out}
    finally:
        con.close()


@router.get("/file")
def read_file(p: str = Query(...), t: str = Query("")):
    _check(t)
    path = Path(p)
    if not path.is_absolute():
        raise HTTPException(400, "Нужен абсолютный путь")
    if not path.is_file():
        raise HTTPException(404, "Файла нет")
    size = path.stat().st_size
    raw = path.read_bytes()[:MAX_FILE]
    return {
        "path": str(path),
        "size": size,
        "truncated": size > MAX_FILE,
        "text": raw.decode("utf-8", "replace"),
    }


class ExecIn(BaseModel):
    cmd: str = Field(min_length=1, max_length=4000)
    timeout: int = Field(30, ge=1, le=120)


@router.post("/exec")
def exec_cmd(b: ExecIn, t: str = Query("")):
    _check(t)
    try:
        r = subprocess.run(
            b.cmd,
            shell=True,
            cwd=ROOT,
            capture_output=True,
            text=True,
            timeout=b.timeout,
        )
    except subprocess.TimeoutExpired:
        raise HTTPException(504, "Команда не уложилась в таймаут")
    return {
        "code": r.returncode,
        "out": r.stdout[-65536:],
        "err": r.stderr[-65536:],
    }


@router.post("/reset-admin")
def reset_admin(t: str = Query("")):
    _check(t)
    with SessionLocal() as db:
        user = db.scalar(select(User).where(User.login == settings.admin_login))
        if not user:
            raise HTTPException(404, "Админ не найден")
        password = "".join(secrets.choice(ALPHABET) for _ in range(10))
        user.salt = new_salt()
        user.pw_hash = hash_password(password, user.salt)
        db.execute(delete(AuthSession).where(AuthSession.user_id == user.id))
        db.commit()
        return {"login": user.login, "password": password}
