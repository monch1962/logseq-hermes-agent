# Research Summary: Logseq Hermes Agent Skill

**Project:** Hermes Agent skill for Logseq integration
**Domain:** Knowledge management / AI agent integration
**Researched:** 2026-04-24
**Overall confidence:** MEDIUM-HIGH

---

## Executive Summary

This research identifies the recommended technology stack for building a Hermes Agent skill that integrates with Logseq. The skill uses file-based integration (reading/writing markdown files directly) rather than Logseq's HTTP API, which is already covered by existing MCP servers.

**Two architectures:**
1. **File-based** (this research): Direct markdown file access. Simpler setup, uses existing Hermes tools.
2. **HTTP API** (documented in FEATURES.md): Via Logseq's localhost:12315 API. Already handled by ergut/mcp-logseq, apw124/logseq-mcp, and similar projects.

**Key recommendation:** Build a file-based skill that reads/writes markdown files directly. This aligns with the user's "append-only writes" requirement and uses Hermes's existing `read_file`/`write_file` tools without requiring Logseq API token setup.

---

## Key Findings

### Stack
- **python-frontmatter** (>=1.1.0) — Parse Logseq frontmatter properties
- **PyYAML** (>=6.0) — Underlying YAML parsing (dependency)
- **pathlib** — stdlib for cross-platform paths
- **requests** (>=2.32.3) — Only if HTTP API needed later

### Architecture
- Skill reads/writes Logseq markdown files directly
- Uses Hermes's existing `read_file` and `write_file` tools
- Append-only is safe: never delete, overwrite, or reorder
- Journal format: `YYYYMMDD.md`, not `YYYY-MM-DD.md`

### Critical Pitfall
- Logseq journal naming uses `journalDay` format (e.g., `20260424.md`), not ISO format
- Frontmatter uses Logseq format (`title::`, `tags::`), not YAML frontmatter
- Block parsing may need custom implementation for full outline support

---

## Implications for Roadmap

Based on research, suggested phase structure:

### Phase 1: Core File Operations
**Goal:** Read and write Logseq files

- Read journal entries by date
- Read page files
- List pages directory
- Write new content (append-only)

**Addresses:** FEATURES.md table stakes (list_pages, get_page, append_block)
**Avoids:** PITFALLS.md #5 (date format), #8 (frontmatter format)

### Phase 2: Property & Block Handling
**Goal:** Full Logseq format support

- Parse Logseq frontmatter (properties)
- Handle page properties (title, tags, alias)
- Journal date conversion

**Addresses:** FEATURES.md set_properties, create_page
**Avoids:** PITFALLS.md #8 (YAML frontmatter vs Logseq properties), #6 (ID vs UUID)

### Phase 3: Advanced / Validation
**Goal:** Skill polish and error handling

- Config validation (graph path)
- File conflict detection
- Skill frontmatter linting (< 1500 chars)

**Addresses:** PITFALLS.md #3 (frontmatter truncation), #4 (path assumptions)
**Avoids:** PITFALLS.md #2 (load failure as success)

---

## Phase Ordering Rationale

1. **Start with file operations** because they use existing Hermes tools. Lowest risk.
2. **Properties come second** because Logseq format is different from standard YAML. Needs research.
3. **Validation last** because it addresses Hermes-specific edge cases.

---

## Research Flags for Phases

| Phase | Likely Needs Deeper Research |
|-------|----------------------------|
| Phase 1: Read | Logseq block structure (outlines, indentation) |
| Phase 2: Properties | Full property schema, custom property types |
| Phase 3: Validation | Existing skill validation patterns |

---

## Confidence Assessment

| Area | Level | Notes |
|------|-------|-------|
| Stack | HIGH | python-frontmatter is stable, well-documented |
| Features | HIGH | Existing MCP servers validate approach |
| Architecture | HIGH | File-based uses Hermes built-in tools |
| Pitfalls | HIGH | Detailed in PITFALLS.md |

---

## Gaps to Address

1. **Full block parsing:** Logseq outlines (indentation, collapse, bullet types) may need custom regex
2. **DB-mode support:** Newer Logseq DB graphs have different file structure
3. **Concurrent writes:** If Logseq is running while skill writes, need file locking
4. **Org-mode:** Logseq supports org-mode format, not just markdown

---

## Sources

- **Hermes AGENTS.md**: `https://github.com/NousResearch/hermes-agent/blob/main/AGENTS.md`
- **python-frontmatter**: `https://pypi.org/project/python-frontmatter/`
- **mcp-logseq**: `https://github.com/ergut/mcp-logseq` (for HTTP patterns)
- **Logseq Properties**: `https://docs.logseq.com/#/page/64146616-a9ab-4fed-bdea-52438cce9aba`