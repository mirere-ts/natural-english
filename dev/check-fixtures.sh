#!/usr/bin/env bash
# Fixture regression check: verify that lint.py reports the expected number of
# findings on the checked-in fixtures. Update the expected counts when you
# deliberately change a detector rule or a fixture.

set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PYTHON="${PYTHON:-python3}"
LINT="${REPO_ROOT}/skills/natural-english/scripts/lint.py"
SMELLY_FIXTURE="${REPO_ROOT}/skills/natural-english/scripts/fixtures/ai-smelly.md"
NATURAL_FIXTURE="${REPO_ROOT}/skills/natural-english/scripts/fixtures/natural.md"

# Expected finding counts. Update these if you deliberately change fixtures or rules.
EXPECTED_SMELLY_DEFAULT=73
EXPECTED_SMELLY_EXPERIMENTAL=81
EXPECTED_NATURAL_DEFAULT=0
EXPECTED_NATURAL_EXPERIMENTAL=0

count_findings() {
  local file="$1"
  shift
  "${PYTHON}" "${LINT}" "${file}" --json "$@" | "${PYTHON}" -c '
import json, sys
print(len(json.load(sys.stdin)["findings"]))
'
}

fail=0

check() {
  local label="$1" expected="$2" actual="$3"
  case "${actual}" in
    ''|*[!0-9]*)
      echo "FAIL: ${label}: could not determine finding count (got '${actual}')" >&2
      fail=1
      return
      ;;
  esac
  if [ "${actual}" -ne "${expected}" ]; then
    echo "FAIL: ${label}: expected ${expected} findings, got ${actual}" >&2
    fail=1
  else
    echo "OK: ${label}: ${actual} findings"
  fi
}

check "ai-smelly.md (default)" "${EXPECTED_SMELLY_DEFAULT}" "$(count_findings "${SMELLY_FIXTURE}")"
check "ai-smelly.md (--experimental)" "${EXPECTED_SMELLY_EXPERIMENTAL}" "$(count_findings "${SMELLY_FIXTURE}" --experimental)"
check "natural.md (default)" "${EXPECTED_NATURAL_DEFAULT}" "$(count_findings "${NATURAL_FIXTURE}")"
check "natural.md (--experimental)" "${EXPECTED_NATURAL_EXPERIMENTAL}" "$(count_findings "${NATURAL_FIXTURE}" --experimental)"

if [ "${fail}" -ne 0 ]; then
  echo "Fixture regression check FAILED." >&2
  exit 1
fi

echo "Fixture regression check PASSED."
