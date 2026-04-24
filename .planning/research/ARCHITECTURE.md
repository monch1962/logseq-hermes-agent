# Architecture: Hermes Agent Logseq Integration Skill

**Domain:** AI Agent Skill Integration  
**Researched:** 2026-04-24  
**Confidence:** MEDIUM-HIGH

## IMPORTANT: Two Architecture Options

This file documents the **HTTP API approach** (via Logseq's localhost:12315 API).

For this project, **use the file-based approach** documented in STACK.md instead:
- Reads/writes markdown files directly using Hermes built-in `read_file`/`write_file` tools
- Simpler setup (no API token needed)
- Aligns with user's "append-only writes" requirement

---

## Executive Summary

This document outlines the architecture for a Hermes Agent skill that integrates with Logseq. The skill will enable the Hermes AI agent to read from and write to Logseq's markdown-based knowledge base. The recommended approach is a **Hermes Plugin** that ships with a bundled **Skill** + **Python helper scripts**, using Logseq's HTTP API for communication.

---

## System Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                        Hermes Agent                              │
│  ┌─────────────┐    ┌─────────────┐    ┌─────────────────────┐ │
│  │ AIAgent     │───▶│ Tool       │───▶│ Logseq Plugin       │ │
│  │ (LLM Loop)  │    │ Registry   │    │ (tools.py)         │ │
│  └─────────────┘    └─────────────┘    └──────────┬──────────┘ │
│         ▲                                          │            │
│         │                                          ▼            │
│  ┌─────────────┐                        ┌─────────────────────┐ │
│  │ Skill       │                        │ Logseq HTTP API     │ │
│  │ (SKILL.md)  │                        │ (localhost:12315)   │ │
│  └─────────────┘                        └──────────┬──────────┘ │
│         │                                          │            │
│  ┌──────────���──┐                                   ▼            │
│  │ Scripts     │                        ┌─────────────────────┐ │
│  │ (Python)    │                        │ Logseq App         │ │
│  └─────────────┘                        │ (File-based DB)     │ │
└─────────────────────────────────────────┴─────────────────────┘ │
```

---

## Component Boundaries

### 1. Hermes Plugin (`hermes-logseq/`)

The primary extension mechanism. Lives in `~/.hermes/plugins/hermes-logseq/`.

| File | Responsibility |
|------|----------------|
| `plugin.yaml` | Manifest declaring tools, hooks, bundled skills |
| `__init__.py` | Registration: wires schemas → handlers, registers hooks |
| `schemas.py` | Tool schemas (what the LLM sees) |
| `tools.py` | Tool handlers (actual execution) |

### 2. Bundled Skill (`skills/productivity/logseq/`)

Instructions the agent reads when using the skill.

| File | Purpose |
|------|---------|
| `SKILL.md` | Main instructions, when to use, example workflows |
| `scripts/logseq_client.py` | Reusable API client |
| `scripts/read_journal.py` | Read daily journal entries |
| `scripts/write_page.py` | Write content to pages |

### 3. Logseq HTTP API (External)

Logseq's built-in JSON-RPC API running on `localhost:12315`.

| Component | Details |
|-----------|---------|
| Protocol | JSON-RPC over HTTP POST |
| Auth | Bearer token in `Authorization` header |
| Default URL | `http://localhost:12315` |
| Methods | `logseq.Editor.*`, `logseq.App.*` |

---

## Data Flow

### Read Flow (Agent reads from Logseq)

```
1. User/Agent invokes: "Read today's journal"
         │
         ▼
2. Hermes dispatches to logseq_get_page tool
         │
         ▼
3. Plugin tool handler (tools.py) calls Logseq HTTP API
   POST http://localhost:12315/api
   {
     "method": "logseq.Editor.getPageBlocksTree",
     "args": ["2026-04-24"]
   }
         │
         ▼
4. Logseq returns hierarchical block structure
   [
     {
       "uuid": "...",
       "content": "- Morning thoughts",
       "children": [...]
     }
   ]
         │
         ▼
5. Plugin transforms to markdown, returns to Hermes
         │
         ▼
6. Hermes displays to user
```

### Write Flow (Agent writes to Logseq)

```
1. Agent decides: "Save meeting notes to [[Meetings/Project Alpha]]"
         │
         ▼
2. Hermes dispatches to logseq_create_block tool
         │
         ▼
3. Plugin handler calls API:
   POST /api
   {
     "method": "logseq.Editor.appendBlockInPage",
     "args": ["Meetings/Project Alpha", "## Discussion Points\n- Topic 1"]
   }
         │
         ▼
4. Logseq writes to:
   ${GRAPH_ROOT}/pages/meetings/project_alpha.md
         │
         ▼
5. Plugin returns success confirmation
         │
         ▼
6. Hermes confirms to user
```

---

## Directory Structure

### Hermes Plugin (Recommended Location)

```
~/.hermes/plugins/hermes-logseq/
├── plugin.yaml          # Plugin manifest
├── __init__.py          # Registration
├── schemas.py           # Tool schemas
├── tools.py             # Tool handlers
├── scripts/
│   ├── __init__.py
│   ├── client.py        # Logseq HTTP API client
│   ├── read_journal.py  # Journal reading helper
│   └── write_page.py    # Page writing helper
└── skills/
    └── logseq/
        └── SKILL.md     # Bundled skill instructions
```

### Logseq Graph (User's Data)

```
${LOGSEQ_GRAPH_ROOT}/           # User's configured Logseq directory
├── journals/                   # Daily journal entries
│   ├── 2026_04_24.md           # Today's journal
│   ├── 2026_04_23.md           # Yesterday
│   └── ...
├── pages/                       # All created pages (flat, no subdirs)
│   ├── project_alpha.md
│   ├── meetings.md
│   ├── tasks.md
│   └── ...
├── assets/                      # Images, attachments
├── config.edn                   # Logseq configuration
└── logseq.bak/                  # Backup directory
```

---

## Key Integration Points

### Tool Schemas (schemas.py)

```python
LOGSEQ_GET_PAGE = {
    "name": "logseq_get_page",
    "description": "Get the content of a Logseq page including all blocks.",
    "parameters": {
        "type": "object",
        "properties": {
            "page_name": {
                "type": "string",
                "description": "The name of the page (e.g., 'Project Alpha' or '2026-04-24' for journals)"
            },
            "include_children": {
                "type": "boolean",
                "default": True,
                "description": "Include nested blocks"
            }
        },
        "required": ["page_name"]
    }
}

LOGSEQ_CREATE_BLOCK = {
    "name": "logseq_create_block",
    "description": "Add a content block to an existing Logseq page.",
    "parameters": {
        "type": "object",
        "properties": {
            "page_name": {
                "type": "string",
                "description": "Target page name"
            },
            "content": {
                "type": "string",
                "description": "Content to add (markdown supported)"
            },
            "as_child_of": {
                "type": "string",
                "description": "Optional parent block UUID to insert as child"
            }
        },
        "required": ["page_name", "content"]
    }
}

LOGSEQ_LIST_PAGES = {
    "name": "logseq_list_pages",
    "description": "List all pages in the Logseq graph.",
    "parameters": {
        "type": "object",
        "properties": {
            "limit": {
                "type": "integer",
                "default": 100,
                "description": "Maximum pages to return"
            }
        }
    }
}
```

### Tool Handlers (tools.py)

```python
import requests
import os
from .schemas import LOGSEQ_GET_PAGE, LOGSEQ_CREATE_BLOCK, LOGSEQ_LIST_PAGES

LOGSEQ_API_URL = os.getenv("LOGSEQ_API_URL", "http://localhost:12315")
LOGSEQ_API_TOKEN = os.getenv("LOGSEQ_API_TOKEN", "")

def _api_call(method: str, args: list) -> dict:
    """Make authenticated JSON-RPC call to Logseq API."""
    headers = {
        "Authorization": f"Bearer {LOGSEQ_API_TOKEN}",
        "Content-Type": "application/json"
    }
    response = requests.post(
        f"{LOGSEQ_API_URL}/api",
        json={"method": method, "args": args},
        headers=headers,
        timeout=30
    )
    response.raise_for_status()
    return response.json()

def logseq_get_page(page_name: str, include_children: bool = True) -> str:
    """Fetch page content as markdown."""
    result = _api_call("logseq.Editor.getPageBlocksTree", [page_name])
    # Transform block tree to markdown...
    return markdown_content

def logseq_create_block(page_name: str, content: str, as_child_of: str = None) -> str:
    """Add content to a page."""
    result = _api_call("logseq.Editor.appendBlockInPage", [page_name, content])
    return f"Added to {page_name}"
```

### Registration (\_\_init\_\_.py)

```python
from pathlib import Path

def register(ctx):
    """Wire schemas to handlers and register bundled skill."""
    from . import schemas, tools
    
    ctx.register_tool(
        name="logseq_get_page",
        toolset="logseq",
        schema=schemas.LOGSEQ_GET_PAGE,
        handler=tools.logseq_get_page
    )
    ctx.register_tool(
        name="logseq_create_block",
        toolset="logseq",
        schema=schemas.LOGSEQ_CREATE_BLOCK,
        handler=tools.logseq_create_block
    )
    ctx.register_tool(
        name="logseq_list_pages",
        toolset="logseq",
        schema=schemas.LOGSEQ_LIST_PAGES,
        handler=tools.logseq_list_pages
    )
    
    # Register bundled skill
    skills_dir = Path(__file__).parent / "skills"
    for child in sorted(skills_dir.iterdir()):
        skill_md = child / "SKILL.md"
        if child.is_dir() and skill_md.exists():
            ctx.register_skill(child.name, skill_md)
```

---

## Build Order (Dependencies)

```
Phase 1: Foundation (No external deps)
├── Create plugin structure (plugin.yaml, __init__.py, schemas.py, tools.py)
├── Basic API client (tools.py _api_call function)
└── Minimal tool registration (single read_page tool)

Phase 2: Core Read Operations
├── Implement logseq_get_page (read page + blocks tree)
├── Implement logseq_list_pages (enumerate all pages)
├── Implement journal detection (auto-detect "YYYY_MM_DD" format)
└── SKILL.md: Basic usage instructions

Phase 3: Write Operations
├── Implement logseq_create_page (create new pages)
├── Implement logseq_create_block (append blocks)
├── Implement logseq_insert_block (insert relative to parent)
└── SKILL.md: Write workflows

Phase 4: Advanced Operations
├── Journal date utilities (today, yesterday, date math)
├── Search across pages (getAllPages + client-side filter)
├── Block-level operations (update, delete, move)
└── SKILL.md: Advanced patterns

Phase 5: Polish & Testing
├── Error handling improvements
├── Configuration validation (check API token, connectivity)
├── Lifecycle hooks (track tool usage)
├── Documentation & examples
└── Integration testing with live Logseq
```

### Dependency Graph

```
SKILL.md
   │
   ├──► scripts/client.py (shared API layer)
   │        │
   │        └──► tools.py (tool handlers)
   │                 │
   │                 └──► schemas.py (tool definitions)
   │                          │
   │                          └──► __init__.py (registration)
   │                                   │
   │                                   └──► plugin.yaml (manifest)
   │
   └──► requires: Logseq HTTP API running
            │
            └──► requires: User configured LOGSEQ_API_TOKEN
```

---

## Configuration Requirements

### Environment Variables

| Variable | Required | Default | Purpose |
|----------|----------|---------|---------|
| `LOGSEQ_API_URL` | No | `http://localhost:12315` | Logseq API endpoint |
| `LOGSEQ_API_TOKEN` | Yes | (none) | Authentication token |
| `LOGSEQ_GRAPH_PATH` | No | (auto-detect) | Path to Logseq graph root |

### Logseq Prerequisites (User Must Do)

1. Enable "Developer mode" in Logseq settings
2. Enable "HTTP APIs server" in Settings → Features
3. Generate API token via API panel
4. Start the API server (click 🔌 button)

---

## Anti-Patterns to Avoid

### ❌ Direct File Access
**Don't** read/write Logseq markdown files directly.

**Why:** Would bypass Logseq's indexing, break backlinks, corrupt graph integrity.

**Instead:** Use the HTTP API exclusively.

### ❌ Blocking Operations in Handler
**Don't** perform expensive operations synchronously.

**Why:** Blocks the agent's main loop, causes timeouts.

**Instead:** Return quickly, let scripts handle heavy lifting.

### ❌ Hardcoded Paths
**Don't** assume fixed paths like `/home/user/logseq`.

**Why:** Users configure their own graph location.

**Instead:** Query `logseq.App.getCurrentGraph` for graph path.

### ❌ Complex Parsing in Schema
**Don't** put complex parsing/transform logic in schemas.

**Why:** Schemas are just descriptions for the LLM.

**Instead:** Keep parsing in tools.py, schemas only describe inputs/outputs.

---

## Scalability Considerations

| Users | Approach |
|-------|----------|
| Single user, local | Default HTTP API (localhost) |
| Multiple users | Would need remote API + network exposure |
| 100+ pages | Pagination, caching of frequently accessed pages |
| Large journals | Stream/block pagination from API |

---

## Sources

- **Hermes Architecture:** https://hermes-agent.nousresearch.com/docs/developer-guide/architecture
- **Hermes Plugin System:** https://hermes-agent.nousresearch.com/docs/guides/build-a-hermes-plugin/
- **Hermes Adding Tools:** https://hermes-agent.nousresearch.com/docs/developer-guide/adding-tools
- **Hermes Creating Skills:** https://hermes-agent.nousresearch.com/docs/developer-guide/creating-skills
- **Logseq Directory Structure:** https://itsfoss.com/logseq-journals-contents (2025)
- **Logseq API Architecture:** https://github.com/ergut/mcp-logseq/blob/main/LOGSEQ_API_ARCHITECTURE.md
- **Logseq MCP Server:** https://github.com/ergut/mcp-logseq (reference implementation)
- **Logseq Plugin API:** https://plugins-doc.logseq.com/