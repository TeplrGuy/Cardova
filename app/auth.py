import os
from functools import lru_cache
from uuid import UUID

import jwt
from flask import abort, current_app, request
from jwt.exceptions import (
    InvalidTokenError,
    PyJWKClientConnectionError,
    PyJWKClientError,
)
from werkzeug.security import check_password_hash, generate_password_hash


def hash_password(password: str) -> str:
    return generate_password_hash(password)


def verify_password(password: str, stored: str) -> bool:
    return check_password_hash(stored, password)


@lru_cache(maxsize=4)
def _signing_keys(tenant: str) -> jwt.PyJWKClient:
    return jwt.PyJWKClient(
        f"https://login.microsoftonline.com/{tenant}/discovery/v2.0/keys",
        timeout=5,
    )


def current_user() -> str:
    authorization = request.headers.get("Authorization", "").split()
    if len(authorization) != 2 or authorization[0].lower() != "bearer":
        abort(401)

    try:
        tenant = str(UUID(os.environ["ENTRA_TENANT_ID"]))
        audience = str(UUID(os.environ["ENTRA_CLIENT_ID"]))
    except (KeyError, ValueError):
        current_app.logger.error("Entra tenant and client IDs must be configured as UUIDs")
        abort(503)

    try:
        signing_key = _signing_keys(tenant).get_signing_key_from_jwt(authorization[1])
        claims = jwt.decode(
            authorization[1],
            signing_key.key,
            algorithms=["RS256"],
            audience=audience,
            issuer=f"https://login.microsoftonline.com/{tenant}/v2.0",
            options={"require": ["exp", "iss", "aud", "tid", "oid", "scp"]},
        )
        if claims["tid"] != tenant or "access_as_user" not in claims["scp"].split():
            abort(403)
        return str(UUID(claims["oid"]))
    except PyJWKClientConnectionError:
        current_app.logger.exception("Unable to retrieve Entra signing keys")
        abort(503)
    except (InvalidTokenError, PyJWKClientError, ValueError, TypeError, AttributeError):
        abort(401)
