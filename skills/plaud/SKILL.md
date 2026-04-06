---
name: plaud
description: "Voice recording pipeline for Plaud devices. Use when the user mentions 'plaud', 'recordings', 'записи', 'transcript', 'транскрипт', 'voice recording', 'pipeline status', 'plaud status', or requests to work with voice data."
---

# Plaud Pipeline

Voice recording pipeline: Sync → Classify → Extract → Process.

## Available MCP Tools

| Tool | What it does |
|------|-------------|
| `plaud_status` | Pipeline overview (counts by stage) |
| `plaud_list` | List recordings with filters |
| `plaud_sync` | Pull new recordings from Plaud API **(not yet implemented)** |
| `plaud_classify` | Classify recordings (dry_run available) |
| `plaud_health` | Check for duplicates, ghost folders |
| `plaud_get_transcript` | Read a specific recording's transcript |
| `plaud_quota` | Check remaining transcription quota **(requires plaud-unofficial on path)** |

## Classification Categories

`work-meeting`, `work-1on1`, `personal-diary`, `personal-conversation`, `voice-memo`, `interview`

## Sensitivity Routing

| Level | Where it goes |
|-------|--------------|
| `work` | Shared / work vault |
| `personal` | Personal vault only |
| `private` | HOLD — user decides |
| `unknown` | HOLD — awaits classification |

## Pipeline Stages

1. **Sync** — `plaud_sync` pulls new recordings → creates `source.md` (immutable)
2. **Classify** — `plaud_classify` assigns category + sensitivity from config rules
3. **Extract** — creates `extract.md` metadata card (interactive, via vault commands)
4. **Process** — deep analysis to vault-specific output (interactive, via vault commands)

## Configuration

- `PLAUD_TOKEN` + `PLAUD_DATA_DIR` environment variables (required)
- `plaud.yaml` in data dir for devices + classification rules (optional)
