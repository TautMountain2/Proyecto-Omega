"""Seed demo users directly through the backend application layer."""
from omegatmpro.backend.application.use_cases import AuthUseCases
from omegatmpro.backend.config import load_settings
from omegatmpro.backend.infrastructure.security import InMemorySessionManager
from omegatmpro.backend.infrastructure.sqlite.database import SQLiteDatabase
from omegatmpro.backend.infrastructure.sqlite.repositories import SQLiteUserRepository

settings = load_settings()
db = SQLiteDatabase(settings.database_path)
db.initialize()
users = SQLiteUserRepository(db)
auth = AuthUseCases(users, InMemorySessionManager())
for username in ["usr1", "usr2", "usr3"]:
    result = auth.register(username, "12345678")
    print(username, result.message)
