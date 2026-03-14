#!/usr/bin/env bash
set -uo pipefail

# Configuration
SLOP="./slop"
SOLUTION_DIR="solution"
TESTS_DIR="tests"
LOG_FILE="results.log"
COMPILE_TIMEOUT=5
RUN_TIMEOUT=30
VENV="$TESTS_DIR/.venv/bin/activate"

# Derived paths (set after cd to repo root)
REPO_ROOT="$(cd "$(dirname "$0")" && pwd)"
cd "$REPO_ROOT"

# Algorithms (derived from solution/*.slop)
ALGOS=()
for f in "$SOLUTION_DIR"/*.slop; do
    name="$(basename "$f" .slop)"
    ALGOS+=("$name")
done

# Track overall stats
declare -A COMPILE_STATUS   # algo -> PASS|FAIL
declare -A TEST_PASSED      # algo -> count
declare -A TEST_FAILED      # algo -> count
declare -A TEST_SKIPPED     # algo -> count
declare -A TEST_TOTAL       # algo -> count
declare -A VALIDATOR_OUTPUT  # algo -> captured validator text

# ─── Helpers ────────────────────────────────────────────────────────────────

log() { echo "$1" >> "$LOG_FILE"; }

separator() {
    log "============================================================"
}

# ─── Stage 0: Header ───────────────────────────────────────────────────────

> "$LOG_FILE"
separator
log "RESULTS LOG — run_tests.sh"
log "Timestamp: $(date)"
log "Sloplang transpiler: $SLOP"
log "Compile timeout: ${COMPILE_TIMEOUT}s | Run timeout: ${RUN_TIMEOUT}s"
separator
log ""

echo "=== Sloplang Test Runner ==="
echo ""

# ─── Stage 1: Compilation ──────────────────────────────────────────────────

echo "--- Stage 1: Compilation ---"

COMPILED_ALGOS=()
TMPDIR_BIN=$(mktemp -d)
trap 'rm -rf "$TMPDIR_BIN"' EXIT

for algo in "${ALGOS[@]}"; do
    slop_file="$SOLUTION_DIR/${algo}.slop"
    go_file="$SOLUTION_DIR/${algo}.go"
    binary="$TMPDIR_BIN/${algo}"

    # Clean any stale .go file so we can detect fresh transpilation
    rm -f "$go_file"

    # Transpile: ./slop creates a .go file then tries to compile+run.
    # We just need the .go file — kill after timeout.
    output=$(timeout "$COMPILE_TIMEOUT" "$SLOP" "$slop_file" 2>&1 || true)

    # Check if transpilation produced errors
    if echo "$output" | grep -qi "error\|panic\|parse\|unexpected\|illegal\|cannot\|failed"; then
        COMPILE_STATUS[$algo]="FAIL"
        echo "  [X] $algo — COMPILE ERROR"
        separator >> "$LOG_FILE"
        log "PROGRAM: $algo"
        separator >> "$LOG_FILE"
        log "Compilation: FAIL"
        log ""
        log "Compiler output:"
        echo "$output" >> "$LOG_FILE"
        log ""
        continue
    fi

    # Verify .go file was produced
    if [ ! -f "$go_file" ]; then
        COMPILE_STATUS[$algo]="FAIL"
        echo "  [X] $algo — NO .go FILE PRODUCED"
        separator >> "$LOG_FILE"
        log "PROGRAM: $algo"
        separator >> "$LOG_FILE"
        log "Compilation: FAIL (no .go file produced)"
        log ""
        continue
    fi

    # Compile .go -> binary
    go_output=$(go build -o "$binary" "$go_file" 2>&1)
    go_exit=$?

    if [ $go_exit -ne 0 ]; then
        COMPILE_STATUS[$algo]="FAIL"
        echo "  [X] $algo — GO BUILD ERROR"
        separator >> "$LOG_FILE"
        log "PROGRAM: $algo"
        separator >> "$LOG_FILE"
        log "Compilation: FAIL (go build failed)"
        log ""
        log "Go build output:"
        echo "$go_output" >> "$LOG_FILE"
        log ""
        continue
    fi

    COMPILE_STATUS[$algo]="PASS"
    COMPILED_ALGOS+=("$algo")
    echo "  [+] $algo — OK"
done

echo ""
echo "  Compiled: ${#COMPILED_ALGOS[@]}/${#ALGOS[@]}"
echo ""

# ─── Stage 2: Test Execution ───────────────────────────────────────────────

echo "--- Stage 2: Test Execution ---"

for algo in "${COMPILED_ALGOS[@]}"; do
    binary="$TMPDIR_BIN/${algo}"
    input_dir="$TESTS_DIR/$algo/inputs"
    actual_dir="$TESTS_DIR/$algo/actual_outputs"

    # Skip if no test inputs
    if [ ! -d "$input_dir" ]; then
        echo "  [-] $algo — no inputs/ directory, skipping"
        continue
    fi

    # Create actual_outputs directory
    mkdir -p "$actual_dir"

    test_count=$(find "$input_dir" -name "*.txt" | wc -l)
    echo -n "  $algo: running $test_count tests... "

    run_ok=0
    run_fail=0
    for input_file in "$input_dir"/*.txt; do
        fname="$(basename "$input_file")"
        output_file="$actual_dir/$fname"

        timeout "$RUN_TIMEOUT" "$binary" < "$input_file" > "$output_file" 2>/dev/null
        exit_code=$?

        if [ $exit_code -eq 124 ]; then
            # Timeout
            echo "TIMEOUT" > "$output_file"
            run_fail=$((run_fail + 1))
        elif [ $exit_code -ne 0 ]; then
            run_fail=$((run_fail + 1))
        else
            run_ok=$((run_ok + 1))
        fi
    done

    echo "done (${run_ok} ran, ${run_fail} errors)"
done

echo ""

# ─── Stage 3: Validation ───────────────────────────────────────────────────

echo "--- Stage 3: Validation ---"

# Activate venv if present
if [ -f "$VENV" ]; then
    # shellcheck disable=SC1090
    source "$VENV"
fi

for algo in "${COMPILED_ALGOS[@]}"; do
    algo_test_dir="$TESTS_DIR/$algo"
    validator="$algo_test_dir/validator.py"
    actual_dir="$algo_test_dir/actual_outputs"

    # Begin log section for this program
    separator >> "$LOG_FILE"
    log "PROGRAM: $algo"
    separator >> "$LOG_FILE"
    log "Compilation: PASS"
    log ""

    if [ ! -f "$validator" ]; then
        echo "  [-] $algo — no validator.py"
        log "Validation: SKIPPED (no validator.py)"
        log ""
        TEST_PASSED[$algo]=0
        TEST_FAILED[$algo]=0
        TEST_SKIPPED[$algo]=0
        TEST_TOTAL[$algo]=0
        continue
    fi

    if [ ! -d "$actual_dir" ]; then
        echo "  [-] $algo — no actual_outputs/"
        log "Validation: SKIPPED (no actual_outputs/)"
        log ""
        TEST_PASSED[$algo]=0
        TEST_FAILED[$algo]=0
        TEST_SKIPPED[$algo]=0
        TEST_TOTAL[$algo]=0
        continue
    fi

    # Run validator and capture output
    val_output=$(python "$validator" 2>&1)
    val_exit=$?
    VALIDATOR_OUTPUT[$algo]="$val_output"

    # Parse validator output for per-case results
    passed=0
    failed=0
    skipped=0
    total=0

    log "Test Results:"
    while IFS= read -r line; do
        # Validator lines look like: "  01.txt: PASS — PASS" or "  01.txt: FAIL — ..."
        if echo "$line" | grep -qE "^\s+[0-9]+\.txt:"; then
            total=$((total + 1))
            log "$line"
            if echo "$line" | grep -q "PASS"; then
                passed=$((passed + 1))
            elif echo "$line" | grep -q "SKIP"; then
                skipped=$((skipped + 1))
            else
                failed=$((failed + 1))
            fi
        fi
    done <<< "$val_output"

    TEST_PASSED[$algo]=$passed
    TEST_FAILED[$algo]=$failed
    TEST_SKIPPED[$algo]=$skipped
    TEST_TOTAL[$algo]=$total

    log ""
    log "Summary: ${passed}/${total} passed, ${failed} failed, ${skipped} skipped"
    log ""

    if [ $val_exit -eq 0 ]; then
        echo "  [+] $algo — ${passed}/${total} passed"
    else
        echo "  [X] $algo — ${passed}/${total} passed, ${failed} failed"
    fi
done

# Log sections for programs that failed compilation (already logged above)
# Just add summary lines
for algo in "${ALGOS[@]}"; do
    if [ "${COMPILE_STATUS[$algo]}" = "FAIL" ]; then
        TEST_PASSED[$algo]=0
        TEST_FAILED[$algo]=0
        TEST_SKIPPED[$algo]=0
        TEST_TOTAL[$algo]=0
        # Compilation failure was already logged in Stage 1
        log "Summary: 0/0 passed (compilation failed)"
        log ""
    fi
done

echo ""

# ─── Stage 4: Overall Summary ──────────────────────────────────────────────

separator >> "$LOG_FILE"
log "OVERALL SUMMARY"
separator >> "$LOG_FILE"
log ""

compiled_count=${#COMPILED_ALGOS[@]}
total_algos=${#ALGOS[@]}
log "Compiled: ${compiled_count}/${total_algos}"
log ""

overall_passed=0
overall_failed=0
overall_skipped=0
overall_total=0

for algo in "${ALGOS[@]}"; do
    p=${TEST_PASSED[$algo]:-0}
    f=${TEST_FAILED[$algo]:-0}
    s=${TEST_SKIPPED[$algo]:-0}
    t=${TEST_TOTAL[$algo]:-0}

    overall_passed=$((overall_passed + p))
    overall_failed=$((overall_failed + f))
    overall_skipped=$((overall_skipped + s))
    overall_total=$((overall_total + t))

    if [ "${COMPILE_STATUS[$algo]}" = "FAIL" ]; then
        log "  [X] $algo: COMPILE FAIL"
    elif [ "$f" -eq 0 ] && [ "$t" -gt 0 ]; then
        log "  [+] $algo: ${p}/${t} passed"
    elif [ "$t" -eq 0 ]; then
        log "  [-] $algo: no tests"
    else
        log "  [X] $algo: ${p}/${t} passed, ${f} failed"
    fi
done

log ""
log "Total test cases: ${overall_passed}/${overall_total} passed, ${overall_failed} failed, ${overall_skipped} skipped"
log "Across ${compiled_count} compiled programs (${total_algos} total)"
separator >> "$LOG_FILE"

# Print summary to terminal too
echo "=== Overall Summary ==="
echo "  Compiled: ${compiled_count}/${total_algos}"
echo "  Tests: ${overall_passed}/${overall_total} passed, ${overall_failed} failed, ${overall_skipped} skipped"
echo ""
echo "Full results written to: $LOG_FILE"
