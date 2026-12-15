# Delta Comparison Template (Follow-Up / Re-check)

> Prerequisite: **Before** and **After** scans must use identical `--scope`, `--tier`, and `--format`. Follow-up delta tables omit `CBM-REVIEW-SUMMARY`.

| Category | Before | After | Delta | Status |
|---|---|---|---|---|
| P0 Findings | `N` | `N` | `-N / 0 / +N` | Resolved / Remaining / Regressed |
| P1 Findings | `N` | `N` | `-N / 0 / +N` | Resolved / Remaining / Regressed |
| P2 Findings | `N` | `N` | `-N / 0 / +N` | Unchanged / Resolved |
| Cycles (`get_architecture`) | `0` | `0` | `0` | Clean / New Cycles |
| Snapshot Regressions (`compare_graphs`) | `0` | `0` | `0` | Clean / Regressed |

## Resolved / Remaining / New (Reference `#` IDs from Prior Report)

- **Resolved**: `<#ID symbol/issue fixed>`
- **Remaining**: `<#ID symbol/issue still open>`
- **New**: `<new findings introduced by edits, or none>`
