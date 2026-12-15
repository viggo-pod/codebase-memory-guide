#!/usr/bin/env bash
# codebase-memory-guide self-test harness
set -u
REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SKILL_DIR="$REPO_DIR/skills/codebase-memory-guide"
VALIDATOR="${QUICK_VALIDATE:-/root/.agents/skills/skill-creator/scripts/quick_validate.py}"
PASS=0
FAIL=0

ok()   { PASS=$((PASS+1)); echo "  PASS  $1"; }
bad()  { FAIL=$((FAIL+1)); echo "  FAIL  $1"; }

echo "=============================================================="
echo " codebase-memory-guide self-test"
echo "=============================================================="

echo "[1/5] skill-creator quick_validate.py"
if [ -f "$VALIDATOR" ]; then
  if OUT="$(python3 "$VALIDATOR" "$SKILL_DIR" 2>&1)"; then
    ok "quick_validate.py passed: $OUT"
  else
    bad "quick_validate.py failed: $OUT"
  fi
else
  echo "  SKIP  quick_validate.py not found at $VALIDATOR"
fi

echo "[2/5] Script verification suite (evals/scripts/verify_scripts.py)"
if python3 "$REPO_DIR/evals/scripts/verify_scripts.py" >/dev/null 2>&1; then
  ok "verify_scripts.py: all script & fixture test suites passed"
else
  bad "verify_scripts.py exited non-zero"
fi

echo "[3/5] Required files, scripts, 10 scenarios, 8 templates & evals"
MISSING=0
TOTAL=0
for f in \
  "$SKILL_DIR/SKILL.md" \
  "$SKILL_DIR/agents/openai.yaml" \
  "$SKILL_DIR/scripts/validate_scope.py" \
  "$SKILL_DIR/scripts/check_preflight.py" \
  "$SKILL_DIR/scripts/scan_literals.py" \
  "$SKILL_DIR/scripts/scan_ui_elements.py" \
  "$SKILL_DIR/scripts/triage_prompt.py" \
  "$SKILL_DIR/scripts/score_and_gate.py" \
  "$SKILL_DIR/scripts/validate_report.py" \
  "$SKILL_DIR/references/cypher-templates.md" \
  "$SKILL_DIR/references/guardrails-v0.11.md" \
  "$SKILL_DIR/references/subagent-handoff.md" \
  "$SKILL_DIR/references/a4-ui-rules.md" \
  "$SKILL_DIR/references/action-handoffs.md" \
  "$SKILL_DIR/references/scenarios/scout.md" \
  "$SKILL_DIR/references/scenarios/trace.md" \
  "$SKILL_DIR/references/scenarios/impact.md" \
  "$SKILL_DIR/references/scenarios/arch.md" \
  "$SKILL_DIR/references/scenarios/audit.md" \
  "$SKILL_DIR/references/scenarios/pattern.md" \
  "$SKILL_DIR/references/scenarios/coverage.md" \
  "$SKILL_DIR/references/scenarios/security.md" \
  "$SKILL_DIR/references/scenarios/test-gap.md" \
  "$SKILL_DIR/references/scenarios/doc-drift.md" \
  "$SKILL_DIR/use-base/demand-shaping-grill.md" \
  "$SKILL_DIR/use-base/LICENSE-mattpocock-skills" \
  "$SKILL_DIR/example/inspection-plan.md" \
  "$SKILL_DIR/example/report-full.md" \
  "$SKILL_DIR/example/audit-report.md" \
  "$SKILL_DIR/example/impact-report.md" \
  "$SKILL_DIR/example/summary-table.md" \
  "$SKILL_DIR/example/delta-table.md" \
  "$SKILL_DIR/example/subagent-packet.md" \
  "$SKILL_DIR/example/handoff-plan.md" \
  "$REPO_DIR/CHANGELOG.md" \
  "$REPO_DIR/evals/evals.json" \
  "$REPO_DIR/evals/trigger-eval-set.json" \
  "$REPO_DIR/evals/fixtures/clean-repo/.mcp.json" \
  "$REPO_DIR/evals/fixtures/clean-repo/src/app.py" \
  "$REPO_DIR/evals/fixtures/defect-repo/src/worker.py" \
  "$REPO_DIR/evals/fixtures/defect-repo/src/frontend/dashboard.tsx" \
  "$REPO_DIR/evals/fixtures/defect-repo/src/forms/profile_form.tsx" \
  "$REPO_DIR/evals/fixtures/defect-repo/src/blob_stub.py" \
  "$REPO_DIR/evals/fixtures/bad-reports/missing-summary.md" \
  "$REPO_DIR/evals/fixtures/bad-reports/handoff-with-summary.md" \
  "$REPO_DIR/evals/fixtures/bad-reports/valid-report.md" \
  "$REPO_DIR/evals/fixtures/bad-reports/valid-report.json"; do
  TOTAL=$((TOTAL+1))
  if [ ! -s "$f" ]; then
    echo "    missing or empty: $f"
    MISSING=$((MISSING+1))
  fi
done
[ "$MISSING" -eq 0 ] && ok "all $TOTAL required skill/script/template/use-base/fixture/eval files exist and are non-empty" || bad "$MISSING missing/empty files"

echo "[4/5] Scenario structure & eval JSON schema integrity"
SCENARIO_ERR=0
for sc in scout trace impact arch audit pattern coverage security test-gap doc-drift; do
  sf="$SKILL_DIR/references/scenarios/$sc.md"
  for h in "## 1. Intent" "## 2. Tool Boundary" "## 3. Execution Steps" "## 4. Verification Gate" "## 5. Output & Next Steps"; do
    if ! grep -q "$h" "$sf"; then
      echo "    $sc.md missing heading: $h"
      SCENARIO_ERR=$((SCENARIO_ERR+1))
    fi
  done
