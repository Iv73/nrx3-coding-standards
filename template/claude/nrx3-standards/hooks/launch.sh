#!/usr/bin/env bash
# NRX3 standards hook launcher.
# Usage (from .claude/settings.json): bash "<project>/.claude/nrx3-standards/hooks/launch.sh" session|guard|format|check
#
# Finds a Python 3 that really runs. On Windows, "python3" can be a Store alias that exists but only prints an
# error; the launcher tries python3, python, then "py -3", and keeps the first one that works (NRX3 method, 1.4).
# If none works: the session hook tells Claude, the guard and format hooks do nothing, and the check hook blocks once
# with an explanation, then lets Claude stop.

mode="$1"
case "$mode" in
  session|guard|format|check) ;;
  *) echo "launch.sh: expected session, guard, format or check" >&2; exit 1 ;;
esac

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
input="$(cat)"

PY=""
for candidate in python3 python "py -3"; do
  if $candidate -c "import sys; sys.exit(0 if sys.version_info >= (3, 8) else 1)" >/dev/null 2>&1; then
    PY="$candidate"
    break
  fi
done

if [ -z "$PY" ]; then
  if [ "$mode" = "session" ]; then
    echo "NRX3 standards: no working Python 3 found, so the project context and the standards checks cannot run. Tell the user to install Python 3.8 or later, and read .claude/nrx3-standards/config.json yourself before working."
    exit 0
  fi
  if [ "$mode" = "check" ]; then
    if printf '%s' "$input" | grep -q '"stop_hook_active"[[:space:]]*:[[:space:]]*true'; then
      printf '%s' '{"systemMessage":"NRX3 standards: no working Python 3 found, the standards checks did not run."}'
      exit 0
    fi
    echo "NRX3 standards: no working Python 3 found (tried python3, python, py -3). The standards checks cannot run. Tell the user to install Python 3.8 or later." >&2
    exit 2
  fi
  exit 0
fi

export PYTHONUTF8=1
export PYTHONIOENCODING=utf-8
printf '%s' "$input" | $PY "$here/standards_$mode.py"
