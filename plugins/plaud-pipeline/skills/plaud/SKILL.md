---
name: plaud
description: "This skill should be used when the user explicitly mentions 'plaud', 'плод', 'плауд', 'plaud status', 'plaud extract', 'plaud sync', 'plaud classify', 'pipeline health', 'transcription quota', or references _inputs/Plaud/. Provides 7 MCP tools for voice recording pipeline operations. Do NOT trigger on generic 'recording', 'transcript', or 'meeting' without explicit Plaud mention."
---

# Plaud Pipeline

Voice recording pipeline: Sync → Classify → Extract → Process.

## Available MCP Tools

| Tool | What it does |
|------|-------------|
| `plaud_status` | Pipeline overview (counts by status, verbose mode available) |
| `plaud_list` | List recordings with filters (`status`, `category`, `date`, `limit`) |
| `plaud_sync` | Pull new recordings from Plaud API **(not yet implemented)** |
| `plaud_classify` | Classify recordings (dry_run available) **(write-back not yet implemented)** |
| `plaud_health` | Check for duplicates, ghost folders |
| `plaud_get_transcript` | Read a specific recording's transcript (truncated by default) |
| `plaud_quota` | Check transcription quota **(requires plaud_client from plaud-unofficial)** |

## Classification Categories

| Category | Description |
|----------|-------------|
| `work-meeting` | Group meetings recorded on Note or matched to work calendar |
| `work-1on1` | 1-1 meetings (detected by "1-1", "1on1" patterns) |
| `personal-diary` | Solo recordings on Pin — journal, reflections |
| `personal-conversation` | Multi-speaker Pin recordings with personal keywords |
| `voice-memo` | Short recordings (< 3 min solo) or unclassified |
| `interview` | Recordings with "interview" in title |

## Sensitivity Routing

| Level | Where it goes |
|-------|--------------|
| `work` | Shared / work context |
| `personal` | Personal context only |
| `private` | HOLD — user decides |
| `unknown` | HOLD — awaits classification |

## Pipeline Stages

1. **Sync** — `plaud_sync` pulls new recordings → creates `source.md` (immutable)
2. **Classify** — `plaud_classify` assigns category + sensitivity from config rules
3. **Extract** — creates `extract.md` metadata card (interactive, user-driven)
4. **Process** — deep analysis with routing to appropriate destination (interactive, user-driven)

## Configuration

- `PLAUD_TOKEN` + `PLAUD_DATA_DIR` environment variables (required)
- `PLAUD_API_DOMAIN` environment variable (optional, defaults to EU API)
- `plaud.yaml` in data dir for devices + classification rules (optional)
