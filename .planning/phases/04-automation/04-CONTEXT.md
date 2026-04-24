# Phase 4: Automation - Context

**Gathered:** 2026-04-24
**Status:** Ready for planning

<domain>
## Phase Boundary

Making the Logseq skill triggerable via Hermes cron scheduler.

**Scope:** Enable scheduled/automated execution — skill runs without manual invocation.

</domain>

<decisions>
## Implementation Decisions

### Cron Configuration
- **D-01:** In skill config — Cron expression defined in skill's config.yaml. Keep it simple for v1.

### Triggered Operations
- **D-02:** User configurable — Users configure which operations run on their schedule. Supports flexibility.

### Output Destination
- **D-03:** Configurable — Users specify where automated content goes (journal, specific page, etc.).

### Failure Handling
- **D-04:** Log and skip — When Logseq unavailable, log error and skip this run. Don't fail silently or retry excessively.

### Prior Decisions (carried forward)
- **File-based** — No HTTP API
- **Append-only** — Preserve user content
- **2-space indent** — Block nesting

</decisions>

<canonical_refs>
## Canonical References

- `.planning/research/STACK.md` — python-frontmatter for file handling
- `.planning/research/PITFALLS.md` — Common pitfalls

</canonical_refs>

<specifics>
## Specific Ideas

- Skill config includes cron schedule parameter
- Failure mode logs to Hermes, skips this run

</specifics>

<deferred>
## Deferred Ideas

None — all decisions captured

</deferred>

---

*Phase: 04-automation*
*Context gathered: 2026-04-24*