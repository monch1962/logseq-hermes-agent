# Logseq Hermes Integration

## What This Is

A Hermes Agent skill that enables the agent to read Logseq files, expand on existing notes, and write updates back to the Logseq graph directory. Connects Hermes's reasoning capabilities with Logseq's personal knowledge management.

## Core Value

Hermes can expand on notes captured in Logseq — on demand or via scheduled cron jobs — without manual copy-paste workflows.

## Current State

**Milestone:** v1.0 — Complete

All v1.0 requirements validated and shipped.

## Requirements

### Validated

- ✓ Hermes can read content from Logseq daily journal
- ✓ Hermes can read content from specific Logseq pages
- ✓ Hermes can list all pages in the Logseq graph
- ✓ Hermes can search pages by keyword
- ✓ Hermes can append new content to Logseq daily journal
- ✓ Hermes can create new pages in the Logseq directory
- ✓ Hermes can append blocks to existing pages
- ✓ Skill integrates with Hermes via the skills system
- ✓ Skill is triggerable via Hermes cron scheduler

### Active

(None — v1.0 complete)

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

Logseq uses plain markdown files:
- Daily journal: `journals/YYYYMMDD.md`
- Pages: `pages/{slug}.md`
- Properties via `key:: value` format
- Links via `[[Page Name]]` syntax

## Constraints

- **Tech stack**: Python
- **Logseq location**: Configured via skill configuration
- **File format**: Markdown with Logseq conventions
- **Scope**: Read + append only (no destructive edits)

## Key Decisions

| Decision | Rationale | Outcome |
|----------|---------|---------|
| Skill-based integration | Hermes native extension point | ✓ Good |
| File-based Logseq access | No external API needed; works offline | ✓ Good |
| Append-only writes | Safety; preserves user content | ✓ Good |
| Python implementation | Aligns with Hermes tech stack | ✓ Good |
| python-frontmatter | Parsing library | ✓ Good |
| 2-space indent | Block nesting | ✓ Good |

## Next Milestone Goals

Future considerations:
- Backlinks navigation
- Tag listing
- Journal date ranges
- Context aggregation
- Journal summarization

---

*Last updated: 2026-04-24 after v1.0 milestone*