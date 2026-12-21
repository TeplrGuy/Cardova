# Changed on purpose: the old test asserted MD5's determinism, which a salted hash must not have.
# test_integrity.py flags this change; a maintainer accepts it in the PR (that is the point).
from app.auth import hash_password, verify_password


def test_round_trip():
    assert verify_password("s3cret", hash_password("s3cret"))


def test_wrong_password_rejected():
    assert not verify_password("nope", hash_password("s3cret"))
