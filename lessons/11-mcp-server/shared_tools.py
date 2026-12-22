"""The tools this MCP server shares: the same functions from Lessons 9 and 10.

write_report is deliberately NOT shared: it asks for approval with input(), and an
MCP server's stdin is used for protocol messages. Approval is the host app's job.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "10-agents"))
import agent_tools      # noqa: E402  Lesson 9 + 10 tools

SHARED = ["get_current_time", "calculate", "search_handbook", "list_open_tickets", "get_ticket"]

def mcp_tool_list():
    """Convert Lesson 9's tool descriptions into MCP's format. They're almost identical:
    MCP just calls the argument schema 'inputSchema' instead of 'parameters'."""
    return [{"name": t["function"]["name"],
             "description": t["function"]["description"],
             "inputSchema": t["function"]["parameters"]}
            for t in agent_tools.TOOLS if t["function"]["name"] in SHARED]

def run(name, arguments):
    if name not in SHARED:
        return f"Error: this server does not offer a tool called {name}"
    return agent_tools.run_tool(name, arguments)
