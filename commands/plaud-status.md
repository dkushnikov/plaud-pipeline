---
name: plaud-status
description: Show Plaud pipeline status — recording counts by stage
---

# Plaud Status

Show current pipeline status using MCP tools.

## Steps

1. Call `plaud_status` MCP tool for counts
2. If HOLD items mentioned, suggest `/plaud-process` for review
3. For details: call `plaud_status` with `verbose=true`, or `plaud_list` with filters
