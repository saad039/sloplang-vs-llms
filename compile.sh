#!/usr/bin/env bash
set -euo pipefail

SLOP_TRANSPILER="./slop"
LOG_FILE="compile.log"

> "$LOG_FILE"

log() {
    echo "$1" | tee -a "$LOG_FILE"
}

log "=== Sloplang Compilation Log ==="
log "Timestamp: $(date)"
log "Transpiler: $SLOP_TRANSPILER"
log ""

pass=0
fail=0

for slop_file in solution/*.slop; do
    name=$(basename "$slop_file")
    log "================================================================"
    log "  FILE: $name"
    log "================================================================"

    # Run the transpiler. It compiles and then runs the program.
    # If compilation fails, it exits immediately with an error.
    # If compilation succeeds, the program starts and blocks on stdin.
    # Use timeout to kill it shortly after — if it survives past the
    # timeout, it means compilation succeeded and the program is running.
    output=$(timeout 3 "$SLOP_TRANSPILER" "$slop_file" 2>&1 || true)
    exit_code=${PIPESTATUS[0]:-$?}

    # timeout returns 124 when it kills the process (meaning the program
    # was running = compilation succeeded). A fast non-124 exit with error
    # output means compilation failed.
    if echo "$output" | grep -qi "error\|panic\|parse\|unexpected\|illegal\|cannot\|failed"; then
        log "  STATUS: COMPILE ERROR"
        fail=$((fail + 1))
    else
        log "  STATUS: OK (compiled successfully)"
        pass=$((pass + 1))
    fi

    if [ -n "$output" ]; then
        log "  --- output/errors ---"
        echo "$output" >> "$LOG_FILE"
        log "  --- end ---"
    fi

    log ""
done

log "================================================================"
log "  SUMMARY: $pass passed, $fail failed (out of $((pass + fail)))"
log "================================================================"
