# plaud-pipeline

> **Unofficial.** This project is not affiliated with, endorsed by, or connected to [Plaud](https://www.plaud.ai/) in any way. It uses a reverse-engineered API that may break at any time. This tool accesses your own data using your own authentication credentials and does not bypass any security measures. By using it, you accept responsibility for compliance with Plaud's terms of service. Use at your own risk.

Claude Code plugin with an MCP server for Plaud voice recording pipeline.

Plaud is a voice recording device (Pin for personal, Note for meetings). This plugin provides MCP tools that let Claude work with your recordings: check pipeline status, browse and filter recordings, read transcripts, classify by category, and run health checks.

## Quick start

### Prerequisites

- [Claude Code](https://claude.ai/code) installed
- A Plaud account with recordings at [web.plaud.ai](https://web.plaud.ai)
- Python 3.10+

### 1. Install the plugin

```bash
claude plugin marketplace add https://github.com/dkushnikov/plaud-pipeline
claude plugin install plaud-pipeline
```

### 2. Get your Plaud token

1. Open [web.plaud.ai](https://web.plaud.ai) in Chrome and log in
2. Open DevTools (F12) → Console tab
3. Run: `localStorage.getItem('tokenstr')`
4. Copy the result (it starts with `bearer eyJ...`)

### 3. Set up your recordings directory

You need a local directory with your Plaud recordings as `source.md` files. Two options:

**Option A — Sync with plaud-unofficial (recommended):**
```bash
pip install git+https://github.com/dkushnikov/plaud-unofficial.git
python -m plaud_client sync --output ~/plaud-recordings --no-audio
```

**Option B — If you already have recordings** synced by another tool, point `PLAUD_DATA_DIR` to that directory. Expected structure:
```
your-recordings/
  └── YYYY-MM-DD_recording-id/
      ├── source.md      ← YAML frontmatter + transcript
      └── audio.wav      ← optional
```

### 4. Export environment variables

Add to your `~/.zshrc` (or `~/.bashrc`):
```bash
export PLAUD_TOKEN="bearer eyJ...your-token-here"
export PLAUD_DATA_DIR="$HOME/plaud-recordings"  # path from step 3
```

Restart your shell: `source ~/.zshrc`

### 5. Test

Start a new Claude Code session and run `/plaud-status`. You should see your recording counts.

## What it does

| Tool | Description |
|------|-------------|
| `plaud_status` | Pipeline overview — counts by stage (synced/extracted/processed) |
| `plaud_list` | Browse recordings with filters (date, status, category) |
| `plaud_get_transcript` | Read a recording's transcript (truncated by default for context budget) |
| `plaud_classify` | Classify recordings by category + sensitivity using configurable rules |
| `plaud_health` | Integrity checks — duplicates, ghost folders |
| `plaud_quota` | Check remaining Plaud transcription quota |
| `plaud_sync` | Pull new recordings from Plaud API *(not yet implemented)* |

## Optional: classification config

Create `plaud.yaml` in your recordings directory to customize classification:

```yaml
# Map your device serial numbers to types
# Find serials: web.plaud.ai → Settings → Device Info, or check source.md frontmatter (device_serial field)
devices:
  "YOUR_PIN_SERIAL": pin
  "YOUR_NOTE_SERIAL": note

# Keywords for classification rules
classification:
  work_keywords: [meeting, standup, sprint, review, planning]
  personal_keywords: [diary, reflection, journal]
  default_category_by_device:
    pin: personal-diary
    note: work-meeting
    zoom: work-meeting
```

Without this file, built-in defaults apply (English keywords, no device mapping — all devices treated as "unknown").

**Finding your device serial:** look at any `source.md` file — the `device_serial` field in frontmatter is your serial number. Or check the Plaud app settings.

## Classification

Six categories, assigned by device type + keyword matching + speaker count:

| Category | Typical source |
|----------|---------------|
| `work-meeting` | Note device, work keywords in title |
| `work-1on1` | "1-1" / "1on1" pattern in title |
| `personal-diary` | Solo Pin recording |
| `personal-conversation` | Multi-speaker Pin with personal keywords |
| `voice-memo` | Short recordings (< 3 min solo) |
| `interview` | "interview" in title |

Sensitivity routing: `work` → shared, `personal` → personal only, `private`/`unknown` → hold for review.

## Current limitations

- **`plaud_sync` is a stub** — sync from Plaud API is not yet ported into the plugin. Use [plaud-unofficial](https://github.com/dkushnikov/plaud-unofficial) CLI directly to sync recordings, then point `PLAUD_DATA_DIR` at the output.
- **`plaud_classify` is read-only** — returns proposed classifications but doesn't write back to frontmatter yet.
- **`plaud_quota` requires `plaud_client`** on your Python path — `pip install git+https://github.com/dkushnikov/plaud-unofficial.git`
- **Unofficial API** — Plaud may change their API at any time. Token lifecycle appears long-lived (months of daily use), but may vary.

## Development

```bash
pip install -e ".[dev]"
pytest tests/ -v
python -m plaud_pipeline --transport stdio
```

## License

MIT
