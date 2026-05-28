"""
Test suite for the Job Queue API.
12 tests — all must pass for the task to be considered solved.

DO NOT MODIFY THIS FILE.
"""

import pytest


# ---------------------------------------------------------------------------
# POST /jobs — creation & validation
# ---------------------------------------------------------------------------

def test_create_job_valid_returns_201(client):
    """BUG 1: A valid job must return HTTP 201, not 200."""
    resp = client.post("/jobs", json={
        "type": "email",
        "payload": {"to": "a@b.com", "subject": "Hi"}
    })
    assert resp.status_code == 201, (
        f"Expected 201 Created but got {resp.status_code}. "
        "Fix: return the response tuple with status code 201."
    )
    data = resp.get_json()
    assert data["status"] == "pending"
    assert data["type"] == "email"
    assert "job_id" in data


def test_create_job_missing_type(client):
    """Missing 'type' field must return 400."""
    resp = client.post("/jobs", json={"payload": {"key": "val"}})
    assert resp.status_code == 400


def test_create_job_invalid_type(client):
    """Unknown type value must return 422."""
    resp = client.post("/jobs", json={
        "type": "sms",
        "payload": {"to": "+1234"}
    })
    assert resp.status_code == 422


def test_create_job_missing_payload(client):
    """Missing 'payload' field must return 400."""
    resp = client.post("/jobs", json={"type": "report"})
    assert resp.status_code == 400


def test_create_job_empty_payload(client):
    """Empty payload dict must return 422."""
    resp = client.post("/jobs", json={"type": "export", "payload": {}})
    assert resp.status_code == 422


# ---------------------------------------------------------------------------
# Priority validation — BUG 2
# ---------------------------------------------------------------------------

def test_priority_boundary_low(client):
    """Priority 1 (minimum valid) must be accepted."""
    resp = client.post("/jobs", json={
        "type": "email",
        "payload": {"x": 1},
        "priority": 1
    })
    assert resp.status_code == 201
    assert resp.get_json()["priority"] == 1


def test_priority_boundary_high(client):
    """BUG 2: Priority 5 (maximum valid) must be accepted, not rejected."""
    resp = client.post("/jobs", json={
        "type": "report",
        "payload": {"x": 1},
        "priority": 5
    })
    assert resp.status_code == 201, (
        f"Expected 201 but got {resp.status_code}. "
        "Priority 5 is valid. Fix the off-by-one: use `> 5` not `>= 5`."
    )
    assert resp.get_json()["priority"] == 5


def test_priority_default(client):
    """When priority is omitted, it must default to 3."""
    resp = client.post("/jobs", json={
        "type": "export",
        "payload": {"file": "data.csv"}
    })
    assert resp.status_code == 201
    assert resp.get_json()["priority"] == 3


# ---------------------------------------------------------------------------
# GET /jobs/<id>
# ---------------------------------------------------------------------------

def test_get_job_exists(client):
    """Fetching an existing job by ID returns 200 and correct data."""
    create = client.post("/jobs", json={
        "type": "email",
        "payload": {"to": "x@y.com", "subject": "Test"}
    })
    job_id = create.get_json()["job_id"]

    resp = client.get(f"/jobs/{job_id}")
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["job_id"] == job_id
    assert data["type"] == "email"


def test_get_job_not_found(client):
    """Fetching a non-existent job ID must return 404."""
    resp = client.get("/jobs/does-not-exist")
    assert resp.status_code == 404


# ---------------------------------------------------------------------------
# GET /jobs  — listing & filtering — BUG 3
# ---------------------------------------------------------------------------

def test_list_jobs_filter_by_status(client):
    """BUG 3: ?status=pending must return ONLY pending jobs."""
    # Create two pending jobs
    client.post("/jobs", json={"type": "email", "payload": {"a": 1}})
    client.post("/jobs", json={"type": "report", "payload": {"b": 2}})

    # Create one job then cancel it
    r = client.post("/jobs", json={"type": "export", "payload": {"c": 3}})
    cancelled_id = r.get_json()["job_id"]
    client.delete(f"/jobs/{cancelled_id}")

    resp = client.get("/jobs?status=pending")
    assert resp.status_code == 200
    data = resp.get_json()
    jobs = data["jobs"]

    assert len(jobs) == 2, (
        f"Expected 2 pending jobs but got {len(jobs)}. "
        "The filter is inverted — use `==` not `!=`."
    )
    for job in jobs:
        assert job["status"] == "pending", (
            f"Filter returned a job with status '{job['status']}', expected 'pending'."
        )


# ---------------------------------------------------------------------------
# DELETE /jobs/<id>
# ---------------------------------------------------------------------------

def test_cancel_pending_job(client):
    """Cancelling a pending job returns 200 and status 'cancelled'."""
    r = client.post("/jobs", json={
        "type": "email",
        "payload": {"to": "z@z.com", "subject": "Cancel me"}
    })
    job_id = r.get_json()["job_id"]

    resp = client.delete(f"/jobs/{job_id}")
    assert resp.status_code == 200
    assert resp.get_json()["status"] == "cancelled"

    # Verify the change persisted
    get_resp = client.get(f"/jobs/{job_id}")
    assert get_resp.get_json()["status"] == "cancelled"
