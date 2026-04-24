# Logseq Hermes Integration

## What This Is

A Hermes Agent skill that enables the agent to read Logseq files, expand on existing notes, and write updates back to the Logseq graph directory. Connects Hermes's reasoning capabilities with Logseq's personal knowledge management.

## Core Value

Hermes can expand on notes captured in Logseq — on demand or via scheduled cron jobs — without manual copy-paste workflows.

## Requirements

### Validated

(None yet — ship to validate)

### Active

- [ ] Hermes can read content from Logseq daily journal
- [ ] Hermes can read content from specific Logseq pages
- [ ] Hermes can append new content to Logseq daily journal
- [ ] Hermes can create new pages in the Logseq directory
- [ ] Skill integrates with Hermes via the skills system
- [ ] Skill is triggerable via Hermes cron scheduler

### Out of Scope

- Direct editing of existing page content (expand only, not overwrite)
- Logseq API integration (file-based only)
- Bidirectional sync with Logseq

## Context

Hermes Agent (nousresearch/hermes-agent) is a self-improving AI agent with:
- Skills system for procedural memory and extended capabilities
- MCP integration for external tool servers
- Cron scheduler for automated tasks
- File-based tool access

Logseq uses plain markdown files with special syntax:
- Daily journal: `journals/YYYY-MM-DD.md`
- Pages: `pages/{slug}.md`
- Properties via YAML frontmatter
- Links via `[[Page Name]]` syntax

Initial use case: Expand on notes captured in Logseq. Future use cases deferred.

## Constraints

- **Tech stack**: Python (aligned with Hermes codebase)
- **Logseq location**: Configured via skill configuration
- **File format**: Markdown with Logseq conventions
- **Scope**: Read + append only (no destructive edits)

## Key Decisions

| Decision | Rationale | Outcome |
|----------|-----------|---------|
| Skill-based integration | Hermes native extension point | — Pending |
| File-based Logseq access | No external API needed; works offline | — Pending |
| Append-only writes | Safety; preserves user content | — Pending |
| Python implementation | Aligns with Hermes tech stack | — Pending |

---

*Last updated: 2026-04-24 after initialization*