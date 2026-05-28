"""
Job Queue API — Flask application.
NOTE: This file contains 3 intentional bugs. See instruction.md for details.
"""

import uuid
from datetime import datetime, timezone
from flask import Flask, jsonify, request

app = Flask(__name__)

# In-memory job store (keyed by job_id)
_jobs: dict[str, dict] = {}

VALID_TYPES = {"email", "report", "export"}
VALID_STATUSES = {"pending", "running", "done", "cancelled"}


def _now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S")


# ---------------------------------------------------------------------------
# POST /jobs  — Submit a new job
# ---------------------------------------------------------------------------
@app.route("/jobs", methods=["POST"])
def create_job():
    body = request.get_json(silent=True)

    if not body or not isinstance(body, dict):
        return jsonify({"error": "Request body must be a JSON object"}), 400

    # Validate required field: type
    job_type = body.get("type")
    if not job_type:
        return jsonify({"error": "'type' is required"}), 400
    if job_type not in VALID_TYPES:
        return jsonify({"error": f"'type' must be one of {sorted(VALID_TYPES)}"}), 422

    # Validate required field: payload
    payload = body.get("payload")
    if payload is None:
        return jsonify({"error": "'payload' is required"}), 400
    if not isinstance(payload, dict) or len(payload) == 0:
        return jsonify({"error": "'payload' must be a non-empty JSON object"}), 422

    # Validate optional field: priority
    priority = body.get("priority", 3)
    if not isinstance(priority, int) or isinstance(priority, bool):
        return jsonify({"error": "'priority' must be an integer"}), 422
    # BUG 2: should be `priority > 5` but uses `priority >= 5` (off-by-one)
    if priority < 1 or priority > 5:
        return jsonify({"error": "'priority' must be between 1 and 5 inclusive"}), 422

    job_id = str(uuid.uuid4())[:8]
    job = {
        "job_id": job_id,
        "type": job_type,
        "payload": payload,
        "priority": priority,
        "status": "pending",
        "result": None,
        "created_at": _now_iso(),
    }
    _jobs[job_id] = job

    # BUG 1: should return HTTP 201 Created, but returns default 200
    return jsonify(job), 201


# ---------------------------------------------------------------------------
# GET /jobs/<job_id>  — Retrieve a single job
# ---------------------------------------------------------------------------
@app.route("/jobs/<job_id>", methods=["GET"])
def get_job(job_id: str):
    job = _jobs.get(job_id)
    if job is None:
        return jsonify({"error": f"Job '{job_id}' not found"}), 404
    return jsonify(job), 200


# ---------------------------------------------------------------------------
# GET /jobs  — List all jobs (optional ?status= filter)
# ---------------------------------------------------------------------------
@app.route("/jobs", methods=["GET"])
def list_jobs():
    status_filter = request.args.get("status")

    if status_filter and status_filter not in VALID_STATUSES:
        return jsonify({"error": f"'status' must be one of {sorted(VALID_STATUSES)}"}), 422

    jobs = list(_jobs.values())

    if status_filter:
        # BUG 3: filter is inverted — `!=` should be `==`
        jobs = [j for j in jobs if j["status"] == status_filter]

    return jsonify({"jobs": jobs, "count": len(jobs)}), 200


# ---------------------------------------------------------------------------
# DELETE /jobs/<job_id>  — Cancel a pending job
# ---------------------------------------------------------------------------
@app.route("/jobs/<job_id>", methods=["DELETE"])
def cancel_job(job_id: str):
    job = _jobs.get(job_id)
    if job is None:
        return jsonify({"error": f"Job '{job_id}' not found"}), 404
    if job["status"] != "pending":
        return jsonify({"error": "Only pending jobs can be cancelled"}), 409
    job["status"] = "cancelled"
    return jsonify(job), 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
