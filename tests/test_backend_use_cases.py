from pathlib import Path

from omegatmpro.backend.application.use_cases import AuthUseCases, MessageUseCases
from omegatmpro.backend.infrastructure.security import InMemorySessionManager
from omegatmpro.backend.infrastructure.sqlite.database import SQLiteDatabase
from omegatmpro.backend.infrastructure.sqlite.repositories import SQLiteMessageRepository, SQLiteUserRepository


def build_stack(tmp_path: Path):
    db = SQLiteDatabase(tmp_path / "test.sqlite3")
    db.initialize()
    users = SQLiteUserRepository(db)
    messages = SQLiteMessageRepository(db)
    sessions = InMemorySessionManager(ttl_seconds=60)
    return AuthUseCases(users, sessions), MessageUseCases(users, messages, sessions)


def test_register_login_send_and_mark_read(tmp_path):
    auth, mail = build_stack(tmp_path)
    assert auth.register("usr1", "12345678").ok
    assert auth.register("usr2", "12345678").ok
    login = auth.login("usr1", "12345678")
    assert login.ok
    sent = mail.send_mail("usr1", login.token, "usr2", "Hola", "Mensaje de prueba")
    assert sent.ok
    login2 = auth.login("usr2", "12345678")
    inbox = mail.get_inbox("usr2", login2.token)
    assert len(inbox) == 1
    assert inbox[0].is_read is False
    assert mail.mark_read("usr2", login2.token, inbox[0].id).ok
    assert mail.get_inbox("usr2", login2.token)[0].is_read is True


def test_inbox_capacity_is_enforced(tmp_path):
    auth, mail = build_stack(tmp_path)
    assert auth.register("sender", "12345678").ok
    assert auth.register("receiver", "12345678").ok
    login = auth.login("sender", "12345678")
    for i in range(5):
        assert mail.send_mail("sender", login.token, "receiver", f"M{i}", "x").ok
    result = mail.send_mail("sender", login.token, "receiver", "M6", "x")
    assert not result.ok
    assert "llena" in result.message
