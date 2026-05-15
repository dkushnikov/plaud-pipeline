# plaud-pipeline — Atlas Plugin

Voice recording pipeline for Plaud devices: sync, classify, status, transcript via MCP tools.

## Quick Reference

- **Type:** Plugin (MCP server + skills + commands)
- **Marketplace:** plaud-pipeline
- **MCP tools:** 3 (status, classify, health) — local-only operations on already-synced recordings
- **Raw recording access:** delegated to official `@plaud-ai/mcp` (registered separately in Claude Code)
- **Stack:** Python 3.12+, FastMCP
- **Transport:** stdio

## Development

```bash
cd ~/Code/plaud-pipeline && python3 -m pytest tests/
claude plugin validate ~/Code/plaud-pipeline
claude plugin install plaud-pipeline@plaud-pipeline
```

## Plugin Process

See `~/Atlas/docs/extending-atlas.md` for full checklist and DoD.

## Project Context

- **Project file:** `~/Obsidian/Atlas/Projects/Plaud Pipeline/project.md`
