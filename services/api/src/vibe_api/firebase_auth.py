from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

import firebase_admin
from firebase_admin import auth, credentials, exceptions
from firebase_admin.exceptions import FirebaseError
from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer


_bearer = HTTPBearer(auto_error=False)


@dataclass(frozen=True, slots=True)
class FirebaseIdentity:
    """Minimal verified identity claims; never contains a client-supplied role."""

    issuer: str
    subject: str
    email_verified: bool


class FirebaseTokenInvalid(Exception):
    """The supplied Firebase ID token is invalid, expired or revoked."""


class FirebaseAuthUnavailable(Exception):
    """Firebase verification cannot safely be completed."""


FirebaseIdentityVerifier = Callable[..., FirebaseIdentity]


def _firebase_app(project_id: str):
    """Get or initialize a named Admin SDK app using Application Default Credentials."""
    app_name = f"vibe-africa-{project_id}"

    try:
        app = firebase_admin.get_app(app_name)
    except ValueError:
        try:
            app = firebase_admin.initialize_app(
                credential=credentials.ApplicationDefault(),
                options={"projectId": project_id},
                name=app_name,
            )
        except ValueError:
            # Another request/thread may have initialized the same named app.
            try:
                app = firebase_admin.get_app(app_name)
            except ValueError as exc:
                raise FirebaseAuthUnavailable from exc
        except Exception as exc:
            # Do not expose credential, filesystem or provider details to callers.
            raise FirebaseAuthUnavailable from exc

    if app.project_id != project_id:
        raise FirebaseAuthUnavailable

    return app


def _identity_from_claims(claims: object, project_id: str) -> FirebaseIdentity:
    """Apply Vibe Africa's expected issuer/audience/subject contract after SDK verification."""
    if not isinstance(claims, dict):
        raise FirebaseTokenInvalid

    issuer = claims.get("iss")
    audience = claims.get("aud")
    subject = claims.get("sub")
    uid = claims.get("uid")

    expected_issuer = f"https://securetoken.google.com/{project_id}"
    if (
        issuer != expected_issuer
        or audience != project_id
        or not isinstance(subject, str)
        or not subject
        or len(subject) > 128
        or uid != subject
    ):
        raise FirebaseTokenInvalid

    return FirebaseIdentity(
        issuer=expected_issuer,
        subject=subject,
        email_verified=claims.get("email_verified") is True,
    )


def verify_firebase_identity(
    token: str,
    *,
    project_id: str,
    check_revoked: bool = True,
) -> FirebaseIdentity:
    """Verify a Firebase client ID token with the Admin SDK and return minimal claims.

    Credentials are obtained through Application Default Credentials. Local development
    may use GOOGLE_APPLICATION_CREDENTIALS; production should use workload identity or
    the hosting platform's managed service identity.
    """
    if not token or not token.strip():
        raise FirebaseTokenInvalid

    app = _firebase_app(project_id)

    try:
        claims = auth.verify_id_token(
            token,
            app=app,
            check_revoked=check_revoked,
        )
    except (exceptions.InvalidArgumentError, ValueError) as exc:
        # The SDK's invalid-token family includes expired, revoked, disabled-user and tenant-mismatch cases.
        raise FirebaseTokenInvalid from exc
    except FirebaseError as exc:
        raise FirebaseAuthUnavailable from exc
    except Exception as exc:
        # Provider outages and unexpected SDK failures must not authenticate a caller.
        raise FirebaseAuthUnavailable from exc

    return _identity_from_claims(claims, project_id)


def require_firebase_identity(
    request: Request,
    credentials_header: HTTPAuthorizationCredentials | None = Depends(_bearer),
) -> FirebaseIdentity:
    """FastAPI dependency for routes requiring a verified Firebase ID token."""
    if credentials_header is None or credentials_header.scheme.lower() != "bearer":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="A valid bearer token is required",
            headers={"WWW-Authenticate": "Bearer"},
        )

    settings = request.app.state.settings
    if not settings.firebase_auth_enabled or not settings.firebase_project_id:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Firebase authentication is not configured",
        )

    verifier: FirebaseIdentityVerifier = (
        request.app.state.firebase_identity_verifier or verify_firebase_identity
    )

    try:
        return verifier(
            credentials_header.credentials,
            project_id=settings.firebase_project_id,
            check_revoked=settings.firebase_check_revoked,
        )
    except FirebaseTokenInvalid:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired bearer token",
            headers={"WWW-Authenticate": "Bearer"},
        ) from None
    except FirebaseAuthUnavailable:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Identity verification is temporarily unavailable",
        ) from None
