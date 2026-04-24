---
name: logseq
description: Integrate with Logseq PKM - read/write journals, pages, blocks
version: 1.0.0
author: Logseq Hermes Integration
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
        required: true
---

# Logseq Integration

A Hermes skill for reading and writing to Logseq personal knowledge management (PKM) graphs.

## Features

- **Read Journal Entries** — Read daily journal files from the `journals/` directory
- **Read Pages** — Read arbitrary pages from the `pages/` directory
- **List Pages** — List all pages in the graph
- **Append to Journal** — Append new content to today's journal
- **Create Pages** — Create new page files
- **Append to Blocks** — Add new content to existing blocks

## Configuration

The skill requires `logseq.graph_path` pointing to your Logseq graph folder:

```
logseq.graph_path: ~/Documents/logseq
```

The path must contain either:
- `journals/` subdirectory (for daily journal entries)
- `pages/` subdirectory (for named pages)

## Installation

1. Install the skill: `skills install https://github.com/...`
2. Configure your graph path when prompted
3. Verify with `skills list`

## Usage

### Reading Journals

To read today's journal:
```
Read today's journal
```

To read a specific date:
```
Read journal for 2025-04-24
```

### Reading Pages

To read a page by name:
```
Read page "Project Notes"
```

### Listing Pages

To list all pages in your graph:
```
List all pages
```

### Writing (Phase 2+)

Append to today's journal:
```
Add to journal: Remember to follow up on the API integration
```

**Version History**
- 1.0.0 — Initial release (Foundation)