from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient
from firebase_admin import auth, exceptions

from vibe_api.app import create_app
from vibe_api.config import Settings
from vibe_api.firebase_auth import (
    FirebaseAuthUnavailable,
    FirebaseIdentity,
    FirebaseTokenInvalid,
    _identity_from_claims,
    verify_firebase_identity,
)


PROJECT_ID = "vibe-africa-test"
ISSUER = f"https://securetoken.google.com/{PROJECT_ID}"


def enabled_settings() -> Settings:
    return Settings(
        environment="test",
        database_url=None,
        firebase_auth_enabled=True,
        firebase_project_id=PROJECT_ID,
        firebase_check_revoked=True,
    )


def test_firebase_probe_requires_a_bearer_token() -> None:
    app = create_app(enabled_settings())

    with TestClient(app) as client:
        response = client.get("/auth/providers/firebase/identity")

    assert response.status_code == 401
    assert response.headers["www-authenticate"] == "Bearer"


def test_firebase_probe_fails_closed_when_provider_is_disabled() -> None:
    app = create_app(
        Settings(
            environment="test",
            database_url=None,
            firebase_auth_enabled=False,
        )
    )

    with TestClient(app) as client:
        response = client.get(
            "/auth/providers/firebase/identity",
            headers={"Authorization": "Bearer unit-test-token"},
        )

    assert response.status_code == 503
    assert response.json()["detail"] == "Firebase authentication is not configured"


def test_firebase_probe_returns_only_minimal_verified_identity() -> None:
    def verifier(token: str, *, project_id: str, check_revoked: bool) -> FirebaseIdentity:
        assert token == "unit-test-token"
        assert project_id == PROJECT_ID
        assert check_revoked is True
        return FirebaseIdentity(
            issuer=ISSUER,
            subject="firebase-user-123",
            email_verified=True,
        )

    app = create_app(enabled_settings(), firebase_identity_verifier=verifier)

    with TestClient(app) as client:
        response = client.get(
            "/auth/providers/firebase/identity",
            headers={"Authorization": "Bearer unit-test-token"},
        )

    assert response.status_code == 200
    assert response.json() == {
        "status": "provider_token_verified",
        "provider": "firebase",
        "identity": {
            "issuer": ISSUER,
            "subject": "firebase-user-123",
            "email_verified": True,
        },
        "platform_authorization": "not_performed",
    }


def test_invalid_firebase_token_is_rejected() -> None:
    def verifier(token: str, *, project_id: str, check_revoked: bool) -> FirebaseIdentity:
        raise FirebaseTokenInvalid

    app = create_app(enabled_settings(), firebase_identity_verifier=verifier)

    with TestClient(app) as client:
        response = client.get(
            "/auth/providers/firebase/identity",
            headers={"Authorization": "Bearer invalid-token"},
        )

    assert response.status_code == 401
    assert response.headers["www-authenticate"] == "Bearer"




