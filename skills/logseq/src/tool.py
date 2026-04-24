"""Logseq tool implementations."""
import json
import re
from datetime import datetime
from pathlib import Path

try:
    import frontmatter
except ImportError:
    frontmatter = None


def parse_logseq_blocks(content: str) -> list[dict]:
    """Parse Logseq block hierarchy from content.
    
    Handles:
    - Regular blocks: content on lines without bullet markers
    - Block references: ((uuid)) syntax
    - Page references: [[page name]] syntax
    
    Returns list of block dicts with: id, content, children
    """
    blocks = []
    lines = content.split('\n')
    
    current_block = None
    indent_level = 0
    
    for line in lines:
        # Check for bullet/paragraph marker
        bullet_match = re.match(r'^(\s*)- (.*)$', line)
        paragraph_match = re.match(r'^(\s*)^ (.*)$', line)
        
        if bullet_match:
            indent = len(bullet_match.group(1))
            text = bullet_match.group(2).strip()
            
            if current_block:
                blocks.append(current_block)
            
            current_block = {
                "content": text,
                "indent": indent,
                "references": extract_references(text)
            }
        elif paragraph_match and not current_block:
            # First paragraph line
            text = paragraph_match.group(2).strip()
            current_block = {
                "content": text,
                "indent": 0,
                "references": extract_references(text)
            }
        elif line.strip() and current_block:
            # Continuation line
            current_block["content"] += " " + line.strip()
    
    if current_block:
        blocks.append(current_block)
    
    return blocks


def extract_references(text: str) -> dict:
    """Extract block and page references from text.
    
    Returns: {"pages": [...], "blocks": [...]}
    """
    # Page references: [[page name]]
    pages = re.findall(r'\[\[([^\]]+)\]\]', text)
    
    # Block references: ((uuid))
    blocks = re.findall(r'\(\(([a-f0-9-]+)\)\)', text)
    
    return {"pages": pages, "blocks": blocks}


