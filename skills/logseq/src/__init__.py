"""Logseq skill entry point."""
import json
from pathlib import Path

# Import tools
from .tool import logseq_read_journal, logseq_read_page, logseq_list_pages, logseq_search_pages

# Global registry reference - will be set by Hermes when skill loads
_registry = None


def register_skill(registry, ctx):
    """Register skill and tools with Hermes.
    
    Args:
        registry: Hermes tool registry instance
        ctx: Skill context with config and metadata
    """
    global _registry
    _registry = registry
    
    # Register tools
    registry.register(
        name="logseq_read_journal",
        toolset="logseq",
        schema={
            "name": "logseq_read_journal",
            "description": "Read a Logseq journal entry by date",
            "parameters": {
                "date": {"type": "string", "description": "Date in YYYY-MM-DD format"},
                "task_id": {"type": "string", "description": "Optional task ID for context"}
            }
        },
        handler=lambda args, **kw: logseq_read_journal(
            date=args.get("date"),
            task_id=args.get("task_id"),
            config=ctx.get("config", {})
        )
    )
    
    registry.register(
        name="logseq_read_page",
        toolset="logseq",
        schema={
            "name": "logseq_read_page",
            "description": "Read a Logseq page by name",
            "parameters": {
                "page_name": {"type": "string", "description": "Name of the page"},
                "task_id": {"type": "string", "description": "Optional task ID for context"}
            }
        },
        handler=lambda args, **kw: logseq_read_page(
            page_name=args.get("page_name"),
            task_id=args.get("task_id"),
            config=ctx.get("config", {})
        )
    )
    
    registry.register(
        name="logseq_list_pages",
        toolset="logseq",
        schema={
            "name": "logseq_list_pages",
            "description": "List all pages in the graph",
            "parameters": {
                "task_id": {"type": "string", "description": "Optional task ID for context"}
            }
        },
        handler=lambda args, **kw: logseq_list_pages(
            task_id=args.get("task_id"),
            config=ctx.get("config", {})
        )
    )
    
    registry.register(
        name="logseq_search_pages",
        toolset="logseq",
        schema={
            "name": "logseq_search_pages",
            "description": "Search pages by keyword",
            "parameters": {
                "query": {"type": "string", "description": "Search query"},
                "task_id": {"type": "string", "description": "Optional task ID for context"}
            }
        },
        handler=lambda args, **kw: logseq_search_pages(
            query=args.get("query"),
            task_id=args.get("task_id"),
            config=ctx.get("config", {})
        )
    )
    
    # Register skill metadata
    ctx.register_skill("logseq", {
        "description": "Integrate with Logseq PKM - read/write journals, pages, blocks",
        "version": "1.0.0"
    })


# For backwards compatibility
def register(registry, ctx):
    """Legacy registration function."""
    return register_skill(registry, ctx)