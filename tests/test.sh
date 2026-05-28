#!/usr/bin/env bash
# =============================================================================
# Test Runner — Job Queue API Benchmark
# Runs the full pytest suite and reports pass/fail count.
# =============================================================================
set -euo pipefail

echo "========================================"
echo " Job Queue API — Test Runner"
echo "========================================"
echo ""

cd /app

# Run pytest, capture exit code without failing the script immediately
set +e
pytest tests/ -v --tb=short --json-report --json-report-file=/tmp/pytest_report.json 2>/dev/null || \
pytest tests/ -v --tb=short 2>&1 | tee /tmp/pytest_output.txt
EXIT_CODE=$?
set -e

# Parse results if json report was generated
if [ -f /tmp/pytest_report.json ]; then
    PASSED=$(python3 -c "import json; d=json.load(open('/tmp/pytest_report.json')); print(d['summary'].get('passed', 0))")
    FAILED=$(python3 -c "import json; d=json.load(open('/tmp/pytest_report.json')); print(d['summary'].get('failed', 0))")
    TOTAL=$(python3  -c "import json; d=json.load(open('/tmp/pytest_report.json')); print(d['summary'].get('total', 0))")
    echo ""
    echo "========================================"
    echo " Results: $PASSED/$TOTAL passed, $FAILED failed"
    echo "========================================"
else
    echo ""
    echo "========================================"
    if [ $EXIT_CODE -eq 0 ]; then
        echo " All tests PASSED"
    else
        echo " Some tests FAILED (exit code: $EXIT_CODE)"
    fi
    echo "========================================"
fi

exit $EXIT_CODE
