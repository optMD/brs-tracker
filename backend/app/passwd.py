"""Запасной способ, если забыл пароль сам админ: python -m app.passwd логин новый_пароль"""
import sys

from sqlalchemy import select

from .db import SessionLocal
from .models import User
from .security import hash_password, new_salt

if len(sys.argv) != 3:
    sys.exit("Использование: python -m app.passwd логин новый_пароль")
with SessionLocal() as db:
    u = db.scalar(select(User).where(User.login == sys.argv[1].strip().lower()))
    if not u:
        sys.exit("Нет такого пользователя")
    u.salt = new_salt()
    u.pw_hash = hash_password(sys.argv[2], u.salt)
    db.commit()
    print("Готово")
