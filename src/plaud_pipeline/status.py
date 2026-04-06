"""Status scanner — port of plaud-status.sh to Python.

Scans recording folders, reads source.md/extract.md frontmatter,
derives pipeline status. Deduplicates by plaud_id.
"""

import re
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class RecordingInfo:
    """Metadata for a single recording."""

    folder: str = ""
    plaud_id: str = ""
    date: str = ""
    title: str = ""
    device: str = ""
    category: str = ""
    sensitivity: str = ""
    status: str = ""  # pending-transcript, synced, extracted, processed


@dataclass
class PipelineStatus:
    """Aggregated pipeline status."""

    total: int = 0
    pending_transcript: int = 0
    synced: int = 0
    extracted: int = 0
    processed: int = 0
    recordings: list[RecordingInfo] = field(default_factory=list)

    def summary(self) -> str:
        lines = [f"Total: {self.total}"]
        if self.pending_transcript:
            lines.append(f"  pending:   {self.pending_transcript} (no transcript yet)")
        lines.append(f"  synced:    {self.synced}")
        lines.append(f"  extracted: {self.extracted}")
        lines.append(f"  processed: {self.processed}")
        return "\n".join(lines)


def fm_get(path: Path, key: str) -> str:
    """Extract a frontmatter field value from a markdown file."""
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
        if not lines or lines[0].strip() != "---":
            return ""
        for line in lines[1:]:
            if line.strip() == "---":
                break
            if line.startswith(f"{key}:"):
                val = line[len(key) + 1:].strip()
                return val.strip('"').strip("'")
    except (OSError, UnicodeDecodeError):
        pass
    return ""


def scan_pipeline(data_dir: Path) -> PipelineStatus:
    """Scan a Plaud data directory and return pipeline status."""
    result = PipelineStatus()
    seen_ids: set[str] = set()

    if not data_dir.is_dir():
        return result

    folders = sorted(
        [f for f in data_dir.iterdir() if f.is_dir() and not f.name.startswith((".", "tmp"))],
    )

    for folder in folders:
        source = folder / "source.md"
        if not source.exists():
            continue

        plaud_id = fm_get(source, "plaud_id")
        if plaud_id and plaud_id in seen_ids:
            continue
        if plaud_id:
            seen_ids.add(plaud_id)

        rec = RecordingInfo(
            folder=folder.name,
            plaud_id=plaud_id,
            date=fm_get(source, "recorded"),
            title=fm_get(source, "title"),
            device=fm_get(source, "device"),
            category=fm_get(source, "category"),
            sensitivity=fm_get(source, "sensitivity"),
        )

        extract = folder / "extract.md"
        if not extract.exists():
            source_text = source.read_text(encoding="utf-8", errors="replace")
            if re.search(r"^## ", source_text, re.MULTILINE):
                rec.status = "synced"
                result.synced += 1
            else:
                rec.status = "pending-transcript"
                result.pending_transcript += 1
        elif "status: processed" in extract.read_text(encoding="utf-8", errors="replace"):
            rec.status = "processed"
            result.processed += 1
        else:
            rec.status = "extracted"
            result.extracted += 1

        result.total += 1
        result.recordings.append(rec)

    return result
