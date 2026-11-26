---
name: forge-skeleton
description: >-
  Build Slice 0 (the Walking Skeleton) right after `forge lock-spec` so the
  repository is buildable, lintable, testable, and runnable end-to-end from day
  one, and wire real verification commands into `.forge/config.toml`.
---

# Forge Skeleton — Slice 0 Walking Skeleton

## Goal
Establish rock-solid engineering foundations BEFORE writing real business features so every subsequent slice has immediate automated feedback.

## Preconditions
- `.forge/state.json` has `spec_locked: true` (verify with `forge status`).
- Run `forge phase SKELETON --note "Building Walking Skeleton"`.

## Deliverables for Slice 0
1. **Project Manifest & Toolchain**:
   - Dependency manifest (`pyproject.toml` / `package.json` / `go.mod`), lockfile, strict type-checking and lint/format configuration.
2. **Local Infrastructure & Config**:
   - `.env.example` with every required environment variable documented (zero committed secrets).
   - `docker-compose.yml` (e.g., PostgreSQL + healthcheck) if the project uses stateful backing services.
   - Initial migration framework setup + one empty/baseline migration check.
3. **Minimal End-to-End Slice**:
   - Approved directory layout matching `.forge/specs/architecture.md`.
   - Minimal runnable entrypoint (e.g., `/health` endpoint or `--version` CLI command).
4. **Automated Test Harness**:
   - At least one passing smoke/health test under the configured `test_prefixes`.
5. **Activate Real Stop Gate Commands**:
   - Propose wiring the real lint/typecheck/test commands into `.forge/config.toml` under `stop_verify_commands` (with user approval).
6. **Verify & Advance**:
   - Execute the full build, lint, typecheck, and test suite and verify exit code 0.
   - Run `forge phase ACTIVE --note "Walking Skeleton verified"`.
   - Proceed to **`forge-slice`** for Slice 1.
