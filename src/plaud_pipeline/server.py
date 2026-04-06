"""FastMCP server for Plaud pipeline operations."""

from fastmcp import FastMCP

mcp = FastMCP(
    "plaud-pipeline",
    instructions="Voice recording pipeline tools for Plaud devices. "
    "Use plaud_status for pipeline overview, plaud_list to browse recordings.",
)


@mcp.tool()
def plaud_status(verbose: bool = False) -> str:
    """Get pipeline overview: counts by status (synced/extracted/processed).

    Args:
        verbose: If True, return full table with per-recording metadata.
    """
    return "plaud_status: not yet implemented"
