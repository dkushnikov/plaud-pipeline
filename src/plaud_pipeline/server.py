"""FastMCP server for Plaud pipeline operations."""

from pathlib import Path

from fastmcp import FastMCP

from plaud_pipeline.config import load_config, PlaudConfig
from plaud_pipeline.classify import resolve_device, classify_category, classify_sensitivity
from plaud_pipeline.status import scan_pipeline, fm_get

mcp = FastMCP(
    "plaud-pipeline",
    instructions="Voice recording pipeline tools for Plaud devices. "
    "Use plaud_status for pipeline overview, plaud_list to browse recordings, "
    "plaud_get_transcript to read a specific recording.",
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
def plaud_list(
    status: str = "",
    category: str = "",
    date: str = "",
    limit: int = 20,
) -> str:
    """List recordings with filters. Compact output: id + date + title + status per row.

    Args:
        status: Filter by status (synced, extracted, processed, pending-transcript).
        category: Filter by category (work-meeting, personal-diary, etc.).
        date: Filter by date prefix (e.g., "2026-01" or "2026-01-15").
        limit: Max rows to return (default 20).
    """
    result = scan_pipeline(_get_data_dir())
    recs = result.recordings

    if status:
        recs = [r for r in recs if r.status == status]
    if category:
        recs = [r for r in recs if r.category == category]
    if date:
        recs = [r for r in recs if r.date.startswith(date)]

    total_matching = len(recs)
    recs = recs[:limit]
    if not recs:
        return "No recordings found matching filters."

    lines = [f"Showing {len(recs)} recording(s):"]
    for rec in recs:
        lines.append(f"  {rec.plaud_id[:8] if rec.plaud_id else '-':8s} {rec.date or '-':12s} {rec.status:15s} {(rec.title or '-')[:45]}")

    if total_matching > limit:
        lines.append(f"  ... ({total_matching - limit} more, use limit= to see more)")
    return "\n".join(lines)


@mcp.tool()
def plaud_get_transcript(recording_id: str, max_tokens: int = 4000) -> str:
    """Get transcript for a specific recording.

    Args:
        recording_id: Plaud ID (full or first 8 chars) or folder name.
        max_tokens: Approximate max characters to return (default 4000). Set 0 for full.
    """
    data_dir = _get_data_dir()
    for folder in sorted(data_dir.iterdir()):
        if not folder.is_dir():
            continue
        source = folder / "source.md"
        if not source.exists():
            continue
        pid = fm_get(source, "plaud_id")
        if (pid and pid.startswith(recording_id)) or folder.name.startswith(recording_id):
            text = source.read_text(encoding="utf-8", errors="replace")
            if max_tokens and len(text) > max_tokens:
                return text[:max_tokens] + f"\n\n[TRUNCATED — showing {max_tokens}/{len(text)} chars. Set max_tokens=0 for full.]"
            return text

    return f"Recording not found: {recording_id}"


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


@mcp.tool()
def plaud_quota() -> str:
    """Check remaining Plaud transcription quota."""
    cfg = _get_config()
    if not cfg.token:
        return "Error: PLAUD_TOKEN not set. Cannot check quota."

    try:
        from plaud_client import PlaudClient
        client = PlaudClient(cfg.token, api_domain=cfg.api_domain)
        quota = client.get_transcription_quota()
        return f"Transcription quota: {quota}"
    except ImportError:
        return "Error: plaud_client not available. Install plaud-unofficial or add it to path."
    except Exception as e:
        return f"Error checking quota: {e}"


@mcp.tool()
def plaud_sync(no_audio: bool = True) -> str:
    """Pull new recordings from Plaud API and create source.md files.

    Args:
        no_audio: Skip audio file download (default True).
    """
    return "plaud_sync: not yet implemented. Sync logic will be ported in a future phase."
