"""Tests for MCP server tool registration.

Regression guard: pipeline plugin shrunk from 7 tools (v0.1.0) to 3 (v0.2.0)
when raw recording access moved to the official @plaud-ai/mcp. Re-adding
list/transcript/quota/sync tools here would silently duplicate official tools.
"""

import asyncio

from plaud_pipeline.server import mcp


def test_exactly_three_tools_registered():
    tools = asyncio.run(mcp.list_tools())
    names = {t.name for t in tools}
    assert names == {"plaud_status", "plaud_classify", "plaud_health"}, (
        f"Tool registry drift — expected {{plaud_status, plaud_classify, plaud_health}}, got {names}. "
        "If adding a new local-only tool, update this test. If re-adding list/transcript/quota/sync, "
        "use the official @plaud-ai/mcp instead (see migration plan in vault)."
    )


def test_tools_have_descriptions():
    tools = asyncio.run(mcp.list_tools())
    for tool in tools:
        assert tool.description, f"Tool {tool.name} missing description"
