# Phase 2: Read Operations - Context

**Gathered:** 2026-04-24
**Status:** Ready for planning

<domain>
## Phase Boundary

Read journal files, read pages, list all pages, and search pages in the Logseq graph.

</domain>

<decisions>
## Implementation Decisions

### Content Parsing
- **D-01:** Full block parse — Parse Logseq block hierarchy and all properties. Extract structured data (not just raw markdown).

### List Format
- **D-02:** Names only — Return just page names when listing. Keep it simple for v1.

### Search Approach
- **D-03:** Content search — Full-text search within page content (not just filenames).

### Error Handling
- **D-04:** Specific error + suggestion — When content doesn't exist, provide specific error and suggest valid alternatives.

</decisions>

<canonical_refs>
## Canonical References

- `.planning/research/STACK.md` — Technology stack (python-frontmatter)
- `.planning/research/FEATURES.md` — Feature definitions
- `.planning/research/PITFALLS.md` — Common pitfalls to avoid

</canonical_refs>

<specifics>
## Specific Ideas

- Use python-frontmatter for parsing
- Logseq journal naming: `YYYYMMDD.md` (no dashes)

</specifics>

<deferred>
## Deferred Ideas

None — discussion stayed within phase scope

</deferred>

---

*Phase: 02-read-operations*
*Context gathered: 2026-04-24*