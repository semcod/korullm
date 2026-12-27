# Ticket 010: Upgrade wellmanifest/new-project to 0.20.186

- **ID**: ticket-010
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-27

## Goal and scope

Upgrade `semcod/korullm` from `wellmanifest/new-project` `0.18.10` to `0.20.186` (`d27c2562dc9f0d4caa8c0ce77be9db98658e29ac`) using the verified `--standard-adoption-plan` and `--upgrade-ownership-plan` (`managedTargetTakeovers` for `.governance/standard-packs.json` and `.governance/standard_pack_check.py`) after `#13` and `#14`.

## Acceptance criteria

- [x] AC-01: Managed adoption files and `.governance/manifest.lock.json` match `d27c2562dc9f0d4caa8c0ce77be9db98658e29ac` and `./project/governance-check.sh --actor ci` passes.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.

<!-- ticket-radar:start -->
## Ticket Radar

Initial planned-scope estimate; advisory only, not execution or merge approval.

| Measure | Initial assessment |
| --- | --- |
| Impact score | 72/100 |
| Complexity | L |
| Estimated effort | 213 min |
| Planning budget | 120 min |
| Split recommended | yes |

Diagnostics: RADAR-ACCEPTANCE-MISSING, RADAR-BUDGET-EXCEEDED.
<!-- ticket-radar:end -->