done
if [ "$SCENARIO_ERR" -eq 0 ]; then
  ok "all 10 scenarios contain the 5 standard sections"
else
  bad "$SCENARIO_ERR missing headings"
fi

if python3 - "$REPO_DIR/evals/evals.json" "$REPO_DIR/evals/trigger-eval-set.json" <<'EOF'
import json, sys
evals = json.load(open(sys.argv[1], encoding="utf-8"))
assert evals.get("skill_name") == "codebase-memory-guide"
assert isinstance(evals.get("evals"), list) and len(evals["evals"]) >= 16
for item in evals["evals"]:
    for key in ("id", "name", "prompt", "expected_output", "expectations"):
        assert key in item, f"missing {key} in eval {item}"
trig = json.load(open(sys.argv[2], encoding="utf-8"))
assert isinstance(trig, list) and len(trig) == 22
assert sum(1 for x in trig if x.get("should_trigger")) == 11
assert sum(1 for x in trig if not x.get("should_trigger")) == 11
EOF
then
  ok "evals.json (16+ cases) and trigger-eval-set.json (22 queries: 11+ / 11-) schemas valid"
else
  bad "evals.json or trigger-eval-set.json schema check failed"
fi

echo "[5/5] Machine-readable summary & delegate alignment"
SUMMARY_ERR=0
for tpl in "$SKILL_DIR/example/audit-report.md" "$SKILL_DIR/example/impact-report.md" "$SKILL_DIR/example/summary-table.md" "$SKILL_DIR/example/report-full.md"; do
  LAST_TWO="$(awk 'NF{lines[++n]=$0} END{if(n>=2) printf "%s\n%s\n", lines[n-1], lines[n]}' "$tpl")"
  if ! printf '%s\n' "$LAST_TWO" | head -n1 | grep -qx "CBM-REVIEW-SUMMARY" \
     || ! printf '%s\n' "$LAST_TWO" | tail -n1 | grep -q "^Project: .*| Scenario: .*| Generated: "; then
    echo "    $tpl does not end with CBM-REVIEW-SUMMARY block"
    SUMMARY_ERR=$((SUMMARY_ERR+1))
  fi
done
if [ "$SUMMARY_ERR" -eq 0 ] \
   && grep -q "## Modes" "$SKILL_DIR/SKILL.md" \
   && grep -q "STOP" "$SKILL_DIR/SKILL.md" \
   && grep -q "Copyright (c) 2026 Matt Pocock" "$SKILL_DIR/use-base/LICENSE-mattpocock-skills" \
   && grep -q "LICENSE-mattpocock-skills" "$SKILL_DIR/use-base/demand-shaping-grill.md" \
   && ! grep -rq "demand-shaping-handoff" "$SKILL_DIR" \
   && ! grep -rqE "serena|cbm2serena" "$SKILL_DIR" "$REPO_DIR/README.md" "$REPO_DIR/README-zh.md" \
   && ! grep -rqE "mattpocock-skills:|gstack:|/ponytail-review|\bwizard\b" "$SKILL_DIR" "$REPO_DIR/README.md" "$REPO_DIR/README-zh.md" \
   && grep -q "AGY Dispatch Protocol" "$SKILL_DIR/references/action-handoffs.md" \
   && grep -q "Per-Document \`md-review\` Handoff" "$SKILL_DIR/references/action-handoffs.md" \
   && grep -qE "\*\*A12\*\*.*\`archify\` \+ \`project-cairn\`" "$SKILL_DIR/references/action-handoffs.md" \
   && grep -q "Missing downstream skills fallback" "$SKILL_DIR/references/action-handoffs.md" \
   && grep -q "Pure document-quality intent" "$SKILL_DIR/SKILL.md" \
   && grep -q "use-base/demand-shaping-grill.md" "$SKILL_DIR/SKILL.md" \
   && ! grep -q "Single-Agent" "$SKILL_DIR/example/inspection-plan.md" \
   && grep -q "open-code-review-delegate" "$SKILL_DIR/SKILL.md" \
   && ! grep -qE "open-code-review([^-\w]|$)" "$SKILL_DIR/SKILL.md" "$SKILL_DIR/references/action-handoffs.md" "$SKILL_DIR"/example/*.md "$SKILL_DIR"/references/scenarios/*.md; then
  ok "CBM-REVIEW-SUMMARY tail placement, Modes/STOP gate, and delegate alignment verified"
else
  bad "summary block placement, Modes/STOP gate, or delegate alignment failed"
fi

SKILL_VER="$(grep -m1 -E '^  version:' "$SKILL_DIR/SKILL.md" | sed -E 's/.*"([^"]+)".*/\1/')"
if [ -n "$SKILL_VER" ] \
   && grep -q "version-$SKILL_VER-blue" "$REPO_DIR/README.md" \
   && grep -q "version-$SKILL_VER-blue" "$REPO_DIR/README-zh.md" \
   && grep -q "^## \[$SKILL_VER\]" "$REPO_DIR/CHANGELOG.md"; then
  ok "version $SKILL_VER consistent across SKILL.md, READMEs, and CHANGELOG.md"
else
  bad "version mismatch across SKILL.md, READMEs, or CHANGELOG.md"
fi

echo "--------------------------------------------------------------"
echo "Summary: PASS=$PASS FAIL=$FAIL"
[ "$FAIL" -eq 0 ]
