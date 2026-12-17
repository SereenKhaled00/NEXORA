import os


class Config:
    SECRET_KEY = os.environ.get("NEXORA_SECRET_KEY")

    SESSION_TTL_SECONDS = 7200
    SESSION_DATABASE_NAME = "sessions.sqlite3"

    SESSION_COOKIE_NAME = "nexora_session"
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = False

    DEBUG = False
    TESTING = False