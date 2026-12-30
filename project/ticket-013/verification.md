# Verification: ticket-013

- `PYTHONDONTWRITEBYTECODE=1 python3 -B -m pytest -q -o addopts="" tests/test_dockuri_manifest.py`: `2 passed in 0.20s` (zero skips, recursive `_assert_closed_schema` over all 5 operations, `LlmStrategy.label` and `ResolvedLlmEnvironment` field checks).
- CoTutorial `29eb3cb` `_classify_output_schema` over `src/dockuri.json`: `TOTAL: 5 NON_CLOSED: []`.
- `PYTHONDONTWRITEBYTECODE=1 ruff check tests/test_dockuri_manifest.py`: `All checks passed!`.
- `PYTHONDONTWRITEBYTECODE=1 ./project/governance-check.sh`: `GOV-PASS: passed (0 errors, 1 warnings)` (pre-existing `GOV-WORKSTREAM-005` warning for `LICENSE`).
- Secret/host-path leak scan: `LEAK_HITS: []`; zero edits to `src/korullm/**`; `grants_execution_authority: false`.
