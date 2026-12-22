"""Lesson 11, part 1: a hand-written MCP client that starts the raw server and
prints every message in both directions.

Run:  python mcp_client_raw.py
"""
import json, subprocess, sys
from pathlib import Path

SERVER = Path(__file__).resolve().parent / "mcp_server_raw.py"
server = subprocess.Popen([sys.executable, str(SERVER)], stdin=subprocess.PIPE,
                          stdout=subprocess.PIPE, text=True)

def short(obj, limit=300):
    s = json.dumps(obj, ensure_ascii=False)
    return s if len(s) <= limit else s[:limit] + " …"

def send(msg):
    print(f"\n→ client sends:   {short(msg)}")
    server.stdin.write(json.dumps(msg) + "\n")
    server.stdin.flush()

def receive():
    reply = json.loads(server.stdout.readline())
    print(f"← server replies: {short(reply)}")
    return reply

print("1. Handshake")
send({"jsonrpc": "2.0", "id": 1, "method": "initialize",
      "params": {"protocolVersion": "2025-11-25", "capabilities": {},
                 "clientInfo": {"name": "raw-client", "version": "1.0"}}})
receive()
send({"jsonrpc": "2.0", "method": "notifications/initialized"})     # a notification: no reply

print("\n2. Discover the tools")
send({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
tools = receive()["result"]["tools"]
print("   Tools offered:", ", ".join(t["name"] for t in tools))

print("\n3. Call tools")
send({"jsonrpc": "2.0", "id": 3, "method": "tools/call",
      "params": {"name": "calculate", "arguments": {"expression": "1234 * 5678"}}})
receive()
send({"jsonrpc": "2.0", "id": 4, "method": "tools/call",
      "params": {"name": "get_ticket", "arguments": {"ticket_id": "T-1003"}}})
receive()

print("\n4. Ask for a tool the server doesn't share")
send({"jsonrpc": "2.0", "id": 5, "method": "tools/call",
      "params": {"name": "write_report", "arguments": {"filename": "x", "content": "y"}}})
receive()

server.stdin.close()
server.wait()
