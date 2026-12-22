"""Lesson 11, part 2: the same MCP server, built with the official MCP Python SDK.

The SDK handles the protocol (handshake, versions, messages, errors). You only write the tools.
The tool description comes from each function's docstring; the argument schema from its type hints.

Install:  pip install mcp
Usually an app starts this file for you. To try it, run: python mcp_client.py
"""
try:
    from mcp.server.mcpserver import MCPServer                 # MCP SDK 2.x
except ImportError:
    from mcp.server.fastmcp import FastMCP as MCPServer        # MCP SDK 1.x used the name FastMCP
import shared_tools   # noqa: F401  makes Lessons 9 and 10 importable
import agent_tools
import tools as lesson9

mcp = MCPServer("handbook-tools")

@mcp.tool()
def get_current_time() -> str:
    """Get the current local date and time."""
    return lesson9.get_current_time()

@mcp.tool()
def calculate(expression: str) -> str:
    """Evaluate an arithmetic expression exactly, for example '1234 * 5678' or '(90 - 30) / 7'."""
    return lesson9.run_tool("calculate", {"expression": expression})

@mcp.tool()
def search_handbook(query: str) -> str:
    """Search the Northwind Support contact-center handbook: transfers, call recordings,
    breaks and agent status, escalations. Returns the most relevant passages."""
    return lesson9.run_tool("search_handbook", {"query": query})

@mcp.tool()
def list_open_tickets() -> str:
    """List the open customer tickets (id and short summary only)."""
    return agent_tools.list_open_tickets()

@mcp.tool()
def get_ticket(ticket_id: str) -> str:
    """Get the full details of one ticket: transfers, refund amount, whether the customer
    asked for a manager, and minutes waiting. For example T-1001."""
    return agent_tools.get_ticket(ticket_id)

# Lab step 6: a new tool. No client needs changing; they all discover it through tools/list.
@mcp.tool()
def count_open_tickets() -> str:
    """Count how many customer tickets are currently open."""
    import json
    return str(len(json.loads(agent_tools.list_open_tickets())))

if __name__ == "__main__":
    mcp.run()          # stdio by default: talk over stdin/stdout
