# AGENTS.md

## Project: Logseq Hermes Integration

A Hermes Agent skill that enables reading and writing to Logseq files.

## Context

- **Core Value:** Hermes can expand on notes captured in Logseq — on demand or via scheduled cron jobs
- **Current Phase:** Phase 1 (Foundation)
- **Documentation:** See `.planning/` for full project context

## Phase 1 Goals

1. Skill installable via Hermes skills system
2. Configurable Logseq graph path
3. Path validation with clear errors
4. Successful skill load

## Workflow

Use the GSD workflow for this project:

1. `/gsd-discuss-phase 1` — Gather context before planning
2. `/gsd-plan-phase 1` — Create execution plan
3. `/gsd-execute-phase 1` — Execute the plan
4. `/gsd-verify-phase 1` — Verify deliverables
5. `/gsd-transition 2` — Move to next phase

## Key Research Findings

- Logseq journal naming: `YYYYMMDD.md` (no dashes)
- File-based integration (no HTTP API needed for v1)
- Append-only writes (safety constraint)
- Use `python-frontmatter` for parsing