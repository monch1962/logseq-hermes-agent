"""Logseq tool implementations."""
import json
from datetime import datetime
from pathlib import Path


def validate_graph_path(graph_path: Path) -> tuple[bool, str]:
    """Validate Logseq graph path.
    
    Returns: (is_valid, error_message)
    """
    if not graph_path.exists():
        return False, f"Path does not exist: {graph_path}"
    
    if not graph_path.is_dir():
        return False, f"Path is not a directory: {graph_path}"
    
    # Check for journals or pages subdirectories (Logseq structure)
    journals = graph_path / "journals"
    pages = graph_path / "pages"
    
    if not journals.exists() and not pages.exists():
        return False, f"Invalid Logseq graph: missing journals/ or pages/ subdirectories in {graph_path}"
    
    return True, ""


def get_graph_path(config: dict) -> Path:
    """Get configured Logseq graph path with validation.
    
    Args:
        config: Skill configuration dict
        
    Returns:
        Validated Path to Logseq graph
        
    Raises:
        ValueError: If config is missing or path is invalid
    """
    path_str = config.get("logseq.graph_path")
    if not path_str:
        raise ValueError("logseq.graph_path configuration is required")
    
    graph_path = Path(path_str).expanduser()
    is_valid, error = validate_graph_path(graph_path)
    
    if not is_valid:
        raise ValueError(f"Configuration error: {error}")
    
    return graph_path


def logseq_read_journal(date: str = None, task_id: str = None, config: dict = None) -> str:
    """Read a journal entry.
    
    Args:
        date: Date in YYYY-MM-DD format. If None, reads today's journal.
        task_id: Optional task ID for context
        config: Skill configuration
        
    Returns:
        JSON string with success status and content/error
    """
    if config is None:
        config = {}
    
    try:
        graph_path = get_graph_path(config)
    except ValueError as e:
        return json.dumps({"success": False, "error": str(e)})
    
    # Use today's date if not specified
    if date is None:
        date = datetime.now().strftime("%Y-%m-%d")
    
    # Logseq journal files: journals/YYYYMMDD.md (no dashes per AGENTS.md)
    journal_filename = date.replace("-", "") + ".md"
    journal_path = graph_path / "journals" / journal_filename
    
    if not journal_path.exists():
        return json.dumps({
            "success": False, 
            "error": f"Journal entry not found: {date}",
            "journal_date": date,
            "journal_path": str(journal_path)
        })
    
    try:
        # Phase 1: stub - read implementation in Phase 2
        with open(journal_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        return json.dumps({
            "success": True,
            "journal_date": date,
            "content": content
        })
    except Exception as e:
        return json.dumps({"success": False, "error": f"Error reading journal: {str(e)}"})


def logseq_read_page(page_name: str, task_id: str = None, config: dict = None) -> str:
    """Read a page by name.
    
    Args:
        page_name: Name of the page to read
        task_id: Optional task ID for context
        config: Skill configuration
        
    Returns:
        JSON string with success status and content/error
    """
    if config is None:
        config = {}
    
    try:
        graph_path = get_graph_path(config)
    except ValueError as e:
        return json.dumps({"success": False, "error": str(e)})
    
    if not page_name:
        return json.dumps({"success": False, "error": "page_name is required"})
    
    # Slugify page name for filename
    slug = page_name.lower().replace(" ", "-")
    page_path = graph_path / "pages" / f"{slug}.md"
    
    if not page_path.exists():
        return json.dumps({
            "success": False,
            "error": f"Page not found: {page_name}",
            "page_name": page_name,
            "page_path": str(page_path)
        })
    
    try:
        with open(page_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        return json.dumps({
            "success": True,
            "page_name": page_name,
            "content": content
        })
    except Exception as e:
        return json.dumps({"success": False, "error": f"Error reading page: {str(e)}"})


def logseq_list_pages(task_id: str = None, config: dict = None) -> str:
    """List all pages in the graph.
    
    Args:
        task_id: Optional task ID for context
        config: Skill configuration
        
    Returns:
        JSON string with success status and page list/error
    """
    if config is None:
        config = {}
    
    try:
        graph_path = get_graph_path(config)
    except ValueError as e:
        return json.dumps({"success": False, "error": str(e)})
    
    pages_dir = graph_path / "pages"
    
    if not pages_dir.exists():
        return json.dumps({"success": True, "pages": []})
    
    try:
        pages = []
        for page_file in pages_dir.glob("*.md"):
            # Remove .md extension to get page name
            page_name = page_file.stem
            pages.append(page_name)
        
        pages.sort()
        
        return json.dumps({
            "success": True,
            "count": len(pages),
            "pages": pages
        })
    except Exception as e:
        return json.dumps({"success": False, "error": f"Error listing pages: {str(e)}"})