def read_logseq_file(path: Path) -> tuple[dict, str]:
    """Read and parse a Logseq file with frontmatter.
    
    Returns: (properties dict, content string)
    
    Raises:
        FileNotFoundError: If file doesn't exist
    """
    if not path.exists():
        raise FileNotFoundError(str(path))
    
    if frontmatter:
        with open(path, encoding='utf-8') as f:
            doc = frontmatter.parse(f.read())
            properties = dict(doc.metadata) if doc.metadata else {}
            return properties, doc.content
    else:
        # Fallback: no frontmatter parsing
        with open(path, encoding='utf-8') as f:
            return {}, f.read()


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
            "journal_path": str(journal_path),
            "suggestion": "Check date format is YYYY-MM-DD (e.g., 2026-04-24)"
        })
    
    try:
        properties, content = read_logseq_file(journal_path)
        blocks = parse_logseq_blocks(content)
        
        return json.dumps({
            "success": True,
            "journal_date": date,
            "properties": properties,
            "content": content,
            "blocks": blocks
        })
    except FileNotFoundError:
        return json.dumps({
            "success": False,
            "error": f"Journal entry not found: {date}",
            "journal_date": date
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
    # Remove any remaining special characters for slug
    slug = re.sub(r'[^a-z0-9-]', '', slug)
    page_path = graph_path / "pages" / f"{slug}.md"
    
    if not page_path.exists():
        # Provide suggestion: list available pages
        try:
            pages_dir = graph_path / "pages"
            if pages_dir.exists():
                available = [p.stem for p in pages_dir.glob("*.md")]
                suggestion = f"Available pages: {', '.join(available[:5])}"
            else:
                suggestion = "No pages directory found"
        except Exception:
            suggestion = "Run list_pages to see available pages"
        
        return json.dumps({
            "success": False,
            "error": f"Page not found: {page_name}",
            "page_name": page_name,
            "slug": slug,
            "page_path": str(page_path),
            "suggestion": suggestion
        })
    
    try:
        properties, content = read_logseq_file(page_path)
        blocks = parse_logseq_blocks(content)
        
        return json.dumps({
            "success": True,
            "page_name": page_name,
            "slug": slug,
            "properties": properties,
            "content": content,
            "blocks": blocks
        })
    except FileNotFoundError:
        return json.dumps({
            "success": False,
            "error": f"Page not found: {page_name}",
            "page_name": page_name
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


def logseq_search_pages(query: str, task_id: str = None, config: dict = None) -> str:
    """Search pages by keyword.
    
    Args:
        query: Search query string
        task_id: Optional task ID for context
        config: Skill configuration
        
    Returns:
        JSON string with success status and matches
    """
    if config is None:
        config = {}
    
    if not query:
        return json.dumps({"success": False, "error": "query is required"})
    
    try:
        graph_path = get_graph_path(config)
    except ValueError as e:
        return json.dumps({"success": False, "error": str(e)})
    
    pages_dir = graph_path / "pages"
    
    if not pages_dir.exists():
        return json.dumps({
            "success": True,
            "query": query,
            "matches": [],
            "count": 0
        })
    
    try:
        query_lower = query.lower()
        matches = []
        
        for page_file in pages_dir.glob("*.md"):
            try:
                # Read file content (plain, no frontmatter for search)
                with open(page_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                content_lower = content.lower()
                
                if query_lower in content_lower:
                    # Find context around match
                    idx = content_lower.find(query_lower)
                    start = max(0, idx - 50)
                    end = min(len(content), idx + len(query) + 50)
                    snippet = content[start:end].strip()
                    
                    if start > 0:
                        snippet = "..." + snippet
                    if end < len(content):
                        snippet = snippet + "..."
                    
                    matches.append({
                        "page": page_file.stem,
                        "snippet": snippet
                    })
            except Exception:
                # Skip files that can't be read
                continue
        
        # Sort by page name
        matches.sort(key=lambda m: m["page"])
        
        return json.dumps({
            "success": True,
            "query": query,
            "count": len(matches),
            "matches": matches
        })
    except Exception as e:
        return json.dumps({"success": False, "error": f"Error searching pages: {str(e)}"})


def logseq_append_journal(content: str, date: str = None, task_id: str = None, config: dict = None) -> str:
    """Append content to a journal entry.
    
    Args:
        content: Content to append (required)
        date: Date in YYYY-MM-DD format. If None, uses today's date.
        task_id: Optional task ID for context
        config: Skill configuration
        
    Returns:
        JSON string with success status and output/error
    """
    if config is None:
        config = {}
    
    if not content:
        return json.dumps({"success": False, "error": "content is required"})
    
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
    
    try:
        if journal_path.exists():
            # Read existing content
            properties, existing_content = read_logseq_file(journal_path)
            
            # Append new block with 2-space indent (per D-01)
            if existing_content.strip():
                new_content = existing_content.rstrip() + "\n\n- " + content
            else:
                new_content = "- " + content
        else:
            # File doesn't exist - create with content as first block
            new_content = "- " + content
        
        # Write the updated content
        with open(journal_path, 'a', encoding='utf-8') as f:
            if journal_path.exists():
                # File exists - we're actually updating (append was requested)
                pass
            else:
                # New file - write from start
                f.write(new_content)
        
        # For existing files, we need to re-read and write
        if journal_path.exists():
            with open(journal_path, encoding='utf-8') as f:
                current = f.read()
            if current.strip():
                with open(journal_path, 'a', encoding='utf-8') as f:
                    f.write("\n\n- " + content)
            else:
                with open(journal_path, 'w', encoding='utf-8') as f:
                    f.write("- " + content)
        else:
            with open(journal_path, 'w', encoding='utf-8') as f:
                f.write("---\n\n- " + content)
        
        return json.dumps({
            "success": True,
            "journal_date": date,
            "path": str(journal_path),
            "message": f"Appended to journal: {date}"
        })
    except Exception as e:
        return json.dumps({"success": False, "error": f"Error appending to journal: {str(e)}"})


def _slugify(page_name: str) -> str:
    """Convert page name to Logseq-compatible slug.
    
    Args:
        page_name: Human-readable page name
        
    Returns:
        Slugified page name for filename
    """
    slug = page_name.lower().replace(" ", "-")
    # Remove any remaining special characters
    slug = re.sub(r'[^a-z0-9-]', '', slug)
    return slug


def logseq_create_page(page_name: str, content: str = "", task_id: str = None, config: dict = None) -> str:
    """Create a new page.
    
    Args:
        page_name: Name of the page to create (required)
        content: Optional initial content
        task_id: Optional task ID for context
        config: Skill configuration
        
    Returns:
        JSON string with success status and output/error
    """
    if config is None:
        config = {}
    
    if not page_name:
        return json.dumps({"success": False, "error": "page_name is required"})
    
    try:
        graph_path = get_graph_path(config)
    except ValueError as e:
        return json.dumps({"success": False, "error": str(e)})
    
    # Slugify page name
    slug = _slugify(page_name)
    page_path = graph_path / "pages" / f"{slug}.md"
    
    try:
        # Check if page already exists
        if page_path.exists():
            return json.dumps({
                "success": False,
                "error": f"Page already exists: {page_name}",
                "page_name": page_name,
                "slug": slug,
                "path": str(page_path)
            })
        
        # Create new page with title frontmatter (per D-02)
        with open(page_path, 'w', encoding='utf-8') as f:
            f.write(f"title:: {page_name}\n")
            if content:
                f.write(f"\n{content}")
        
        return json.dumps({
            "success": True,
            "page_name": page_name,
            "slug": slug,
            "path": str(page_path),
            "message": f"Created page: {page_name}"
        })
    except Exception as e:
        return json.dumps({"success": False, "error": f"Error creating page: {str(e)}"})


def logseq_append_block(page_name: str, content: str, task_id: str = None, config: dict = None) -> str:
    """Append a block to an existing page.
    
    Args:
        page_name: Name of the page to append to (required)
        content: Content to add as new block (required)
        task_id: Optional task ID for context
        config: Skill configuration
        
    Returns:
        JSON string with success status and output/error
    """
    if config is None:
        config = {}
    
    if not page_name:
        return json.dumps({"success": False, "error": "page_name is required"})
    
    if not content:
        return json.dumps({"success": False, "error": "content is required"})
    
    try:
        graph_path = get_graph_path(config)
    except ValueError as e:
        return json.dumps({"success": False, "error": str(e)})
    
    # Slugify page name
    slug = _slugify(page_name)
    page_path = graph_path / "pages" / f"{slug}.md"
    
    try:
        # Check if page exists
        if not page_path.exists():
            return json.dumps({
                "success": False,
                "error": f"Page not found: {page_name}",
                "page_name": page_name,
                "slug": slug,
                "path": str(page_path)
            })
        
        # Read existing content
        properties, existing_content = read_logseq_file(page_path)
        
        # Append new block with 2-space indent (per D-01)
        if existing_content.strip():
            new_content = existing_content.rstrip() + "\n\n- " + content
        else:
            new_content = "- " + content
        
        # Write updated content
        if frontmatter:
            # Use frontmatter to preserve metadata
            doc = frontmatter.Document()
            for k, v in properties.items():
                doc.metadata[k] = v
            doc.content = new_content
            with open(page_path, 'w', encoding='utf-8') as f:
                f.write(frontmatter.dumps(doc))
        else:
            with open(page_path, 'w', encoding='utf-8') as f:
                f.write(new_content)
        
        return json.dumps({
            "success": True,
            "page_name": page_name,
            "path": str(page_path),
            "content": content,
            "message": f"Appended block to: {page_name}"
        })
    except Exception as e:
        return json.dumps({"success": False, "error": f"Error appending block: {str(e)}"})


def run_scheduled(config: dict = None) -> str:
    """Handle scheduled/cron-triggered execution.
    
    Args:
        config: Skill configuration including cron settings
        
    Returns:
        JSON string with execution status, operation performed, timestamp
    """
    if config is None:
        config = {}
    
    # Get cron configuration
    cron_config = config.get("cron", {})
    schedule = cron_config.get("schedule", "")
    operation = cron_config.get("operation", "append_journal")
    output_destination = cron_config.get("output_destination", "journal")
    content = cron_config.get("content", "")
    
    # Basic schedule validation (5-field cron format)
    if schedule:
        parts = schedule.split()
        if len(parts) != 5:
            return json.dumps({
                "success": False,
                "error": f"Invalid cron schedule: expected 5 fields, got {len(parts)}",
                "schedule": schedule
            })
    
    # Route to appropriate operation
    try:
        if operation == "append_journal":
            result = logseq_append_journal(content=content, config=config)
            result_json = json.loads(result)
            if not result_json.get("success"):
                # D-04: Log error and skip (return success=false, don't raise)
                return json.dumps({
                    "success": False,
                    "operation": operation,
                    "error": result_json.get("error", "Unknown error"),
                    "timestamp": datetime.now().isoformat()
                })
            return json.dumps({
                "success": True,
                "operation": operation,
                "output": output_destination,
                "timestamp": datetime.now().isoformat()
            })
        
        elif operation == "create_page":
            result = logseq_create_page(page_name=output_destination, content=content, config=config)
            result_json = json.loads(result)
            if not result_json.get("success"):
                # D-04: Log error and skip
                return json.dumps({
                    "success": False,
                    "operation": operation,
                    "error": result_json.get("error", "Unknown error"),
                    "timestamp": datetime.now().isoformat()
                })
            return json.dumps({
                "success": True,
                "operation": operation,
                "output": output_destination,
                "timestamp": datetime.now().isoformat()
            })
        
        elif operation == "append_block":
            result = logseq_append_block(page_name=output_destination, content=content, config=config)
            result_json = json.loads(result)
            if not result_json.get("success"):
                # D-04: Log error and skip
                return json.dumps({
                    "success": False,
                    "operation": operation,
                    "error": result_json.get("error", "Unknown error"),
                    "timestamp": datetime.now().isoformat()
                })
            return json.dumps({
                "success": True,
                "operation": operation,
                "output": output_destination,
                "timestamp": datetime.now().isoformat()
            })
        
        else:
            # Invalid operation - D-04: log and skip
            return json.dumps({
                "success": False,
                "error": f"Invalid operation: {operation}",
                "timestamp": datetime.now().isoformat()
            })
    
    except Exception as e:
        # D-04: Log error and skip (return success=false, don't raise)
        return json.dumps({
            "success": False,
            "error": f"Scheduled execution failed: {str(e)}",
            "timestamp": datetime.now().isoformat()
        })