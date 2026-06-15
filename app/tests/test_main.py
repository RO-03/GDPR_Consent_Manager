import time  # <-- IMPORT THIS
from datetime import datetime

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models.audit_model import AuditLog

# ==========================================
# SECTION 1: Health & Authentication (Epic 1 & 5)
# ==========================================


def test_health_check(client: TestClient):
    """TC-HEALTH-01: Validates that the system is up and DB is connected."""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "database_connection": "connected"}


def test_login_success(client: TestClient):
    """TC-AUTH-01: Validates that valid credentials return a Bearer token."""
    response = client.post(
        "/token", data={"username": "admin", "password": "adminpass123"}
    )
    assert response.status_code == 200
    json_data = response.json()
    assert "access_token" in json_data
    assert json_data["token_type"] == "bearer"


def test_login_fail_wrong_password(client: TestClient):
    """TC-AUTH-02: Validates that invalid credentials return 401."""
    response = client.post(
        "/token", data={"username": "admin", "password": "wrongpassword"}
    )
    assert response.status_code == 401
    assert response.json()["detail"] == "Incorrect username or password"


def test_users_me_endpoint(client: TestClient, admin_token: str):
    """Validates token decoding and user retrieval."""
    response = client.get(
        "/users/me", headers={"Authorization": f"Bearer {admin_token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["username"] == "admin"
    assert data["role"] == "Administrator"


# ==========================================
# SECTION 2: RBAC Security (Epic 5)
# ==========================================


def test_admin_route_access_success(client: TestClient, admin_token: str):
    """Admin CAN access admin-only routes."""
    response = client.get(
        "/admin/test", headers={"Authorization": f"Bearer {admin_token}"}
    )
    assert response.status_code == 200
    assert "Welcome, Admin" in response.json()["message"]


def test_admin_route_access_forbidden(client: TestClient, compliance_token: str):
    """TC-SEC-01: Compliance Officer CANNOT access admin-only routes."""
    response = client.get(
        "/admin/test", headers={"Authorization": f"Bearer {compliance_token}"}
    )
    assert response.status_code == 403
    assert "Operation not permitted" in response.json()["detail"]


def test_compliance_route_access_success(client: TestClient, compliance_token: str):
    """Compliance Officer CAN access compliance-only routes."""
    response = client.get(
        "/compliance/test", headers={"Authorization": f"Bearer {compliance_token}"}
    )
    assert response.status_code == 200
    assert "Welcome, Compliance Officer" in response.json()["message"]


def test_compliance_route_access_forbidden(client: TestClient, admin_token: str):
    """TC-SEC-02: Admin CANNOT access compliance-only routes."""
    response = client.get(
        "/compliance/test", headers={"Authorization": f"Bearer {admin_token}"}
    )
    assert response.status_code == 403
    assert "Operation not permitted" in response.json()["detail"]


# ==========================================
# SECTION 3: Policy Management (Epic 2)
# ==========================================


def test_create_policy_admin(client: TestClient, db: Session, admin_token: str):
    """TC-POL-01: Admin successfully creates a new policy."""
    policy_data = {
        "policy_text": "Standard GDPR Policy v1",
        "effective_date": datetime.utcnow().date().isoformat(),
    }
    response = client.post(
        "/policies/",
        json=policy_data,
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["policy_text"] == policy_data["policy_text"]
    assert data["is_active"] is False

    # Verify Audit Log (TC-AUD-03 Trigger)
    log_entry = (
        db.query(AuditLog).filter(AuditLog.event_type == "POLICY_CREATED").first()
    )
    assert log_entry is not None
    assert str(data["id"]) in log_entry.details


def test_create_policy_forbidden_non_admin(client: TestClient, compliance_token: str):
    """TC-SEC-01: Non-admins cannot create policies."""
    response = client.post(
        "/policies/",
        json={
            "policy_text": "Hacker Policy",
            "effective_date": datetime.utcnow().date().isoformat(),
        },
        headers={"Authorization": f"Bearer {compliance_token}"},
    )
    assert response.status_code == 403


def test_activate_policy_lifecycle(client: TestClient, db: Session, admin_token: str):
    """TC-POL-02 & TC-POL-03: Activating a policy deactivates the old one."""
    date_str = datetime.utcnow().date().isoformat()

    # Create Policy 1
    res1 = client.post(
        "/policies/",
        json={"policy_text": "Policy 1", "effective_date": date_str},
        headers={"Authorization": f"Bearer {admin_token}"},
    ).json()

    # Create Policy 2
    res2 = client.post(
        "/policies/",
        json={"policy_text": "Policy 2", "effective_date": date_str},
        headers={"Authorization": f"Bearer {admin_token}"},
    ).json()

    # Activate Policy 1
    client.put(
        f"/policies/{res1['id']}/activate",
        headers={"Authorization": f"Bearer {admin_token}"},
    )

    # Verify Policy 1 is active
    active_res = client.get("/policies/active")
    assert active_res.json()["id"] == res1["id"]

    # Activate Policy 2
    client.put(
        f"/policies/{res2['id']}/activate",
        headers={"Authorization": f"Bearer {admin_token}"},
    )

    # Verify Policy 2 is active and Policy 1 is NOT
    active_res_final = client.get("/policies/active")
    assert active_res_final.json()["id"] == res2["id"]
    assert active_res_final.json()["id"] != res1["id"]


# ==========================================
# SECTION 4: Consent Lifecycle (Epic 3)
# ==========================================


@pytest.fixture
def active_policy_id(client: TestClient, admin_token: str):
    """Helper fixture to create and activate a policy."""
    res = client.post(
        "/policies/",
        json={
            "policy_text": "Active Consent Policy",
            "effective_date": datetime.utcnow().date().isoformat(),
        },
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    pid = res.json()["id"]
    client.put(
        f"/policies/{pid}/activate", headers={"Authorization": f"Bearer {admin_token}"}
    )
    return pid


def test_give_consent_success(client: TestClient, db: Session, active_policy_id: int):
    """TC-CON-01: User gives consent to active policy."""
    consent_data = {
        "user_id": 1001,
        "policy_version_id": active_policy_id,
        "decision": "opt-in",
    }
    response = client.post("/consent/", json=consent_data)
    assert response.status_code == 200
    assert response.json()["decision"] == "opt-in"

    # Verify Audit Log
    log_entry = (
        db.query(AuditLog)
        .filter(AuditLog.event_type == "CONSENT_GIVEN")
        .filter(AuditLog.user_id == 1001)
        .first()
    )
    assert log_entry is not None


def test_consent_to_inactive_policy_fails(client: TestClient, admin_token: str):
    """TC-CON-02: User cannot consent to inactive policy."""
    # Create inactive policy
    res = client.post(
        "/policies/",
        json={
            "policy_text": "Inactive",
            "effective_date": datetime.utcnow().date().isoformat(),
        },
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    inactive_id = res.json()["id"]

    response = client.post(
        "/consent/",
        json={"user_id": 1002, "policy_version_id": inactive_id, "decision": "opt-in"},
    )
    assert response.status_code == 400
    assert response.json()["detail"] == "Invalid or inactive policy version"


def test_withdraw_consent(client: TestClient, db: Session, active_policy_id: int):
    """TC-CON-03: User withdraws consent."""
    user_id = 1003
    # First give consent
    client.post(
        "/consent/",
        json={
            "user_id": user_id,
            "policy_version_id": active_policy_id,
            "decision": "opt-in",
        },
    )

    # FIX: Ensure timestamp is different
    time.sleep(0.1)

    # Then withdraw
    response = client.put(f"/consent/{user_id}")
    assert response.status_code == 200
    assert response.json()["decision"] == "withdrawn"

    # Verify Audit Log
    log_entry = (
        db.query(AuditLog)
        .filter(AuditLog.event_type == "CONSENT_WITHDRAWN")
        .filter(AuditLog.user_id == user_id)
        .first()
    )
    assert log_entry is not None


def test_get_latest_consent(client: TestClient, active_policy_id: int):
    """TC-CON-04: Verify system returns only the latest status."""
    user_id = 1004
    # Event 1: Opt-in
    client.post(
        "/consent/",
        json={
            "user_id": user_id,
            "policy_version_id": active_policy_id,
            "decision": "opt-in",
        },
    )

    # FIX: Add a small delay to ensure the withdrawal has a later timestamp
    time.sleep(0.1)

    # Event 2: Withdraw
    client.put(f"/consent/{user_id}")

    # Check status
    response = client.get(f"/consent/{user_id}")
    assert response.status_code == 200
    assert response.json()["decision"] == "withdrawn"


# ==========================================
# SECTION 5: Audit & Compliance (Epic 4)
# ==========================================


def test_get_user_history_success(client: TestClient, compliance_token: str):
    """TC-AUD-01: Compliance officer retrieves user history."""
    response = client.get(
        "/audit/users/9999", headers={"Authorization": f"Bearer {compliance_token}"}
    )
    assert response.status_code in [200, 404]


def test_get_user_history_forbidden(client: TestClient, admin_token: str):
    """Admin forbidden from reading user audit history."""
    response = client.get(
        "/audit/users/9999", headers={"Authorization": f"Bearer {admin_token}"}
    )
    assert response.status_code == 403


def test_export_audit_trail_success(client: TestClient, compliance_token: str):
    """TC-AUD-02: Compliance officer exports audit trail as CSV."""
    response = client.get(
        "/audit/export", headers={"Authorization": f"Bearer {compliance_token}"}
    )
    assert response.status_code == 200
    assert "text/csv" in response.headers["content-type"]
    assert "id,timestamp,user_id" in response.text


# ==========================================
# SECTION 6: Audit Integrity (NEW)
# ==========================================


def test_audit_integrity_and_chaining(
    client: TestClient, db: Session, admin_token: str
):
    """
    TC-AUD-03: Verify checksums and blockchain linking.
    """
    date_str = datetime.utcnow().date().isoformat()

    # 1. Trigger Event A
    client.post(
        "/policies/",
        json={"policy_text": "A", "effective_date": date_str},
        headers={"Authorization": f"Bearer {admin_token}"},
    )

    # 2. Trigger Event B
    client.post(
        "/policies/",
        json={"policy_text": "B", "effective_date": date_str},
        headers={"Authorization": f"Bearer {admin_token}"},
    )

    # Retrieve logs from DB
    logs = db.query(AuditLog).order_by(AuditLog.id.asc()).all()

    # Get the last two logs created by this test
    log_a = logs[-2]
    log_b = logs[-1]

    # 3. Verify Hash Structure (SHA-256 is 64 hex characters)
    assert len(log_a.current_hash) == 64
    assert len(log_b.current_hash) == 64

    # 4. Verify Chaining (Blockchain property)
    assert log_b.previous_hash == log_a.current_hash
