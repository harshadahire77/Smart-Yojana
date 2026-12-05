
import jwt

from jwt import PyJWKClient
from jwt.exceptions import (
    InvalidTokenError,
    ExpiredSignatureError,
    PyJWKClientError,
    PyJWKClientConnectionError,
)

from fastapi import Depends, HTTPException, status
from fastapi.security import (
    HTTPBearer,
    HTTPAuthorizationCredentials,
)

from app.config import (
    CLERK_ISSUER,
    CLERK_JWKS_URL,
    ALLOWED_ORIGINS,
)


security = HTTPBearer(auto_error=False)


# Retrieve and cache Clerk public signing keys
jwks_client = (
    PyJWKClient(
        CLERK_JWKS_URL,
        cache_jwk_set=True,
        lifespan=300,
        timeout=10,
    )
    if CLERK_JWKS_URL
    else None
)


def unauthorized(message: str):
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail=message,
        headers={"WWW-Authenticate": "Bearer"},
    )


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(
        security
    ),
):

    # Check authentication credentials
    if credentials is None:
        raise unauthorized(
            "Authentication token is required"
        )

    # Check Clerk configuration
    if not CLERK_ISSUER or jwks_client is None:
        raise HTTPException(
            status_code=503,
            detail="Authentication service not configured",
        )

    token = credentials.credentials

    try:

        # Validate the expected signing algorithm
        header = jwt.get_unverified_header(token)

        if header.get("alg") != "RS256":
            raise unauthorized("Invalid signing algorithm")

        # Get the matching Clerk signing key
        signing_key = (
            jwks_client.get_signing_key_from_jwt(token)
        )

        # Verify token signature and claims
        payload = jwt.decode(
            token,
            signing_key.key,
            algorithms=["RS256"],
            issuer=CLERK_ISSUER,
            options={
                "require": [
                    "exp",
                    "iat",
                    "nbf",
                    "iss",
                    "sub",
                    "sid",
                ]
            },
            leeway=5,
        )

        # Validate authorized frontend origin
        authorized_party = payload.get("azp")

        if authorized_party not in ALLOWED_ORIGINS:
            raise unauthorized("Unauthorized application")

        # Reject pending or inactive sessions
        if payload.get("sts", "active") != "active":
            raise unauthorized("Session is not active")

        user_id = payload.get("sub")
        session_id = payload.get("sid")

        # Validate citizen identity
        if (
            not isinstance(user_id, str)
            or not user_id.startswith("user_")
            or not isinstance(session_id, str)
            or not session_id.startswith("sess_")
        ):
            raise unauthorized("Invalid user session")

        return {
            "user_id": user_id,
            "session_id": session_id,
        }

    except PyJWKClientConnectionError:
        raise HTTPException(
            status_code=503,
            detail="Authentication service unavailable",
        )

    except ExpiredSignatureError:
        raise unauthorized("Session token has expired")

    except (InvalidTokenError, PyJWKClientError):
        raise unauthorized("Invalid authentication token")
