#!/usr/bin/env bash
# =============================================================================
# Oracle Solution — Job Queue API Debugger
# Fixes all 3 bugs in /app/app.py
# =============================================================================
set -euo pipefail

APP="/app/app.py"

echo "============================================"
echo " Oracle Solution: Fixing 3 bugs in app.py"
echo "============================================"

# ---------------------------------------------------------------------------
# BUG 1 — Wrong HTTP status code on job creation
# Fix: add ', 201' to the create_job return statement
# ---------------------------------------------------------------------------
echo ""
echo "[Bug 1] Fixing HTTP status code: 200 -> 201 on job creation..."

sed -i 's/^    return jsonify(job)$/    return jsonify(job), 201/' "$APP"

echo "        Done."

# ---------------------------------------------------------------------------
# BUG 2 — Off-by-one in priority upper-bound check
# Fix: replace '>= 5' with '> 5' in the priority validation condition
# ---------------------------------------------------------------------------
echo ""
echo "[Bug 2] Fixing priority validation: '>= 5' -> '> 5'..."

sed -i 's/if priority < 1 or priority >= 5:/if priority < 1 or priority > 5:/' "$APP"

echo "        Done."

# ---------------------------------------------------------------------------
# BUG 3 — Inverted filter in list_jobs
# Fix: replace '!=' with '==' in the status filter list comprehension
# ---------------------------------------------------------------------------
echo ""
echo "[Bug 3] Fixing inverted status filter: '!=' -> '=='..."

sed -i 's/jobs = \[j for j in jobs if j\["status"\] != status_filter\]/jobs = [j for j in jobs if j["status"] == status_filter]/' "$APP"

echo "        Done."

# ---------------------------------------------------------------------------
# Verify
# ---------------------------------------------------------------------------
echo ""
echo "============================================"
echo " All 3 fixes applied. Running test suite..."
echo "============================================"
echo ""

cd /app
pytest tests/ -v --tb=short

echo ""
echo "============================================"
echo " Solution complete."
echo "============================================"
