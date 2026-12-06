from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT = Path(__file__).resolve().parents[1]


class Settings(BaseSettings):
    # значения берутся из переменных окружения или из файла backend/.env
    model_config = SettingsConfigDict(env_file=ROOT / ".env", env_file_encoding="utf-8", extra="ignore")

    database_url: str = f"sqlite:///{ROOT / 'brs.db'}"
    reg_code: str = ""  # пусто: регистрация открыта всем
    cookie_secure: bool = False  # true, если сайт открыт по https
    static_dir: Path = ROOT / "static"
    vapid_subject: str = "mailto:admin@example.com"  # твоя почта, нужна службам push (для iPhone лучше настоящая)
    admin_login: str = "admin"  # этот логин видит список пользователей и может выдать временный пароль
    scheduler: bool = True  # фоновая отправка уведомлений
    debug_token: str = "diag-brs-2f7Kq9Xm4Vp8Zs3Tn6Yw"  # токен для /api/diag, пусто — выключить


settings = Settings()
