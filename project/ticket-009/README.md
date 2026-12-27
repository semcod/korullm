# Ticket 009: adopt-wellman-standard-packs

- **ID**: ticket-009
- **Owner**: agent:antigravity
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-10-17

## Goal and scope

Install `.governance/standard-packs.json`, `.governance/standard_pack_check.py`, and `.governance/standard-adoption.json` to adopt `wellmanifest/wellman` baseline standard packs in `korullm`.

## Acceptance criteria

- [x] AC-01: `python3 .governance/standard_pack_check.py --root .` passes with `findings=0`.
- [x] AC-02: `./project/governance-check.sh` passes with 0 errors.
- [x] AC-03: Assign `.gitignore`, `.gitattributes`, `.cache`, `.subactor/**`, and `.githooks/**` to `governance.ownedPaths` in `.governance/manifest.json` to prepare `wellmanifest/new-project` `0.20.186` adoption.
- [x] AC-04: Assign the remaining 10 standard-managed governance paths (`.aider.conf.yml`, `.cursor/rules/**`, `.github/copilot-instructions.md`, `.github/workflows/new-project-*.yml`, `CLAUDE.md`, `GEMINI.md`, `scripts/install-agent-hosts.sh`, `wellmanifest_governance.py`, `worktree-guard.yaml`) to `governance.ownedPaths`.

## Participants

- Human participant: unresolved; no user-* file was created by this script.
- Agent participant: [ai-antigravity.md](ai-antigravity.md)
