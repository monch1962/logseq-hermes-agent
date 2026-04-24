# Requirements: Logseq Hermes Integration

**Defined:** 2026-04-24
**Core Value:** Hermes can expand on notes captured in Logseq — on demand or via scheduled cron jobs — without manual copy-paste workflows.

## v1 Requirements

### Core Operations

- [x] **CORE-01**: Hermes can read content from Logseq daily journal files
- [x] **CORE-02**: Hermes can read content from specific Logseq pages
- [x] **CORE-03**: Hermes can list all pages in the Logseq graph
- [x] **CORE-04**: Hermes can search pages by keyword

### Writing Operations

- [ ] **WRITE-01**: Hermes can append new content to Logseq daily journal
- [ ] **WRITE-02**: Hermes can create new pages in the Logseq directory
- [ ] **WRITE-03**: Hermes can append blocks to existing pages

### Skill Integration

- [x] **SKILL-01**: Skill is installable via Hermes skills system
- [x] **SKILL-02**: Skill reads Logseq path from configuration

### Configuration

- [x] **CONFIG-01**: User can configure Logseq graph path
- [x] **CONFIG-02**: Config validated on skill load

## v2 Requirements

### Navigation & Context

- **NAV-01**: Get backlinks for a page
- **NAV-02**: List all tags in graph
- **NAV-03**: Get journal entries for date ranges

### Advanced Operations

- **ADV-01**: Context aggregation (pull related content for AI tasks)
- **ADV-02**: Journal summarization

## Out of Scope

| Feature | Reason |
|---------|--------|
| Direct editing of existing content | Append-only preserves user content; expand only |
| Delete operations | Knowledge loss risk; not aligned with Logseq philosophy |
| HTTP API integration | File-based access sufficient for v1 |
| Bidirectional sync | Not needed for initial use case |
| DB-mode graph support | File graphs sufficient for v1 |

## Traceability

Which phases cover which requirements.

| Requirement | Phase | Status |
|-------------|-------|--------|
| CORE-01 | Phase 2 | Complete |
| CORE-02 | Phase 2 | Complete |
| CORE-03 | Phase 2 | Complete |
| CORE-04 | Phase 2 | Complete |
| WRITE-01 | Phase 3 | Pending |
| WRITE-02 | Phase 3 | Pending |
| WRITE-03 | Phase 3 | Pending |
| SKILL-01 | Phase 1 | Complete |
| SKILL-02 | Phase 1 | Complete |
| SKILL-03 | Phase 4 | Pending |
| CONFIG-01 | Phase 1 | Complete |
| CONFIG-02 | Phase 1 | Complete |

**Coverage:**
- v1 requirements: 12 total
- Mapped to phases: 12 ✓
- Unmapped: 0 ✓

---
*Requirements defined: 2026-04-24*
*Last updated: 2026-04-24 after initial definition*