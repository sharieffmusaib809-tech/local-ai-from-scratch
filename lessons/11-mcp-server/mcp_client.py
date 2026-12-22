"""Lesson 11, part 2: a client built with the official MCP SDK.

Run:  python mcp_client.py          (connects to the SDK server, mcp_server.py)
      python mcp_client.py raw      (connects to the hand-written server, mcp_server_raw.py)
"""
import asyncio, sys
from contextlib import asynccontextmanager
from pathlib import Path
from mcp import StdioServerParameters

HERE = Path(__file__).resolve().parent
target = "mcp_server_raw.py" if "raw" in sys.argv else "mcp_server.py"

try:
    from mcp import Client          # MCP SDK 2.x
except ImportError:
    Client = None                   # MCP SDK 1.x

@asynccontextmanager
async def connect(params):
    """Start the server and do the handshake. Works with MCP SDK 2.x (Client) and 1.x (ClientSession)."""
    if Client is not None:
        async with Client(params) as client:
            yield client
    else:
        from mcp import ClientSession
        from mcp.client.stdio import stdio_client
        async with stdio_client(params) as (read, write), ClientSession(read, write) as session:
            await session.initialize()
            yield session

def schema_of(tool):
    return getattr(tool, "input_schema", None) or getattr(tool, "inputSchema", None) or {}

async def main():
    params = StdioServerParameters(command=sys.executable, args=[str(HERE / target)])
    async with connect(params) as client:
        print(f"Connected to {target}\n")

        listed = await client.list_tools()
        print("Tools offered:")
        for t in listed.tools:
            print(f"  - {t.name}: {(t.description or '').splitlines()[0]}")
            print(f"      arguments: {list(schema_of(t).get('properties', {}))}")

        print("\ncalculate('1234 * 5678'):")
        result = await client.call_tool("calculate", {"expression": "1234 * 5678"})
        print("  ", result.content[0].text)

        if any(t.name == "count_open_tickets" for t in listed.tools):   # only if this server offers it
            print("\ncount_open_tickets():")
            result = await client.call_tool("count_open_tickets", {})
            print("  ", result.content[0].text)

        print("\nsearch_handbook('how long are recordings kept'):")
        result = await client.call_tool("search_handbook", {"query": "how long are recordings kept"})
        print("  ", result.content[0].text[:200].replace("\n", " "), "…")

asyncio.run(main())
