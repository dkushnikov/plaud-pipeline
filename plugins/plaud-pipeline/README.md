# plaud-pipeline

Claude Code plugin with MCP server for Plaud voice recording pipeline.

## Setup

1. Install: `claude plugin:install ~/Code/plaud-pipeline`
2. Set environment variables (see `config/env.example`):
   - `PLAUD_TOKEN` — from web.plaud.ai (localStorage → `token`)
   - `PLAUD_DATA_DIR` — path to your recordings directory
3. Optional: create `plaud.yaml` in your data dir (see `config/plaud.example.yaml`)
4. Test: `/plaud-status` in Claude Code

## MCP Tools

- `plaud_status` — pipeline overview
- `plaud_list` — browse recordings with filters
- `plaud_sync` — pull new recordings from Plaud API (not yet implemented)
- `plaud_classify` — classify by category/sensitivity (write-back pending)
- `plaud_health` — integrity checks
- `plaud_get_transcript` — read a recording's transcript
- `plaud_quota` — check remaining quota (requires plaud-unofficial on path)
