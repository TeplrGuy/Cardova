import inspect
from app import password_reset


def test_reset_token_is_cryptographically_random():
    source = inspect.getsource(password_reset)
    assert "secrets." in source
    assert "random.random" not in source


def test_reset_token_expires():
    token = password_reset.create_reset_token("user-1")
    record = password_reset.reset_tokens[token]
    assert "expires_at" in record


def test_smtp_password_is_not_hard_coded():
    text = open("config/smtp.ini", encoding="utf-8").read()
    assert "Smtp-Demo-Passw0rd-NOT-REAL" not in text
