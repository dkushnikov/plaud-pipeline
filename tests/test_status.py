"""Tests for status scanner."""

from pathlib import Path
from plaud_pipeline.status import scan_pipeline, PipelineStatus


def _make_recording(data_dir: Path, name: str, source_has_content: bool = True,
                    has_extract: bool = False, is_processed: bool = False,
                    plaud_id: str = ""):
    """Create a recording folder with source.md and optionally extract.md."""
    folder = data_dir / name
    folder.mkdir()
    pid = plaud_id or name.replace("-", "")[:32]
    source_content = f"---\nplaud_id: {pid}\ntitle: Test\n---\n"
    if source_has_content:
        source_content += "\n## Transcript\nHello world\n"
    (folder / "source.md").write_text(source_content)

    if has_extract:
        status_line = "status: processed" if is_processed else "status: extracted"
        (folder / "extract.md").write_text(f"---\n{status_line}\ntitle: Test\n---\n")


def test_empty_dir(tmp_path):
    result = scan_pipeline(tmp_path)
    assert result.total == 0


def test_single_synced(tmp_path):
    _make_recording(tmp_path, "2026-01-01_abc12345")
    result = scan_pipeline(tmp_path)
    assert result.total == 1
    assert result.synced == 1


def test_extracted(tmp_path):
    _make_recording(tmp_path, "2026-01-01_abc12345", has_extract=True)
    result = scan_pipeline(tmp_path)
    assert result.extracted == 1


def test_processed(tmp_path):
    _make_recording(tmp_path, "2026-01-01_abc12345", has_extract=True, is_processed=True)
    result = scan_pipeline(tmp_path)
    assert result.processed == 1


def test_pending_transcript(tmp_path):
    _make_recording(tmp_path, "2026-01-01_abc12345", source_has_content=False)
    result = scan_pipeline(tmp_path)
    assert result.pending_transcript == 1


def test_dedup_by_plaud_id(tmp_path):
    _make_recording(tmp_path, "2026-01-01_abc12345", plaud_id="SAME_ID")
    _make_recording(tmp_path, "2026-01-02_abc12345", plaud_id="SAME_ID")
    result = scan_pipeline(tmp_path)
    assert result.total == 1


def test_summary_format(tmp_path):
    _make_recording(tmp_path, "2026-01-01_aaa")
    _make_recording(tmp_path, "2026-01-02_bbb", has_extract=True)
    _make_recording(tmp_path, "2026-01-03_ccc", has_extract=True, is_processed=True)
    result = scan_pipeline(tmp_path)
    summary = result.summary()
    assert "Total: 3" in summary
    assert "synced" in summary
