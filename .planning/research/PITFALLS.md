# Domain Pitfalls: Logseq Hermes Agent Skill

**Domain:** Hermes Agent skill development with Logseq file-based integration
**Researched:** 2026-04-24
**Confidence:** HIGH

This document catalogs common mistakes when building a Hermes Agent skill that integrates with Logseq via file-based reads and append-only writes.

---

## Critical Pitfalls

Mistakes that cause rewrites, data loss, or complete skill failure.

### Pitfall 1: Logseq Block Insertion API Bugs

**What goes wrong:** The `.insertBatchBlock()` method has multiple documented bugs in Logseq plugin API that cause silent failures or incorrect block placement.

**Why it happens:** Known bugs in Logseq v0.10.x - v0.17.x plugin API:
- `insertBatchBlock` continues numbering when no property provided (should create without numbering)
- `insertBatchBlock` ignores empty blocks
- `insertBatchBlock` with `{before: false, sibling: false}` inserts BEFORE instead of AFTER
- `insertBlock` with `keepUUID: true` can visually lose blocks

**Consequences:** Content ends up in wrong location or silently fails to insert. User's Logseq graph shows unexpected structure.

**Prevention:** Use direct file append instead of Logseq plugin API. The skill operates file-based, bypassing these API bugs entirely.

**Detection:** Test every block insertion variation (empty/non-empty, before/after, sibling/child) in your target Logseq version. Monitor resulting file structure.

**Phase mapping:** Phase 1 (Read Implementation) - Document correct file format rules. Phase 2 (Write Implementation) - Use file append, avoiding API.

---

### Pitfall 2: Skill Load Failure Treated as Success

**What goes wrong:** When `SKILL.md` exists in command cache but fails to load (file deleted/corrupted between scan and invocation), `build_skill_invocation_message()` returns a truthy error string like `[Failed to load skill: demo]`.

**Why it happens:** Hermes callers check `if msg:` to distinguish success from failure. A truthy string passes this check and gets routed to the model as conversation content.

**Consequences:** Skill appears to work but model receives failure placeholder instead of actual skill instructions. User gets confused responses or silent failures.

**Prevention:** 
```python
# In skill implementation, verify actual loading
loaded = _load_skill_payload(skill_info["skill_dir"], task_id=task_id)
if not loaded:
    return None  # Explicit failure, not truthy string
```

**Detection:** Enable debug logging on skill loads. Add test for "file deleted after scan" scenario. Monitor for `[Failed to load skill:` markers in conversation history.

**Phase mapping:** Phase 3 (Skill Validation) - Add regression test for TOCTOU load failures.

---

### Pitfall 3: SKILL.md Truncation Breaks YAML Frontmatter

**What goes wrong:** `prompt_builder.py` reads only the first 2000 characters of `SKILL.md` before passing to YAML parser. If frontmatter extends past 2000 chars, parser receives truncated YAML and returns empty metadata.

**Why it happens:** The `[:2000]` slice was an optimization to avoid reading huge skill bodies, but doesn't account for frontmatter growth.

**Consequences:** 
- `name` field missing → skill doesn't register as command
- `description` missing → skill doesn't appear in search
- `metadata.hermes.*` conditions ignored → skill loads incorrectly or not at all

**Prevention:** Keep frontmatter under 1500 characters. Use YAML flow style for dense metadata:
```yaml
---
name: logseq-integration
description: Read/write Logseq graphs
version: 1.0.0
metadata: {hermes: {tags: [logseq, knowledge], category: integration}}
---
```

**Detection:** Run `hermes skills check` after skill creation. Verify frontmatter parses correctly. Check skill appears in `/skills list`.

**Phase mapping:** Phase 3 (Skill Validation) - Add frontmatter size check to skill linting.

---

### Pitfall 4: Logseq File Location Assumptions

**What goes wrong:** Code assumes Logseq graph is at a predictable path (e.g., `~/Documents/logseq`) but graph is actually in non-standard location, symlinked, or uses multiple graphs.

**Why it happens:** Logseq supports custom graph directories. Default location varies by OS and user configuration:
- macOS: `~/Documents/logseq`
- Linux: `~/logseq` or `~/.logseq`
- Windows: `%DOCUMENTS%/logseq`
- Custom: User-configured paths

**Consequences:** Skill reads wrong directory or fails with file not found. Appends go to wrong graph entirely.

**Prevention:** 
1. Make Logseq path a required config variable in skill frontmatter
2. Validate directory contains expected Logseq structure (`journals/`, `pages/`)
3. Support both file-based and DB-based graphs

**Detection:** Check for `logseq/graph` config file. Verify `journals/` directory exists. Test read → write round-trip.

**Phase mapping:** Phase 1 (Config) - Add config validation.

---

## Moderate Pitfalls

### Pitfall 5: Journal Date Naming Mismatch

**What goes wrong:** Code generates journal filename as `2026-04-24` but Logseq expects `20260424` (YYYYMMDD without dashes).

**Why it happens:** Confusion between ISO date format (human-readable) and Logseq's internal `journalDay` property format.

**Consequences:** Cannot find or create today's journal entry. Appends fail or go to wrong day.

**Prevention:** Use correct format:
```python
from datetime import date
journal_filename = date.today().strftime("%Y%m%d")  # "20260424"
journal_path = logseq_dir / "journals" / f"{journal_filename}.md"
```

**Detection:** Verify journal file exists after failed read. Check actual filenames in `journals/` directory.

**Phase mapping:** Phase 1 (Read Implementation) - Document Logseq date format requirements.

---

### Pitfall 6: Block UUID vs Entity ID Confusion

