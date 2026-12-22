"""Lesson 11, part 1: an MCP server written by hand, so you can see the protocol itself.

MCP messages are JSON-RPC: small JSON objects, one per line, sent over stdin/stdout.
Usually an app starts this file for you. To watch it talk, run: python mcp_client_raw.py
"""
import json, os, sys
from shared_tools import mcp_tool_list, run

def log(*parts):
    # stdout is reserved for protocol messages, so all logging goes to stderr
    print("[server]", *parts, file=sys.stderr, flush=True)

def handle(method, params):
    if method == "initialize":           # 1. the handshake: agree a version, say what we offer
        return {"protocolVersion": params.get("protocolVersion", "2025-11-25"),
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "handbook-tools-raw", "version": "1.0"}}
    if method == "tools/list":           # 2. "what tools do you have?"
        return {"tools": mcp_tool_list()}
    if method == "tools/call":           # 3. "run this tool with these arguments"
        text = run(params.get("name"), params.get("arguments") or {})
        return {"content": [{"type": "text", "text": text}], "isError": text.startswith("Error")}
    if method == "ping":
        return {}
    raise LookupError(method)

# Lab step 7: run with BREAK_STDOUT=1 to see what one stray print() to stdout does.
# BREAK_STDOUT=2 shows the fix: the same message sent to stderr instead.
if os.environ.get("BREAK_STDOUT") == "1":
    print("hello, I'm starting up")                      # wrong: stdout is for protocol messages
elif os.environ.get("BREAK_STDOUT") == "2":
    print("hello, I'm starting up", file=sys.stderr)     # right: logs go to stderr

for line in sys.stdin:                   # read one JSON message per line, forever
    if not line.strip():
        continue
    msg = json.loads(line)
    log("received", msg.get("method"))
    if "id" not in msg:                  # a notification: no reply expected
        continue
    try:
        reply = {"jsonrpc": "2.0", "id": msg["id"], "result": handle(msg["method"], msg.get("params") or {})}
    except LookupError:
        reply = {"jsonrpc": "2.0", "id": msg["id"],
                 "error": {"code": -32601, "message": f"Method not found: {msg['method']}"}}
    sys.stdout.write(json.dumps(reply) + "\n")
    sys.stdout.flush()
