"""MCP Timer Server - Wait and scheduled timing tools for AI agents."""

from mcp.server import MCPServer

from .tools import countdown, cron_wait, wait, wait_until

mcp = MCPServer("timer", version="0.2.1")

# Register tools
mcp.tool()(wait)
mcp.tool()(wait_until)
mcp.tool()(cron_wait)
mcp.tool()(countdown)


def main():
    mcp.run(transport="stdio")
