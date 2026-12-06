"""Публикация расписания отдельной страницей и резервные копии базы."""
import os
import sqlite3
import tempfile
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from ..config import settings
from ..security import current_user

router = APIRouter(prefix="/api/share", tags=["share"])


class PageIn(BaseModel):
    title: str = Field(min_length=1, max_length=120)
    html: str = Field(min_length=1, max_length=2_000_000)
    name: str = Field("", max_length=120)


@router.post("")
def publish(b: PageIn, user=Depends(current_user)):
    folder = Path(settings.static_dir) / "p"
    folder.mkdir(parents=True, exist_ok=True)
    name = (b.name or b.title).strip().lower().replace(" ", "-")
    target = folder / f"{name}.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(b.html, encoding="utf-8")
    return {"url": f"/p/{name}.html", "author": user.login}


def _database_file() -> Path:
    url = settings.database_url
    if not url.startswith("sqlite:///"):
        raise HTTPException(400, "Копия доступна только для SQLite")
    return Path(url[len("sqlite:///"):])


@router.get("/backup")
def backup(user=Depends(current_user)):
    src = _database_file()
    if not src.exists():
        raise HTTPException(404, "База не найдена")
    fd, tmp = tempfile.mkstemp(prefix="brs-backup-", suffix=".sqlite")
    os.close(fd)
    source = sqlite3.connect(f"file:{src}?mode=ro", uri=True)
    target = sqlite3.connect(tmp)
    try:
        source.backup(target)
    finally:
        source.close()
        target.close()
    return FileResponse(
        tmp,
        media_type="application/x-sqlite3",
        filename="brs-backup.sqlite",
        headers={"X-Backup-For": user.login},
    )
