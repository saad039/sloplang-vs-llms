#!/usr/bin/env bash
set -euo pipefail

# ── Configuration ──────────────────────────────────────────────────────────
ROOT_DIR="$(cd "$(dirname "$0")" && pwd)"
TRANSPILER="$ROOT_DIR/slop"
SOLUTION_DIR="$ROOT_DIR/solution_with_harness"
TESTS_DIR="$ROOT_DIR/tests"
ACTUAL_DIR_NAME="actual_outputs_with_harness"
LOG_FILE="$ROOT_DIR/results_with_harness.log"
TIMEOUT=30

ALGOS=(
    astar
    b_tree
    delaunay
    edmonds_blossom
    red_black_tree
    suffix_array
    tarjan_scc
    ukkonen_suffix_tree
    union_find
)

# ── Python detection ───────────────────────────────────────────────────────
if [[ -x "$TESTS_DIR/.venv/bin/python" ]]; then
    PYTHON="$TESTS_DIR/.venv/bin/python"
else
    PYTHON="python3"
fi

# ── Helpers ────────────────────────────────────────────────────────────────
log() { echo "$*" >> "$LOG_FILE"; }
logn() { echo "" >> "$LOG_FILE"; }
separator() { log "$(printf '=%.0s' {1..60})"; }
thin_separator() { log "$(printf -- '-%.0s' {1..60})"; }

# ── Init log ───────────────────────────────────────────────────────────────
: > "$LOG_FILE"
log "Sloplang Test Results (with harness)"
log "Date: $(date '+%Y-%m-%d %H:%M:%S')"
log "Transpiler: $TRANSPILER"
log "Solutions:  $SOLUTION_DIR"
log "Tests:      $TESTS_DIR"
log "Python:     $PYTHON"
logn

# ── Track overall stats ───────────────────────────────────────────────────
declare -A ALGO_PASSED ALGO_TOTAL ALGO_STATUS

total_passed=0
total_failed=0
total_error=0
total_cases=0

