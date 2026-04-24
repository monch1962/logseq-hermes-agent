# Logseq Hermes Integration

A Hermes Agent skill enabling reading from and writing to Logseq personal knowledge management graphs.

## What This Is

This skill connects Hermes Agent with Logseq, allowing:
- **Read** journal entries and pages
- **Write** append to journals, create pages, add blocks
- **Automate** via Hermes cron scheduler

## Quick Install

```bash
skills install path/to/logseq-hermes-agent/skills/logseq
```

Configure your Logseq graph path when prompted.

## Features

### Read Operations
- Read daily journal entries (`journals/YYYYMMDD.md`)
- Read specific pages
- List all pages in graph
- Full-text search

### Write Operations
- Append to journal
- Create new pages
- Append blocks to existing pages

### Automation
- Cron-triggered execution
- Configurable operations
- Graceful error handling

## Documentation

- **Skill docs**: `skills/logseq/SKILL.md` — Full usage guide
- **Project roadmap**: `.planning/ROADMAP.md`

## Requirements Met

| Requirement | Status |
|-------------|--------|
| Read journals | ✓ |
| Read pages | ✓ |
| List pages | ✓ |
| Search | ✓ |
| Append journal | ✓ |
| Create pages | ✓ |
| Append blocks | ✓ |
| Cron automation | ✓ |

## Project Status

- **Phase 1**: Foundation ✓
- **Phase 2**: Read Operations ✓
- **Phase 3**: Write Operations ✓
- **Phase 4**: Automation ✓

## License

MIT