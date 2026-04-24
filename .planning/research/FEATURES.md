# Research: Feature Landscape for Logseq Integration

**Project:** Hermes Agent - Logseq Integration  
**Researched:** April 2026  
**Context:** File-based Logseq integration via local HTTP API, append-only writes  
**Confidence:** HIGH

---

## Executive Summary

This research identifies the feature landscape for a Hermes Agent skill that reads and writes to Logseq. Logseq is an outliner-based knowledge management tool with a local-first architecture. Integration happens via the Logseq HTTP API (localhost:12315), which exposes the plugin API through JSON-RPC. Multiple MCP servers already exist in the ecosystem (joelhooks/logseq-mcp-tools, ergut/mcp-logseq, eugeneyvt/logseq-mcp-server, hsiang119/logseq-mcp-server), providing a well-established pattern for AI-to-Logseq integration.

**Key insight:** The ecosystem has converged on the MCP pattern with pages, blocks, and search as the core domain entities. Append-only writes are a deliberate safety constraint that aligns with Logseq's append-oriented nature (typically used for journals, meeting notes, reference captures).

---

## Table Stakes

Features that users expect any Logseq integration to provide. Missing these = incomplete product.

### Core Reading Operations

| Feature | Description | Complexity | Notes |
|---------|-------------|------------|-------|
| **List All Pages** | Retrieve all pages in graph with metadata (title, tags, links) | Low | Essential for discovery. Returns PageEntity with id, name, uuid. |
| **Read Page Content** | Fetch full page content as block tree | Low | Use `logseq.Editor.getPageBlocksTree()` - returns hierarchical blocks. |
| **Get Page by Name/UUID** | Fetch specific page by identifier | Low | Primary lookup mechanism. UUID preferred for reliability. |
| **Get Block** | Fetch single block by UUID | Low | Returns BlockEntity with content, properties, children. |
| **Search Pages/Blocks** | Full-text search across graph | Medium | Logseq DB has native full-text search. File graphs need parsing. |

### Core Writing Operations

| Feature | Description | Complexity | Notes |
|---------|-------------|------------|-------|
| **Create Page** | Create new page with optional properties | Low | Use `logseq.Editor.createPage(pageName, properties, opts)`. Supports first block creation. |
| **Append Block to Page** | Add block to end of existing page | Low | Core write primitive. Use `logseq.Editor.appendBlockInPage(page, content, properties)`. |
| **Create Journal Entry** | Create dated journal page | Low | Logseq has first-class journal support via `logseq.Editor.createJournalPage(date)`. |
| **Set Properties** | Add/modify block or page properties | Medium | Properties are key-value metadata. Property schema validation exists in DB mode. |

### Navigation & Context

| Feature | Description | Complexity | Notes |
|---------|-------------|------------|-------|
| **Get Backlinks** | Find pages linking to a specific page | Medium | Critical for knowledge graph navigation. Use `getPageLinkedReferences()`. |
| **Get Forward Links** | Find pages a page links to | Low | Part of page entity. |
| **Get Tags** | List all tags in graph | Low | Use `getAllTags()`. |

### API Access Requirements

| Feature | Description | Complexity | Notes |
|---------|-------------|------------|-------|
| **Enable HTTP API** | Configure Logseq to expose API | Low | Settings → Advanced → Enable HTTP APIs → Generate token |
| **Token Authentication** | Bearer token for API calls | Low | All API calls require `Authorization: Bearer <token>` header |
| **API Server Lifecycle** | Start/stop API with Logseq | Low | Server runs on localhost:12315 (default) |

---

## Differentiators

Features that set a product apart. Not expected by default, but highly valued by power users.

### Advanced Operations

| Feature | Value Proposition | Complexity | Notes |
|---------|-------------------|------------|-------|
| **Draft/Edit Requests** | Expand on existing notes rather than overwrite | High | Requires reading context, understanding structure, appending intelligently |
| **Journal Summarization** | Summarize journal entries for date ranges | Medium | Useful for AI context retention. Requires pattern analysis. |
| **Template System** | Enforce page/block templates with variable substitution | Medium | Single-block templates with property injection. See ergut/mcp-logseq. |
| **Smart Queries** | Execute natural language queries using DataScript | High | Leverage Logseq's native Datalog query engine |
| **Graph Analysis** | Analyze knowledge graph structure, connections | High | Return network metrics, clustering, orphaned pages |