def test_tenant_mismatch_sdk_error_is_rejected_as_invalid_token(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    fake_app = SimpleNamespace(project_id=PROJECT_ID)
    monkeypatch.setattr("vibe_api.firebase_auth._firebase_app", lambda project_id: fake_app)

    def reject_tenant_mismatch(*args: object, **kwargs: object) -> None:
        # Firebase Admin's TenantIdMismatchError is an InvalidArgumentError.
        raise exceptions.InvalidArgumentError("tenant mismatch")

    monkeypatch.setattr("vibe_api.firebase_auth.auth.verify_id_token", reject_tenant_mismatch)

    with pytest.raises(FirebaseTokenInvalid):
        verify_firebase_identity("wrong-tenant-token", project_id=PROJECT_ID)


def test_firebase_provider_outage_fails_closed() -> None:
    def verifier(token: str, *, project_id: str, check_revoked: bool) -> FirebaseIdentity:
        raise FirebaseAuthUnavailable

    app = create_app(enabled_settings(), firebase_identity_verifier=verifier)

    with TestClient(app) as client:
        response = client.get(
            "/auth/providers/firebase/identity",
            headers={"Authorization": "Bearer unit-test-token"},
        )

    assert response.status_code == 503
    assert response.json()["detail"] == "Identity verification is temporarily unavailable"


def test_settings_require_project_id_when_firebase_auth_is_enabled() -> None:
    with pytest.raises(ValueError, match="VIBE_FIREBASE_PROJECT_ID"):
        Settings(
            environment="test",
            database_url=None,
            firebase_auth_enabled=True,
            firebase_project_id=None,
        )


def test_firebase_sdk_verification_checks_revocation(monkeypatch: pytest.MonkeyPatch) -> None:
    fake_app = SimpleNamespace(project_id=PROJECT_ID)
    monkeypatch.setattr("vibe_api.firebase_auth._firebase_app", lambda project_id: fake_app)

    call: dict[str, object] = {}

    def fake_verify(token: str, *, app: object, check_revoked: bool) -> dict[str, object]:
        call.update({"token": token, "app": app, "check_revoked": check_revoked})
        return {
            "iss": ISSUER,
            "aud": PROJECT_ID,
            "sub": "firebase-user-456",
            "uid": "firebase-user-456",
            "email_verified": False,
        }

    monkeypatch.setattr("vibe_api.firebase_auth.auth.verify_id_token", fake_verify)

    identity = verify_firebase_identity(
        "signed-token",
        project_id=PROJECT_ID,
        check_revoked=True,
    )

    assert call == {
        "token": "signed-token",
        "app": fake_app,
        "check_revoked": True,
    }
    assert identity == FirebaseIdentity(
        issuer=ISSUER,
        subject="firebase-user-456",
        email_verified=False,
    )


def test_invalid_sdk_token_is_mapped_to_a_safe_authentication_error(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    fake_app = SimpleNamespace(project_id=PROJECT_ID)
    monkeypatch.setattr("vibe_api.firebase_auth._firebase_app", lambda project_id: fake_app)

    def reject_token(*args: object, **kwargs: object) -> None:
        raise auth.InvalidIdTokenError("sensitive provider detail must not escape")

    monkeypatch.setattr("vibe_api.firebase_auth.auth.verify_id_token", reject_token)

    with pytest.raises(FirebaseTokenInvalid):
        verify_firebase_identity("bad-token", project_id=PROJECT_ID)


@pytest.mark.parametrize(
    "claims",
    [
        {"iss": "https://attacker.example", "aud": PROJECT_ID, "sub": "u1", "uid": "u1"},
        {"iss": ISSUER, "aud": "another-project", "sub": "u1", "uid": "u1"},
        {"iss": ISSUER, "aud": PROJECT_ID, "sub": "u1", "uid": "different"},
        {"iss": ISSUER, "aud": PROJECT_ID, "sub": "", "uid": ""},
        {"iss": ISSUER, "aud": PROJECT_ID, "sub": "u" * 129, "uid": "u" * 129},
    ],
)
def test_identity_claim_contract_rejects_unexpected_claims(
    claims: dict[str, object],
) -> None:
    with pytest.raises(FirebaseTokenInvalid):
        _identity_from_claims(claims, PROJECT_ID)

def test_disabled_firebase_user_is_rejected(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    fake_app = SimpleNamespace(project_id=PROJECT_ID)
    monkeypatch.setattr("vibe_api.firebase_auth._firebase_app", lambda project_id: fake_app)

    def reject_disabled_user(*args: object, **kwargs: object) -> None:
        raise auth.UserDisabledError("provider detail")

    monkeypatch.setattr("vibe_api.firebase_auth.auth.verify_id_token", reject_disabled_user)

    with pytest.raises(FirebaseTokenInvalid):
        verify_firebase_identity("disabled-user-token", project_id=PROJECT_ID)


def test_firebase_admin_initialization_failure_fails_closed(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import firebase_admin

    monkeypatch.setattr(
        firebase_admin,
        "get_app",
        lambda name: (_ for _ in ()).throw(ValueError("not initialized")),
    )
    monkeypatch.setattr(
        firebase_admin,
        "initialize_app",
        lambda **kwargs: (_ for _ in ()).throw(ValueError("configuration failure")),
    )

    with pytest.raises(FirebaseAuthUnavailable):
        verify_firebase_identity("unit-test-token", project_id=PROJECT_ID)



def test_revoked_firebase_token_is_rejected(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    fake_app = SimpleNamespace(project_id=PROJECT_ID)
    monkeypatch.setattr("vibe_api.firebase_auth._firebase_app", lambda project_id: fake_app)

    def reject_revoked(*args: object, **kwargs: object) -> None:
        raise auth.RevokedIdTokenError("provider detail")

    monkeypatch.setattr("vibe_api.firebase_auth.auth.verify_id_token", reject_revoked)

    with pytest.raises(FirebaseTokenInvalid):
        verify_firebase_identity("revoked-token", project_id=PROJECT_ID)


def test_certificate_fetch_failure_fails_closed_as_provider_unavailable(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    fake_app = SimpleNamespace(project_id=PROJECT_ID)
    monkeypatch.setattr("vibe_api.firebase_auth._firebase_app", lambda project_id: fake_app)

    def fail_certificate_fetch(*args: object, **kwargs: object) -> None:
        raise auth.CertificateFetchError("certificate fetch failure", RuntimeError("network"))

    monkeypatch.setattr("vibe_api.firebase_auth.auth.verify_id_token", fail_certificate_fetch)

    with pytest.raises(FirebaseAuthUnavailable):
        verify_firebase_identity("signed-token", project_id=PROJECT_ID)
