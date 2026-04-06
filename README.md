# plaud-pipeline

Claude Code plugin with an MCP server for [Plaud](https://www.plaud.ai/) voice recording pipeline.

Plaud is a voice recording device (Pin for personal, Note for meetings). This plugin provides MCP tools that let Claude work with your recordings: check pipeline status, browse and filter recordings, read transcripts, classify by category, and run health checks.

## What it does

Your Plaud recordings live as folders with `source.md` (transcript + metadata) files. This plugin scans that directory and exposes it as MCP tools that Claude can call natively:

| Tool | Description |
|------|-------------|
| `plaud_status` | Pipeline overview — counts by stage (synced/extracted/processed) |
| `plaud_list` | Browse recordings with filters (date, status, category) |
| `plaud_get_transcript` | Read a recording's transcript (truncated by default for context budget) |
| `plaud_classify` | Classify recordings by category + sensitivity using configurable rules |
| `plaud_health` | Integrity checks — duplicates, ghost folders |
| `plaud_quota` | Check remaining Plaud transcription quota |
| `plaud_sync` | Pull new recordings from Plaud API *(not yet implemented)* |

## Install

```bash
# Add as local marketplace
claude plugin marketplace add /path/to/plaud-pipeline

# Install the plugin
claude plugin install plaud-pipeline
```

Or from GitHub:
```bash
claude plugin marketplace add https://github.com/dkushnikov/plaud-pipeline
claude plugin install plaud-pipeline
```

## Configuration

### Required: environment variables

```bash
# Get token from web.plaud.ai → DevTools Console → localStorage.getItem('tokenstr')
export PLAUD_TOKEN="bearer eyJ..."

# Path to your recordings directory
export PLAUD_DATA_DIR="/path/to/your/plaud/recordings"
```

### Optional: plaud.yaml

Create `plaud.yaml` in your data directory (or `~/.config/plaud/plaud.yaml`) for device mapping and classification rules:

```yaml
# Map your device serial numbers to types
devices:
  "YOUR_PIN_SERIAL": pin
  "YOUR_NOTE_SERIAL": note

# Classification keywords
classification:
  work_keywords: [meeting, standup, sprint, review, planning]
  personal_keywords: [diary, reflection, journal]
  default_category_by_device:
    pin: personal-diary
    note: work-meeting
    zoom: work-meeting
```

Without a config file, built-in defaults apply (English keywords, no device mapping).

## Data format

The plugin expects a directory of recording folders:

```
$PLAUD_DATA_DIR/
  └── YYYY-MM-DD_plaud_id/
      ├── source.md      ← immutable, created by sync
      ├── extract.md     ← metadata card (optional, created by extract workflow)
      └── audio.wav      ← optional
```

`source.md` has YAML frontmatter (plaud_id, title, device, recorded date, etc.) followed by the transcript.

## Classification

Six categories, assigned by device type + keyword matching + speaker count:

| Category | Typical source |
|----------|---------------|
| `work-meeting` | Note device, work calendar match |
| `work-1on1` | "1-1" / "1on1" pattern in title |
| `personal-diary` | Solo Pin recording |
| `personal-conversation` | Multi-speaker Pin with personal keywords |
| `voice-memo` | Short recordings (< 3 min solo) |
| `interview` | "interview" in title |

Sensitivity routing: `work` → shared, `personal` → personal only, `private`/`unknown` → hold for review.

## Current limitations

- **`plaud_sync` is a stub** — sync from Plaud API not yet ported. Use existing sync scripts or the [plaud-unofficial](https://github.com/dkushnikov/plaud-unofficial) client directly.
- **`plaud_classify` is read-only** — returns proposed classifications but doesn't write to frontmatter yet. Use `dry_run=true` (or `false`, same behavior currently).
- **`plaud_quota` requires `plaud_client`** — install [plaud-unofficial](https://github.com/dkushnikov/plaud-unofficial) and ensure it's on your Python path.

## Development

```bash
# Install in dev mode
pip install -e ".[dev]"

# Run tests
pytest tests/ -v

# Run MCP server directly
python -m plaud_pipeline --transport stdio
```

## Unofficial API

This plugin uses the [Plaud unofficial API](https://github.com/dkushnikov/plaud-unofficial) — a reverse-engineered client. Plaud may change their API at any time. Token lifecycle appears to be long-lived (months), but your mileage may vary.

## License

MIT