### AI-Native Operations

| Feature | Value Proposition | Complexity | Notes |
|---------|-------------------|------------|-------|
| **Context Aggregation** | Pull relevant context for AI tasks | Medium | Auto-discover related pages, backlinks based on query |
| **Knowledge Gap Detection** | Identify unlinked or orphaned concepts | High | Graph topology analysis |
| **Auto-Tagging** | Suggest tags based on content analysis | High | Requires LLM + content understanding |
| **Connection Suggestions** | Suggest links between new and existing content | High | Relationship mining |

### Enhanced Search

| Feature | Value Proposition | Complexity | Notes |
|---------|-------------------|------------|-------|
| **Semantic Vector Search** | Embedding-based similarity search | High | Requires vector DB (optional, not core) |
| **Property Filtering** | Filter by property values | Medium | Query by tags::, status::, custom properties |
| **Date Range Queries** | Filter by date (journals) | Low | Built-in Datalog supports date filtering |

---

## Anti-Features

Explicit features to NOT build. These either conflict with Logseq's design or introduce unacceptable risk.

| Anti-Feature | Why Avoid | Safer Alternative |
|--------------|-----------|-------------------|
| **Direct File Manipulation** | Bypasses Logseq graph index; can cause sync issues | Use HTTP API which keeps index in sync |
| **Delete Operations** | Knowledge loss risk; Logseq is append-oriented | Avoid delete. Use collapse/hide instead. |
| **Overwrite Existing Content** | Breaks audit trail; defeats version control purpose | Append new blocks; keep history intact |
| **Rename/Move Pages** | Can break thousands of links | Let users manually manage renames |
| **Bulk Delete** | Unacceptable data loss risk | Not supported in append-only paradigm |
| **Edit Block Content** | Destroys original intent; breaks provenance | Append correction blocks instead |
| **Reorder Blocks** | Manual sorting in Logseq is user preference | Don't automate block ordering |
| **Force Sync** | Can cause corruption if concurrent edits exist | Trust Logseq's sync mechanism |

### Safety Guidelines (Required for Append-Only)

From existing MCP tools (eliteai.tools/agent-skills/writing-to-logseq):

1. **Verify before delete** - Always confirm block exists before any removal (even if deletion is disabled)
2. **Use unique titles** - Check page existence before creating to avoid duplicates
3. **Validate properties** - Ensure property types match schema (date, number, etc.)
4. **Handle errors gracefully** - Connection errors, validation errors, duplicate errors
5. **Rate limiting** - Don't spam API with rapid sequential requests

---

## Feature Dependencies

```
# Core Reading Dependency Graph
list_pages
  └─> get_page (by iterating pages)
       └─> get_page_blocks_tree
            └─> get_block (for nested content)
                 └─> get_block_properties

search_pages
  └─> filter by tags, date ranges
  └─> get_backlinks

# Core Writing Dependency Graph
create_page
  └─> append_block (implicit first block or explicit)

append_block_to_page
  └─> page must exist (verify first)
  └─> set_properties (optional)

# Journal Dependency Graph
create_journal_entry
  └─> auto-detect date format
  └─> append to journal (not regular page)
  └─> apply journal template (optional)

# Context Aggregation Dependency Graph
context_for_ai
  ├─> list_pages
  ├─> get_page (multiple)
  ├─> get_backlinks
  ├─> search_pages (semantic)
  └─> synthesize into context prompt
```

---

## Architecture Patterns (From Ecosystem)

### MCP Tool Organization (Recommended)

Based on ergut/mcp-logseq structure:

```
/src
  /entities/        # Domain logic (blocks, pages, properties)
  /tools/           # MCP tool implementations (search, get, edit, delete)
  /parsers/         # Content parsing
  /adapters/        # Logseq HTTP API client
```

**Tool naming convention:** Unified CRUD-like operations (search, get, create, append) align with user expectations.

### JSON-RPC API Pattern

All integrations use the same underlying pattern:

```json
// Request
{
  "method": "logseq.Editor.methodName",
  "args": [arg1, arg2]
}

// Response
{
  "id": 1,
  "result": {...},
  "error": null
}
```

### Verified API Methods (from @logseq/libs)

