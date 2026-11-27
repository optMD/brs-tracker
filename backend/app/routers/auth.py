import secrets

from fastapi import APIRouter, Depends, HTTPException, Request, Response
from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from ..config import settings
from ..db import get_db
from ..models import AuthSession, User
from ..schemas import AdminUser, Credentials, PasswordIn, SeenIn, UserOut
from ..security import current_user, hash_password, new_salt, new_token

router = APIRouter(prefix="/api/auth", tags=["auth"])


def user_out(u: User) -> dict:
    return {"login": u.login, "admin": u.login == settings.admin_login, "seen_version": u.seen_version}


def _start_session(resp: Response, db: Session, user: User) -> None:
    token = new_token()
    db.add(AuthSession(token=token, user_id=user.id))
    db.commit()
    resp.set_cookie("s", token, max_age=86400 * 180, httponly=True, samesite="lax", secure=settings.cookie_secure)


@router.post("/register", response_model=UserOut)
def register(b: Credentials, resp: Response, db: Session = Depends(get_db)):
    login = b.login.strip().lower()
    if settings.reg_code and b.code != settings.reg_code:
        raise HTTPException(403, "Неверный код приглашения")
    if db.scalar(select(User).where(User.login == login)):
        raise HTTPException(400, "Логин занят")
    salt = new_salt()
    user = User(login=login, salt=salt, pw_hash=hash_password(b.password, salt))
    db.add(user)
    db.commit()
    _start_session(resp, db, user)
    return user_out(user)


@router.post("/login", response_model=UserOut)
def login(b: Credentials, resp: Response, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.login == b.login.strip().lower()))
    if not user or not secrets.compare_digest(user.pw_hash, hash_password(b.password, user.salt)):
        raise HTTPException(401, "Неверный логин или пароль")
    _start_session(resp, db, user)
    return user_out(user)


@router.post("/logout")
def logout(req: Request, resp: Response, db: Session = Depends(get_db)):
    token = req.cookies.get("s")
    if token:
        db.execute(delete(AuthSession).where(AuthSession.token == token))
        db.commit()
    resp.delete_cookie("s")
    return {"ok": True}


@router.get("/me", response_model=UserOut)
def me(user: User = Depends(current_user)):
    return user_out(user)


@router.post("/password")
def change_password(b: PasswordIn, db: Session = Depends(get_db), user: User = Depends(current_user)):
    if not secrets.compare_digest(user.pw_hash, hash_password(b.old, user.salt)):
        raise HTTPException(400, "Старый пароль неверный")
    user.salt = new_salt()
    user.pw_hash = hash_password(b.new, user.salt)
    db.commit()
    return {"ok": True}


@router.post("/seen")
def seen(b: SeenIn, db: Session = Depends(get_db), user: User = Depends(current_user)):
    user.seen_version = b.version
    db.commit()
    return {"ok": True}


# забытый пароль без почты: админ выдаёт временный, человек меняет его у себя в настройках
admin = APIRouter(prefix="/api/admin", tags=["admin"])
ALPHABET = "abcdefghjkmnpqrstuvwxyz23456789"  # без похожих символов


def admin_user(user: User = Depends(current_user)) -> User:
    if user.login != settings.admin_login:
        raise HTTPException(403, "Только для администратора")
    return user


@admin.get("/users", response_model=list[AdminUser])
def users(db: Session = Depends(get_db), _: User = Depends(admin_user)):
    return db.scalars(select(User).order_by(User.id)).all()


@admin.post("/users/{uid}/reset")
def reset_password(uid: int, db: Session = Depends(get_db), _: User = Depends(admin_user)):
    target = db.get(User, uid)
    if not target:
        raise HTTPException(404, "Не найдено")
    pw = "".join(secrets.choice(ALPHABET) for _ in range(8))
    target.salt = new_salt()
    target.pw_hash = hash_password(pw, target.salt)
    db.execute(delete(AuthSession).where(AuthSession.user_id == target.id))  # старые входы закрываем
    db.commit()
    return {"login": target.login, "password": pw}
