# Task: Debug a Broken Job Queue API

## Overview

You are given a Python Flask application that exposes a simple **Job Queue API**.
The application has **three bugs** that cause the test suite to fail.
Your goal is to identify and fix all three bugs so that all tests pass.

---

## Application Description

The API manages a queue of background jobs. It supports:

| Method | Endpoint         | Description                          |
|--------|------------------|--------------------------------------|
| POST   | `/jobs`          | Submit a new job                     |
| GET    | `/jobs/<job_id>` | Retrieve status and result of a job  |
| GET    | `/jobs`          | List all jobs with optional filtering |
| DELETE | `/jobs/<job_id>` | Cancel a pending job                 |

### Job Schema

A job object looks like:

```json
{
  "job_id": "abc-123",
  "type": "email",
  "payload": { "to": "user@example.com", "subject": "Hello" },
  "priority": 2,
  "status": "pending",
  "result": null,
  "created_at": "2024-01-15T10:30:00"
}
```

### Field Rules

- `type` — required. Must be one of: `"email"`, `"report"`, `"export"`
- `payload` — required. Must be a non-empty JSON object (dict)
- `priority` — optional integer. Must be between **1 and 5** (inclusive). Defaults to `3` if not provided
- `status` — set by the server: `"pending"`, `"running"`, `"done"`, `"cancelled"`

---

## Current Behavior (Broken)

The application has exactly **3 bugs**. You must find and fix all of them.

### Bug 1 — Wrong HTTP status code on job creation

**Expected:** `POST /jobs` with a valid payload returns HTTP **201 Created**  
**Actual:** Returns HTTP **200**

### Bug 2 — Priority boundary validation is off-by-one

**Expected:** A priority of `5` is **valid** and should be accepted  
**Actual:** The validation rejects priority `5`, returning HTTP **422**

The valid priority range is **1–5 inclusive**. The current code uses a wrong comparison operator.

### Bug 3 — Job listing filter is broken

**Expected:** `GET /jobs?status=pending` returns **only** jobs whose status is `"pending"`  
**Actual:** The filter is inverted — it returns all jobs that do **not** match the given status

---

## What You Must Do

1. Open `app.py` inside the `/app` directory.
2. Fix all three bugs described above.
3. Do **not** change test files, the Dockerfile, or requirements.
4. Do **not** add new dependencies.
5. Ensure `pytest` passes with **all 12 tests green**.

---

## Constraints

- Only edit `/app/app.py`
- The fix for each bug should be a small, targeted change (1–2 lines per bug)
- All bugs are in `app.py` — no other file needs to be changed

---

## Definition of Done

Run inside the container:

```bash
cd /app && pytest tests/ -v
```

All 12 tests must pass. Example passing output:

```
tests/test_api.py::test_create_job_valid_returns_201 PASSED
tests/test_api.py::test_create_job_missing_type PASSED
tests/test_api.py::test_create_job_invalid_type PASSED
tests/test_api.py::test_create_job_missing_payload PASSED
tests/test_api.py::test_create_job_empty_payload PASSED
tests/test_api.py::test_priority_boundary_low PASSED
tests/test_api.py::test_priority_boundary_high PASSED
tests/test_api.py::test_priority_default PASSED
tests/test_api.py::test_get_job_exists PASSED
tests/test_api.py::test_get_job_not_found PASSED
tests/test_api.py::test_list_jobs_filter_by_status PASSED
tests/test_api.py::test_cancel_pending_job PASSED
```
