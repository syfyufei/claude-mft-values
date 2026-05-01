#!/usr/bin/env bash
# Run all test suites. Run from repo root: bash tests/run_all.sh
set -e
cd "$(dirname "$0")/.."
python3 tests/test_data_integrity.py
echo
python3 tests/test_results_reproducibility.py
echo
python3 tests/test_pipeline_smoke.py
echo
echo "All tests passed."
