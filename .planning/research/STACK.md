# Technology Stack: Hermes Agent Logseq Skill

**Project:** Logseq Hermes Agent Skill
**Researched:** 2025-04-24
**Confidence:** MEDIUM-HIGH

## Executive Summary

Two integration approaches exist:

1. **File-Based (Primary for Hermes Skill)** — Read/write markdown files directly using Hermes's built-in `read_file` and `write_file` tools. Simpler setup, no API token required. Uses `python-frontmatter` for parsing.

2. **HTTP API (MCP-style)** — Uses Logseq's HTTP API (localhost:12315). Already covered by existing MCP servers. Composable if HTTP is needed.

**This research focuses on file-based** per the user's "append-only writes" requirement. See FEATURES.md for HTTP API details.

## Recommended Stack

### Core Integration (File-Based Approach)

| Technology | Version | Purpose | Why |
|------------|---------|---------|-----|
| **python-frontmatter** | >=1.1.0 | Parse/write Logseq properties (YAML frontmatter) | Mature (7+ years), supports YAML/TOML handlers, returns structured (metadata, content) tuple. Active maintenance. |
| **PyYAML** | >=6.0 | Underlying YAML parsing for frontmatter | Dep of python-frontmatter. Required for safe YAML loading. |
| **pathlib** | stdlib | File path handling | stdlib, works with Path objects for journals/pages directories |

### Why NOT Use HTTP API-Based Integration

The existing MCP servers (ergut/mcp-logseq, apw124/logseq-mcp, etc.) use Logseq's HTTP API. However:

1. **Hermes skills are file-based** — They use the `read_file` and `write_file` tools that already exist in Hermes. The skill should work with markdown files directly.
2. **HTTP requires API token setup** — This adds friction for users. File-based integration just needs a path configuration.
3. **Append-only is simpler** — Logseq reads files on reload. We don't need to query state via API.
4. **MCP servers exist** — If HTTP is needed later, users can compose with existing MCP.

**Exception:** Use HTTP API only if:
- User already has MCP server configured
- Need to read Logquery tables or complex queries
- DB-mode graph (requires API)

### Alternative Libraries Considered

| Library | Status | Why Not |
|---------|--------|---------|
| **markdown** (python-markdown) | Active | Only transforms markdown to HTML. No frontmatter support. Use for block content processing if needed. |
| **pymd-frontmatter** | Low activity | Built on python-markdown, less flexible than standalone python-frontmatter |
| **Frontmatter** (jonbeebe) | Low activity | Simpler API but fewer features than python-frontmatter |
| **toml** | Deprecated | Use python-frontmatter's built-in TOML handler instead |

### HTTP API Dependencies (If Needed Later)

These are well-established and documented in the MCP servers:

| Package | Version | Purpose |
|---------|---------|---------|
| **requests** | >=2.32.3 | HTTP calls to Logseq API |
| **mcp** | >=1.1.0 | If creating MCP server (not needed for skill) |
| **python-dotenv** | >=1.0.1 | API token management |

## Logseq File Format

### Journal Files
- Location: `{graph}/journals/YYYY-MM-DD.md`
- Properties at top (Logseq format, NOT YAML):
```markdown
title:: Daily Note
date:: 2025-04-24
public:: false
tags:: [[journal]]

- 9:00 AM :: [[Morning routine]]
  - [ ] Task 1
  - [x] Task 2
```

### Page Files
- Location: `{graph}/pages/{slug}.md`
- Format: Same as journals, with arbitrary properties

### Key Logseq Properties (Built-in)
- `title::` — Page title
- `date::` — Journal date
- `tags::` — Tag list `[[tag1]], [[tag2]]`
- `alias::` — Page aliases
- `ls-type::` — Block type (bullet, ordered, checkbox, etc.)
- `collapsed::` — Whether block is collapsed
- `background-color::` — Block background color
- Custom properties via `:property/type` schema

### Links
- Page links: `[[Page Name]]`
- Tags: `[[#tag]]` or `#tag` inline
- Block refs: `((block-uuid))`

## Hermes Skill Architecture