| Namespace | Methods |
|-----------|---------|
| **logseq.Editor** | createPage, getPage, getPageBlocksTree, appendBlockInPage, getCurrentPage, getCurrentBlock |
| **logseq.DB** | datascriptQuery, q (Datalog DSL), onChanged, onBlockChanged |
| **logseq.App** | getCurrentGraphConfigs, getCurrentGraphFavorites, registerCommandPalette |
| **logseq.UI** | showMsg, confirm, openExternalLink |

---

## Phase Recommendations

### MVP Phase 1: Core Operations
**Goal:** Establish basic read/write capability

| Feature | Rationale |
|---------|------------|
| list_pages | Essential for discovery |
| get_page + get_page_blocks_tree | Reading content |
| append_block_to_page | Core write primitive |
| create_page | New page creation |
| search_pages | Basic search |

### Phase 2: Navigation & Context
**Goal:** Enable knowledge graph navigation

| Feature | Rationale |
|---------|------------|
| get_backlinks | Navigate relationships |
| get_all_tags | Discovery via tags |
| create_journal_entry | Date-bound context |

### Phase 3: Intelligence
**Goal:** Differentiate with AI-native features

| Feature | Rationale |
|---------|------------|
| journal_summarization | Context retention |
| context_aggregation | Auto-gather relevant content |
| smart_queries | Natural language data access |

### Phase 4: Advanced (Future)
**Goal:** Graph-level intelligence

| Feature | Rationale |
|---------|------------|
| knowledge_gap_detection | Intelligence |
| connection_suggestions | Relationship building |
| semantic_search | (Requires vector DB - optional) |

---

## Sources

### Primary References
- **Logseq Plugin API** - https://plugins-doc.logseq.com/ - Official plugin API documentation
- **@logseq/libs** - https://logseq.github.io/plugins/ - SDK with TypeScript definitions
- **Logseq HTTP API Architecture** - https://github.com/ergut/mcp-logseq/blob/main/LOGSEQ_API_ARCHITECTURE.md - Verified API method mapping

### MCP Servers (Ecosystem Patterns)
- **ergut/mcp-logseq** (245 stars) - https://github.com/ergut/mcp-logseq - Python MCP server with DB mode support
- **eugeneyvt/logseq-mcp-server** - https://github.com/eugeneyvt/logseq-mcp-server - TypeScript MCP server
- **joelhooks/logseq-mcp-tools** - https://github.com/joelhooks/logseq-mcp-tools - AI assistant integration
- **hsiang119/logseq-mcp-server** - https://github.com/hsiang119/logseq-mcp-server - 17 tools for CRUD operations
- **wolf-jonathan/logseq-cli** - https://github.com/wolf-jonathan/logseq-cli - Unix-composable CLI

### Skills & Patterns
- **Logseq Integration Claude Code Skill** - https://mcpmarket.com/tools/skills/logseq-integration - Skill pattern for Claude integration
- **Writing to Logseq AI Skill** - https://eliteai.tools/agent-skills/writing-to-logseq-1 - Safety guidelines and append patterns

### Configuration
- **Logseq Property System** - https://deepwiki.com/logseq/logseq/3.2-property-management - Properties, schemas, types
- **DB Version Changes** - https://github.com/logseq/docs/blob/master/db-version-changes.md - DB mode vs file graphs

---

## Confidence Assessment

| Area | Confidence | Notes |
|------|------------|-------|
| Table Stakes | HIGH | Multiple MCP servers validate these operations |
| Differentiators | MEDIUM | Pattern exists; some features may require more research |
| Anti-Features | HIGH | Append-only is explicit design choice in ecosystem |
| Dependencies | HIGH | Verified by examining multiple implementations |
| API Methods | HIGH | @logseq/libs provides authoritative TypeScript definitions |

---

## Open Questions

1. **File vs DB mode:** Should Hermes support both Logseq file-based graphs and DB graphs? DB mode has better API support but file mode works without running Logseq.

2. **Concurrent access:** How to handle edits while Logseq is running? The HTTP API handles this but direct file manipulation does not.

3. **Offline operation:** While this research assumes HTTP API, logseq-cli supports file-only operations. Should offline (no Logseq running) be supported?

4. **Property schema validation:** DB graphs have property schema. How strictly should Hermes validate property types?

5. **Undo handling:** Logseq has undo/redo in the UI but not via API. Should Hermes maintain any undo capability?