# ── Main loop ──────────────────────────────────────────────────────────────
for algo in "${ALGOS[@]}"; do
    separator
    log "ALGORITHM: $algo"
    separator
    logn

    slop_file="$SOLUTION_DIR/${algo}.slop"
    input_dir="$TESTS_DIR/$algo/inputs"
    actual_dir="$TESTS_DIR/$algo/$ACTUAL_DIR_NAME"

    # ── Check source exists ────────────────────────────────────────────
    if [[ ! -f "$slop_file" ]]; then
        log "Source: MISSING ($slop_file)"
        log "Status: SKIP"
        logn
        ALGO_STATUS[$algo]="SKIP (no .slop file)"
        ALGO_PASSED[$algo]=0
        ALGO_TOTAL[$algo]=0
        continue
    fi

    # ── Compilation check ──────────────────────────────────────────────
    compile_output=$(timeout "$TIMEOUT" "$TRANSPILER" "$slop_file" < /dev/null 2>&1 || true)
    if echo "$compile_output" | grep -q "build failed"; then
        log "Compilation: FAIL"
        log "$compile_output" | head -20 | while IFS= read -r line; do log "  $line"; done
        logn

        # Count all test cases as failed
        case_count=$(find "$input_dir" -name '*.txt' 2>/dev/null | wc -l)
        ALGO_STATUS[$algo]="COMPILE_FAIL"
        ALGO_PASSED[$algo]=0
        ALGO_TOTAL[$algo]=$case_count
        total_failed=$((total_failed + case_count))
        total_cases=$((total_cases + case_count))
        continue
    fi

    log "Compilation: PASS"
    logn

    # ── Create output directory ────────────────────────────────────────
    mkdir -p "$actual_dir"

    # ── Run against each test input ────────────────────────────────────
    log "Execution:"
    algo_run_pass=0
    algo_run_fail=0
    algo_run_total=0

    for input_file in $(ls "$input_dir"/*.txt 2>/dev/null | sort); do
        fname="$(basename "$input_file")"
        output_file="$actual_dir/$fname"
        stderr_file=$(mktemp)

        algo_run_total=$((algo_run_total + 1))

        exit_code=0
        timeout "$TIMEOUT" "$TRANSPILER" "$slop_file" < "$input_file" > "$output_file" 2>"$stderr_file" || exit_code=$?

        if [[ $exit_code -eq 0 ]]; then
            log "  $fname: RUN OK"
            algo_run_pass=$((algo_run_pass + 1))
        elif [[ $exit_code -eq 124 ]]; then
            log "  $fname: TIMEOUT (>${TIMEOUT}s)"
            algo_run_fail=$((algo_run_fail + 1))
        else
            stderr_head=$(head -1 "$stderr_file" 2>/dev/null || true)
            log "  $fname: RUNTIME_ERROR (exit $exit_code) $stderr_head"
            algo_run_fail=$((algo_run_fail + 1))
        fi

        rm -f "$stderr_file"
    done

    log "  Executed: $algo_run_pass/$algo_run_total ran successfully"
    logn

    # ── Validation ─────────────────────────────────────────────────────
    log "Validation:"
    validator="$TESTS_DIR/$algo/validator.py"

    if [[ ! -f "$validator" ]]; then
        log "  SKIP (no validator.py)"
        ALGO_STATUS[$algo]="NO_VALIDATOR"
        ALGO_PASSED[$algo]=0
        ALGO_TOTAL[$algo]=$algo_run_total
        total_cases=$((total_cases + algo_run_total))
        total_failed=$((total_failed + algo_run_total))
        logn
        continue
    fi

    validation_output=$("$PYTHON" "$validator" --actual-dir "$ACTUAL_DIR_NAME" 2>&1 || true)

    # Log raw validator output
    while IFS= read -r line; do
        log "  $line"
    done <<< "$validation_output"
    logn

    # Count passes and fails from validator output
    algo_passed=$(echo "$validation_output" | grep -c ': PASS' || true)
    algo_failed=$(echo "$validation_output" | grep -c ': FAIL' || true)
    algo_skipped=$(echo "$validation_output" | grep -c ': SKIP' || true)
    algo_case_total=$((algo_passed + algo_failed + algo_skipped))

    thin_separator
    log "Summary: $algo_passed/$algo_case_total passed"
    if [[ $algo_failed -gt 0 ]]; then
        log "         $algo_failed failed"
    fi
    if [[ $algo_skipped -gt 0 ]]; then
        log "         $algo_skipped skipped"
    fi
    logn

    ALGO_PASSED[$algo]=$algo_passed
    ALGO_TOTAL[$algo]=$algo_case_total
    if [[ $algo_failed -eq 0 && $algo_skipped -eq 0 ]]; then
        ALGO_STATUS[$algo]="PASS"
    else
        ALGO_STATUS[$algo]="FAIL"
    fi

    total_passed=$((total_passed + algo_passed))
    total_failed=$((total_failed + algo_failed))
    total_error=$((total_error + algo_skipped))
    total_cases=$((total_cases + algo_case_total))
done

# ── Overall summary ────────────────────────────────────────────────────────
logn
separator
log "OVERALL SUMMARY"
separator
logn

max_name_len=0
for algo in "${ALGOS[@]}"; do
    (( ${#algo} > max_name_len )) && max_name_len=${#algo}
done

for algo in "${ALGOS[@]}"; do
    status="${ALGO_STATUS[$algo]:-UNKNOWN}"
    passed="${ALGO_PASSED[$algo]:-0}"
    total="${ALGO_TOTAL[$algo]:-0}"

    if [[ "$status" == "PASS" ]]; then
        icon="+"
    elif [[ "$status" == "SKIP"* ]]; then
        icon="-"
    else
        icon="X"
    fi

    printf -v padded_algo "%-${max_name_len}s" "$algo"
    log "  [$icon] $padded_algo  $passed/$total passed"
done

logn
log "Total: $total_passed/$total_cases test cases passed across ${#ALGOS[@]} algorithms"
if [[ $total_failed -gt 0 ]]; then
    log "       $total_failed failed"
fi
if [[ $total_error -gt 0 ]]; then
    log "       $total_error skipped/errors"
fi
logn

# ── Print summary to stdout too ───────────────────────────────────────────
echo ""
echo "Results written to: $LOG_FILE"
echo ""
tail -n $((${#ALGOS[@]} + 8)) "$LOG_FILE"