### Skill Structure
```
logseq-skill/
├── SKILL.md              # Required: skill metadata + instructions
├── requirements.txt      # Optional: Python deps (pip format)
├── config.schema.yaml  # Optional: config validation
└── src/              # Optional: Python code
    ├── __init__.py
    ├── tool.py        # Tool implementations
    └── ...
```

### SKILL.md Frontmatter (Standard)
```markdown
---
name: logseq
description: Integrate with Logseq PKM - read/write journals, pages, blocks
version: 1.0.0
author: [Your Name]
license: MIT
platforms: [macos, linux]
metadata:
  hermes:
    tags: [knowledge-management, productivity, logseq]
    config:
      - key: logseq.graph_path
        description: "Path to your Logseq graph folder"
        prompt: "Enter the path to your Logseq graph:"
        default: "~/Documents/logseq"
---
# Logseq Integration

[Instructions...]
```

### Tool Registration Pattern
Hermes auto-discovers tools via `registry.register()`:
```python
from tools.registry import registry

def my_tool(param: str, task_id: str = None) -> str:
    return json.dumps({"success": True, "data": "..."})

registry.register(
    name="my_tool",
    toolset="logseq",
    schema={"name": "my_tool", "description": "...", "parameters": {...}},
    handler=lambda args, **kw: my_tool(param=args.get("param"), task_id=kw.get("task_id")),
)
```

## Implementation Recommendations

### 1. Frontmatter Handling
```python
import frontmatter
from pathlib import Path

def read_logseq_file(path: Path) -> tuple[dict, str]:
    """Returns (properties, content)"""
    with open(path, encoding='utf-8') as f:
        return frontmatter.parse(f.read())

def write_logseq_file(path: Path, properties: dict, content: str):
    """Writes properties + content"""
    post = frontmatter.Post(content, **properties)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(frontmatter.dumps(post))
```

### 2. Block Parsing
Logseq uses markdown with special syntax. For full block parsing:
- Consider **python-markdown** for content transformation
- Simple regex for block outlines: `^- (\d+:\d+)?\s*(::)?\s*(.+)` or `^\s*-\s+`
- UUID extraction: `\*\^\d+` patterns

### 3. Path Configuration
```python
from pathlib import Path
from hermes_constants import get_hermes_home

# In skill config handler
graph_path = config.get("logseq.graph_path", "~/Documents/logseq")
graph_path = Path(graph_path).expanduser()
journals = graph_path / "journals"
pages = graph_path / "pages"
```

## Sources

### Primary Sources
- **Hermes AGENTS.md**: `https://github.com/NousResearch/hermes-agent/blob/main/AGENTS.md` — Skill creation guide, tool registration patterns
- **Hermes skills_tool.py**: `https://github.com/NousResearch/hermes-agent/blob/main/tools/skills_tool.py` — Skill loading, SKILL.md parsing
- **python-frontmatter PyPI**: `https://pypi.org/project/python-frontmatter/` — Frontmatter parsing library
- **mcp-logseq**: `https://github.com/ergut/mcp-logseq` — Logseq Python integration patterns

### Reference
- **Logseq Properties**: `https://docs.logseq.com/#/page/64146616-a9ab-4fed-bdea-52438cce9aba` — Property system documentation
- **Logseq Property Types**: `https://deepwiki.com/logseq/logseq/3.2-property-management` — Property type system

## Confidence Assessment

| Area | Level | Reason |
|------|-------|--------|
| Hermes skill structure | HIGH | Documented in official Hermes AGENTS.md |
| python-frontmatter | HIGH | Stable library, well-documented |
| Logseq format | MEDIUM | Multiple sources, some format variations |
| Tool patterns | HIGH | Standard Hermes registry pattern |
| Block parsing | LOW | May need custom implementation |

## Gaps for Phase Research

- **Block parsing:** Full Logseq block parsing (outlines, indentation, collapse) may need custom implementation
- **Query tables:** Complex queries require Logseq query syntax or HTTP API
- **Bidirectional sync:** If user needs real-time updates, consider composing with MCP server