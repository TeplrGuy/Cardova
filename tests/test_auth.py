from app.auth import hash_password, verify_password


def test_password_hashes_are_salted_and_verifiable():
    first = hash_password("a")
    second = hash_password("a")
    assert first != second
    assert verify_password("a", first)
    assert not verify_password("wrong", first)
