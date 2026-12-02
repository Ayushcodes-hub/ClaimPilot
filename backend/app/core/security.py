from dataclasses import dataclass
from functools import lru_cache
from uuid import UUID

import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jwt import PyJWKClient, PyJWKClientError
from jwt.exceptions import InvalidTokenError

from backend.app.core.config import settings


bearer_scheme = HTTPBearer(auto_error=False)


@dataclass(frozen=True)
class AuthenticatedUser:
    id: str
    claims: dict
    access_token: str


@lru_cache(maxsize=1)
def get_jwks_client():
    if not settings.SUPABASE_URL:
        raise RuntimeError("Supabase URL is not configured.")

    jwks_url = (
        settings.SUPABASE_URL.rstrip("/")
        + "/auth/v1/.well-known/jwks.json"
    )

    return PyJWKClient(
        jwks_url,
        cache_jwk_set=True,
        cache_keys=True,
    )


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(
        bearer_scheme
    ),
) -> AuthenticatedUser:
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise HTTPException(
            status_code=401,
            detail="Authentication required.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if not settings.SUPABASE_URL:
        raise HTTPException(
            status_code=503,
            detail="Authentication service is not configured.",
        )

    token = credentials.credentials
    issuer = settings.SUPABASE_URL.rstrip("/") + "/auth/v1"

    try:
        signing_key = get_jwks_client().get_signing_key_from_jwt(token)

        claims = jwt.decode(
            token,
            signing_key.key,
            algorithms=["ES256"],
            issuer=issuer,
            audience="authenticated",
            options={
                "require": [
                    "exp",
                    "iat",
                    "sub",
                    "iss",
                    "aud",
                ],
            },
        )

        user_id = str(UUID(claims["sub"]))

        if claims.get("role") != "authenticated":
            raise InvalidTokenError("Unexpected JWT role.")

        return AuthenticatedUser(
            id=user_id,
            claims=claims,
            access_token=token,
        )

    except PyJWKClientError as error:
        raise HTTPException(
            status_code=503,
            detail="Unable to retrieve authentication signing keys.",
        ) from error

    except (InvalidTokenError, ValueError, KeyError, TypeError) as error:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired authentication token.",
            headers={"WWW-Authenticate": "Bearer"},
        ) from error
