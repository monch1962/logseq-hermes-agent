# Roadmap: Logseq Hermes Integration

**Created:** 2026-04-24
**Granularity:** coarse
**Phases:** 4

---

## Phases

- [x] **Phase 1: Foundation** - Skill setup, installation, and configuration
- [x] **Phase 2: Read Operations** - Read journal, pages, list, search
- [x] **Phase 3: Write Operations** - Append to journal, create pages, append blocks
- [x] **Phase 4: Automation** - Cron trigger integration

---

## Phase Details

### Phase 1: Foundation
**Goal:** Skill is installable and configurable via Hermes skills system
**Depends on:** Nothing (first phase)
**Requirements:** SKILL-01, SKILL-02, CONFIG-01, CONFIG-02
**Success Criteria** (what must be TRUE):
  1. User can install skill via Hermes skills command and skill appears in skill list
  2. User can configure Logseq graph path via skill configuration
  3. Invalid path configurations are rejected with clear error message
  4. Skill loads successfully and exposes available commands
**Plans:** 1 plan

Plans:
- [x] 01-01-PLAN.md — Skill structure with installation, config, and validation

### Phase 2: Read Operations
**Goal:** Hermes can read content from Logseq graph
**Depends on:** Phase 1
**Requirements:** CORE-01, CORE-02, CORE-03, CORE-04
**Success Criteria** (what must be TRUE):
  1. User can request today's journal and see content from journals/YYYYMMDD.md
  2. User can request a specific page by name and see its content
  3. User can list all pages in the graph and see page names
  4. User can search by keyword and see matching pages with context
**Plans:** 2 plans

Plans:
- [ ] 02-01-PLAN.md — Read journal and page
- [ ] 02-02-PLAN.md — List pages and search

### Phase 3: Write Operations
**Goal:** Hermes can append new content to Logseq graph
**Depends on:** Phase 2
**Requirements:** WRITE-01, WRITE-02, WRITE-03
**Success Criteria** (what must be TRUE):
  1. User can append content to today's journal and it appears at end of file
  2. User can create a new page and it appears in pages directory
  3. User can append a block to existing page and it appears as new block
**Plans:** TBD

### Phase 4: Automation
**Goal:** Skill is triggerable via Hermes cron scheduler
**Depends on:** Phase 3
**Requirements:** SKILL-03
**Success Criteria** (what must be TRUE):
  1. Skill responds to cron triggers and executes configured operations
  2. Scheduled runs write output to Logseq without manual invocation
**Plans:** 1 plan

Plans:
- [x] 04-01-PLAN.md — Cron trigger integration

---

## Progress Table

| Phase | Plans Complete | Status | Completed |
|-------|----------------|--------|-----------|
| 1. Foundation | 1/1 | ✓ Complete | 2026-04-24 |
| 2. Read Operations | 2/2 | ✓ Complete | 2026-04-24 |
| 3. Write Operations | 1/1 | ✓ Complete | 2026-04-24 |
| 4. Automation | 1/1 | ✓ Complete | 2026-04-24 |

---

## Requirement Mapping

| Requirement | Phase |
|-------------|-------|
| SKILL-01 | Phase 1 |
| SKILL-02 | Phase 1 |
| CONFIG-01 | Phase 1 |
| CONFIG-02 | Phase 1 |
| CORE-01 | Phase 2 |
| CORE-02 | Phase 2 |
| CORE-03 | Phase 2 |
| CORE-04 | Phase 2 |
| WRITE-01 | Phase 3 |
| WRITE-02 | Phase 3 |
| WRITE-03 | Phase 3 |
| SKILL-03 | Phase 4 |

---

*Roadmap created: 2026-04-24*