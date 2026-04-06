"""Entry point for plaud-pipeline MCP server."""

import argparse

from plaud_pipeline.server import mcp


def main():
    parser = argparse.ArgumentParser(description="Plaud Pipeline MCP Server")
    parser.add_argument(
        "--transport",
        choices=["stdio", "sse"],
        default="stdio",
        help="MCP transport (default: stdio)",
    )
    args = parser.parse_args()

    if args.transport == "stdio":
        mcp.run(transport="stdio")
    else:
        mcp.run(transport="sse")


if __name__ == "__main__":
    main()
