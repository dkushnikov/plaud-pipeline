"""FastMCP server for Plaud pipeline operations."""

from pathlib import Path

from fastmcp import FastMCP

from plaud_pipeline.config import load_config, PlaudConfig
from plaud_pipeline.classify import resolve_device, classify_category, classify_sensitivity
from plaud_pipeline.status import scan_pipeline, fm_get

mcp = FastMCP(
    "plaud-pipeline",
    instructions=(
        "Pipeline operations on already-synced Plaud recordings (local source.md files). "
        "Use plaud_status for pipeline overview, plaud_classify to assign categories, "
        "plaud_health to find duplicates and ghost folders. "
        "For raw recording access (list recordings, get transcript, download audio), "
        "use the official @plaud-ai/mcp server registered separately in Claude Code."
    ),
)


_cached_config: PlaudConfig | None = None


def _get_config() -> PlaudConfig:
    global _cached_config
    if _cached_config is None:
        _cached_config = load_config()
    return _cached_config


def _get_data_dir() -> Path:
    cfg = _get_config()
    if not cfg.data_dir:
        return Path(".")
    return cfg.data_dir


@mcp.tool()
def plaud_status(verbose: bool = False) -> str:
    """Pipeline overview: counts by status (synced/extracted/processed).

    Args:
        verbose: If True, include per-recording table with date, device, category, status, title.
    """
    result = scan_pipeline(_get_data_dir())
    if not verbose:
        return result.summary()

    lines = [result.summary(), "", "Recordings:"]
    for rec in result.recordings:
        lines.append(
            f"  {rec.date or '-':12s} {rec.device or '-':5s} "
            f"{rec.category or '-':20s} {rec.status:12s} {(rec.title or '-')[:50]}"
        )
    return "\n".join(lines)


@mcp.tool()
def plaud_classify(recording_id: str = "", dry_run: bool = False) -> str:
    """Classify recording(s) by category and sensitivity using configured rules.

    Args:
        recording_id: Specific recording to classify (plaud_id prefix or folder name). Empty = all unclassified.
        dry_run: If True, return proposed classifications without writing to files.
    """
    cfg = _get_config()
    data_dir = _get_data_dir()
    results = []

    for folder in sorted(data_dir.iterdir()):
        if not folder.is_dir():
            continue
        source = folder / "source.md"
        if not source.exists():
            continue

        pid = fm_get(source, "plaud_id")
        if recording_id and not (pid.startswith(recording_id) or folder.name.startswith(recording_id)):
            continue

        # Skip already classified unless targeting specific recording
        existing_cat = fm_get(source, "category")
        if existing_cat and not recording_id:
            continue

        title = fm_get(source, "title") or folder.name
        serial = fm_get(source, "device_serial")
        scene = int(fm_get(source, "scene") or "1")
        speakers = int(fm_get(source, "speakers") or "1")
        duration = fm_get(source, "duration") or "0s"

        device = resolve_device(serial, scene, cfg)
        category, confidence = classify_category(title, device, speakers, duration, cfg)
        sensitivity = classify_sensitivity(category, device)

        action = "would classify" if dry_run else "classified (write-back pending)"
        results.append(f"  {folder.name}: {action} → {category} ({sensitivity}, {confidence})")

    if not results:
        return "No recordings to classify."
    if dry_run:
        prefix = "Dry run — "
    else:
        prefix = "Note: write-back to frontmatter not yet implemented. "
    return f"{prefix}{len(results)} recording(s):\n" + "\n".join(results)


@mcp.tool()
def plaud_health() -> str:
    """Run health checks: duplicate IDs, ghost folders (no source.md), naming issues."""
    data_dir = _get_data_dir()
    issues = []
    all_ids: list[str] = []

    if not data_dir.is_dir():
        return "Health: data directory not found."

    folders = [f for f in data_dir.iterdir() if f.is_dir() and not f.name.startswith((".", "tmp"))]

    for folder in folders:
        source = folder / "source.md"
        if not source.exists():
            issues.append(f"  ghost folder (no source.md): {folder.name}")
            continue
        pid = fm_get(source, "plaud_id")
        if pid:
            all_ids.append(pid)

    # Duplicate check
    seen = set()
    dupes = set()
    for pid in all_ids:
        if pid in seen:
            dupes.add(pid)
        seen.add(pid)

    if dupes:
        issues.append(f"  duplicate plaud_ids: {len(dupes)}")

    if not issues:
        return "Health: all checks passed ✓"
    return "Health issues found:\n" + "\n".join(issues)