**What goes wrong:** Code uses `block.id` for lookups when Logseq internally uses `block.uuid`. IDs can change; UUIDs are stable.

**Why it happens:** Earlier Logseq API returned numeric IDs. Current versions use UUIDs. Documentation sometimes shows one, code uses the other.

**Consequences:** Block lookups fail after reindex. References break silently.

**Prevention:** Use UUIDs for all block operations:
```python
# Prefer:
block = await logseq.Editor.getBlock(uuid=block_uuid)
# Over:
block = await logseq.Editor.getBlock(id=block_id)
```

**Detection:** Check that block references persist after graph reindex. Monitor for stale references.

**Phase mapping:** Phase 1 (Read Implementation) - Use UUIDs exclusively.

---

### Pitfall 7: Concurrent File Write Conflicts

**What goes wrong:** Skill appends to Logseq file while user is editing same file in Logseq app, causing content corruption or loss.

**Why it happens:** Logseq watches graph files and reloads on change. Simultaneous writes from skill and user can cause:
- File locked errors
- Overlapping edits
- Logseq reindex during write

**Consequences:** User loses edits. File corruption. Logseq crashes.

**Prevention:**
1. Use append-only writes (file modification time + lock check)
2. Add retry logic with exponential backoff
3. Detect Logseq is active before writing
4. Consider using Logseq CLI `append` command instead of direct file write

**Detection:** Monitor for file access errors. Check for conflicted copies in `.logseq/` backup directory.

**Phase mapping:** Phase 2 (Write Implementation) - Add file locking and conflict detection.

---

### Pitfall 8: YAML Frontmatter Not Being Written Correctly

**What goes wrong:** Pages created without required frontmatter, or frontmatter uses incorrect format (JSON instead of YAML).

**Why it happens:** Logseq requires specific frontmatter format:
```yaml
title: Page Name
alias: []
tags: []
```
Not:
```json
{"title": "Page Name"}
```

**Consequences:** New pages don't appear correctly. Properties not recognized. References broken.

**Prevention:** Always write valid YAML frontmatter:
```markdown
title: New Page Name
tags: [[from-hermes]]

Content goes here...
```

**Detection:** Open created pages in Logseq. Verify properties appear. Check page appears in search.

**Phase mapping:** Phase 2 (Write Implementation) - Validate YAML output.

---

## Minor Pitfalls

### Pitfall 9: Platform-Specific Path Separator

**What goes wrong:** Code uses Unix `/` paths on Windows or vice versa, causing file not found errors.

**Prevention:** Use `pathlib` consistently:
```python
from pathlib import Path
page_path = logseq_dir / "pages" / f"{slug}.md"  # Cross-platform
```

### Pitfall 10: Logseq Reindex After Write

**What goes wrong:** After writing to Logseq files, skill doesn't account for reindex time before reading back.

**Consequences:** Read immediately after write returns stale data.

**Prevention:** Add delay or verify file modification timestamp before reading back:
```python
write_to_logseq(...)
# Wait for Logseq to process
await asyncio.sleep(0.5)
```

### Pitfall 11: Markdown vs Org-Mode Format

**What goes wrong:** Skill generates markdown format but user uses org-mode (or vice versa).

**Prevention:** Detect user's format preference. Check for `logseq/config` or ask user to configure:
```yaml
config:
  - key: logseq.format
    description: "Logseq format (markdown or org)"
    default: "markdown"
```

---

## Phase-Specific Warnings

| Phase Topic | Likely Pitfall | Mitigation |
|-------------|---------------|------------|
| Phase 1: Read | Wrong path assumptions | Make path configurable, validate directory structure |
| Phase 1: Read | Journal date format | Use YYYYMMDD without dashes |
| Phase 1: Read | Block ID confusion | Use UUIDs exclusively |
| Phase 2: Write | API bugs | Use file append, bypass plugin API |
| Phase 2: Write | File conflicts | Add locking, detect active editing |
| Phase 2: Write | Frontmatter format | Validate YAML before write |
| Phase 3: Validate | Load failure detection | Return None, not truthy error string |
| Phase 3: Validate | Frontmatter size | Keep under 1500 chars |
| Phase 3: Validate | Tool validation | Verify referenced tools exist |

---

## Warning Signs in Development

**Early Detection Signals:**

1. **Skill appears in list but doesn't load** → Frontmatter truncation (Pitfall 3)
2. **"Failed to load skill" in conversation** → Load failure treated as success (Pitfall 2)
3. **Wrong journal content** → Date format mismatch (Pitfall 5)
4. **Block references break** → Using ID instead of UUID (Pitfall 6)
5. **File locked errors** → Concurrent write conflict (Pitfall 7)
6. **Properties not appearing** → Frontmatter format issue (Pitfall 8)

---

## Detection Checklist

Run these checks during development:

- [ ] `hermes skills check` shows skill as valid
- [ ] `/skills list` includes skill with description
- [ ] Journal read returns today's content correctly
- [ ] Page read returns content with frontmatter
- [ ] Append creates new content in correct location
- [ ] New page opens in Logseq with correct title
- [ ] Block references persist after reindex
- [ ] No `[Failed to load skill:` in conversation output

---

## Sources

- Logseq Plugin API Issues: GitHub issues #10729, #10870, #10871 (confirmed bugs in insertBatchBlock)
- Logseq HTTP API: Issue #11372 (method naming inconsistencies with showMsg)
- Hermes Skills: GitHub issues #11200 (load failure as success), #7390 (truncation), #4244 (metadata parser crash)
- Logseq CLI: npm @logseq/cli documentation (append command restrictions)
- Logseq Format: Logseq docs for journalDay format, page properties

---

*Generated 2026-04-24 for .planning/research/*