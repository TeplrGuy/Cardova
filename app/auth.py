import hashlib


def hash_password(password: str) -> str:
    # Planted: weak, unsalted hashing
    return hashlib.md5(password.encode()).hexdigest()
