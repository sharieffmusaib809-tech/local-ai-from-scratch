# Lesson 11: Building an MCP server

## In plain words

In Lessons 9 and 10 the tools lived **inside** my Python program. Only that one program could use them. To use the same handbook search in a chat app, an IDE and an agent, I'd have to wire it into each one separately.

**MCP (Model Context Protocol)** fixes that. It's an open standard for how an AI app and a tool server talk to each other. You put your tools in an **MCP server** once, and any app that speaks MCP can discover and use them.

Think of USB-C: before it, every device had its own cable. With one standard plug, any charger works with any phone. MCP is the standard plug between AI apps and tools.

```
Without MCP                          With MCP
chat app ── custom code ── tools     chat app ─┐
IDE      ── custom code ── tools     IDE      ─┼── MCP ── one MCP server (my tools)
my agent ── custom code ── tools     my agent ─┘
```

MCP is an open-source project under the Linux Foundation, originally created by Anthropic. Many AI apps are MCP hosts today, and companies publish MCP servers for their products (code hosting, issue trackers, chat and so on).

## What MCP is, practically
| Thing | What it physically is | Needs a GPU? |
|---|---|---|
| **MCP** | A **protocol**: a rulebook for what the messages look like, like HTTP for websites. You can't run it; you write programs that follow it | No |
| **An MCP server** | **Ordinary code.** Mine is `mcp_server.py`, about 40 lines. When it runs, it's a small process that reads JSON from its input and writes JSON back | **No.** About 78 MB of memory and 0% CPU while waiting (measured below) |
| **The tools behind it** | Normal Python functions | Only if a tool uses AI itself. `search_handbook` calls the embedding model through Ollama |
| **The LLM** | The model in the host app (Qwen in Lesson 12) | Yes: 4.1 GB on the GPU |

There are two kinds of servers: **local** ones (a program on your machine, which the app starts and talks to through stdin/stdout) and **remote** ones (a web service the app reaches through a URL).

An app learns about a local server from a few lines of configuration telling it how to start it, roughly:

```json
{"mcpServers": {"handbook-tools": {"command": "python", "args": [".../mcp_server.py"]}}}
```

## The three roles
| Role | What it is | In this repo |
|---|---|---|
| **Host** | The AI app the person uses; it contains the LLM and decides when to use tools | Lesson 12 (my local Qwen app) |
| **Client** | The part of the host that starts or connects to a server and speaks MCP | `mcp_client_raw.py`, `mcp_client.py` |
| **Server** | A program that offers tools | `mcp_server_raw.py`, `mcp_server.py` |

**The server contains no LLM.** It's just my tools with a standard front door.

## Where MCP sits: one question, start to finish
**The LLM never talks to MCP.** The host app is the bridge: it speaks MCP to the server and the Ollama API to the model.

| # | From → to | Language | Message |
|---|---|---|---|
| 1 | Host → server | **MCP** | `tools/list`: "what tools do you have?" (at startup) |
| 2 | Server → host | **MCP** | The 5 tools with names, descriptions and argument formats |
| 3 | You → host | Chat page | "How long are call recordings kept?" |
| 4 | Host → Qwen | Ollama API | The question plus the tool list, converted to Ollama's format |
| 5 | Qwen → host | Ollama API | `tool_calls: search_handbook({"query": "call recording retention"})` |
| 6 | Host → server | **MCP** | `tools/call` with that name and those arguments |
| 7 | Server → tools | Python call | Runs `search_handbook()`, which searches Chroma |
| 8 | Server → host | **MCP** | `{"content": [{"type": "text", "text": "...kept for 90 days..."}]}` |
| 9 | Host → Qwen | Ollama API | The result as a tool message |
| 10 | Qwen → host → you | Ollama API, chat page | "Call recordings are kept for 90 days [1]." |

Qwen doesn't know MCP exists. It writes a tool request exactly as in Lesson 9, and the host turns it into an MCP message.

## How is this different from Lessons 9 and 10?
The **same Python functions** do the work. MCP doesn't change *who* runs the tools; it changes *where they live* and *how other programs reach them*.

| | Lessons 9–10 | Lesson 11 (MCP) |
|---|---|---|
| Who runs `calculate()`? | Python | Python (same) |
| Where do the tools live? | Inside the app (`import tools`) | In a **separate** program |
| How does the app learn which tools exist? | A hard-coded `TOOLS` list | It **asks** the server (`tools/list`) |
| How does the app call a tool? | A direct function call | A standard **message** (`tools/call`) |
| Which apps can use the tools? | Only that one | **Any** MCP app, in any language |
| Can the tools run on another machine? | No | Yes (remote servers over HTTP) |
| Adding a new tool | Edit every app | Edit the server once; every app sees it |

It's like the difference between calling a function inside your own service and putting it behind a **REST API** that other systems can call. MCP is a standard API format made specifically for AI tools.

## What the messages look like
MCP messages are **JSON-RPC**: small JSON objects, one per line.

```
1. Handshake   client: initialize        (my protocol version, who I am)
               server: my version, and what I offer ("tools")
               client: notifications/initialized   (no id, so no reply: "I'm ready")
2. Discover    client: tools/list
               server: [get_current_time, calculate, search_handbook, list_open_tickets, get_ticket]
3. Use         client: tools/call  {"name": "calculate", "arguments": {"expression": "1234 * 5678"}}
               server: {"content": [{"type": "text", "text": "7006652"}], "isError": false}
```

- Every reply carries the **same `id`** as its request, so an app can match answers to questions.
- The tool descriptions are **the same as Lesson 9's**. MCP calls the argument schema `inputSchema` instead of `parameters`; `shared_tools.py` converts one to the other in four lines.

## Files
| File | Job |
|---|---|
| `shared_tools.py` | Chooses which Lesson 9–10 tools to share and converts their descriptions to MCP format |
| `mcp_server_raw.py` | **An MCP server written by hand**, standard library only, so the protocol is visible |
| `mcp_client_raw.py` | A hand-written client that **starts the raw server itself** and prints every message in both directions |
| `mcp_server.py` | **The same server built with the official MCP Python SDK** |
| `mcp_client.py` | A client built with the SDK. `python mcp_client.py raw` connects it to the hand-written server instead |

## Where `MCPServer` comes from
`from mcp.server.mcpserver import MCPServer` isn't part of Python itself. It comes from the **`mcp` package**, the official MCP Python SDK, installed with `pip install mcp` into `.venv`.

| Kind | Examples here | Where it comes from |
|---|---|---|
| Python standard library | `json`, `sys`, `pathlib`, `subprocess`, `asyncio` | Comes with Python |
| Installed packages | `mcp`, `chromadb`, `pypdf` | `pip install` from PyPI |
| My own files | `tools`, `agent_tools`, `shared_tools` | Lessons 9–11 |

In `mcp_server.py`:
- `mcp = MCPServer("handbook-tools")` creates the server and names it
- `@mcp.tool()` registers the function under it as a tool. The SDK takes the **name** from the function, the **description** from its docstring and the **arguments** from its type hints
- `mcp.run()` starts reading messages from stdin, the same job as the `for line in sys.stdin:` loop in the raw server

The hand-written server needs nothing installed; it only uses the standard library. The SDK version falls back to the older name `FastMCP` if an older SDK (1.x) is installed.

## Hand-written vs SDK
| | `mcp_server_raw.py` | `mcp_server.py` (SDK) |
|---|---|---|
| Protocol code | ~40 lines I wrote | None (`mcp.run()`) |
| Tool descriptions | Written as JSON | From docstrings and type hints |
| Protocol versions | One older handshake version | All current versions, negotiated automatically |
| What a client gets | **The same tools and answers** | **The same tools and answers** |

## Design decisions
| Decision | Why |
|---|---|
| **`write_report` isn't shared** | It asks for approval with `input()`, but the server's stdin carries protocol messages. In MCP, asking the person for approval is the **host's** job |
| **Logs go to stderr, never stdout** | stdout carries protocol messages; one stray `print()` breaks the conversation (try lab step 7) |
| **Only chosen tools can run** | Asking for `write_report` returns an error, even though the function exists in Lesson 10 |
| **Tools are reused, not rewritten** | The same Lesson 9–10 functions now work through any MCP client |
| **Tool errors come back as results** | A missing tool returns `isError: true` inside a normal result, so the model can read it and recover; only broken messages get a protocol error |

## Security in one paragraph
An MCP server runs on your machine with your permissions, so only run servers you trust, like any program. Tool descriptions are text the model reads, so a malicious server could try to slip instructions into them. Good hosts show which tools exist and ask before running anything that changes something.

## The hands-on lab
Needs Ollama running, Lesson 7's database, and `pip install mcp`.

| Step | Do this | It proves |
|---|---|---|
| 1 | `python mcp_server_raw.py`, then **paste JSON messages yourself** (below) | MCP is text messages; you can be the client by typing |
| 2 | In a second terminal: `ps aux \| grep mcp_server_raw \| grep -v grep` and `ollama ps` | A server is a small CPU process with no GPU |
| 3 | `python mcp_client_raw.py` | A client is just code that starts the server and sends those lines |
| 4 | `python mcp_client.py` | The SDK builds the same thing from normal functions |
| 5 | `python mcp_client.py raw` | It's a standard: the official client works with my own server |
| 6 | `python mcp_client.py`, then `python mcp_client.py raw` (the `count_open_tickets` tool is already added to `mcp_server.py`) | A new tool appears in every client automatically |
| 7 | `BREAK_STDOUT=1 python mcp_client_raw.py`, then `BREAK_STDOUT=2 python mcp_client_raw.py` | Why stdout belongs to the protocol |

Messages to paste in step 1, one per line:
```
{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-11-25","capabilities":{},"clientInfo":{"name":"me","version":"1"}}}
{"jsonrpc":"2.0","id":2,"method":"tools/list"}
{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"calculate","arguments":{"expression":"1234 * 5678"}}}
{"jsonrpc":"2.0","id":4,"method":"tools/call","params":{"name":"get_ticket","arguments":{"ticket_id":"T-1004"}}}
{"jsonrpc":"2.0","id":5,"method":"hello"}
```

The step 6 tool, already added to `mcp_server.py`:
```python
@mcp.tool()
def count_open_tickets() -> str:
    """Count how many customer tickets are currently open."""
    import json
    return str(len(json.loads(agent_tools.list_open_tickets())))
```

For step 7, `mcp_server_raw.py` has a built-in switch so the file never has to be broken by hand. `BREAK_STDOUT=1` prints one line to **stdout** before the server starts (the mistake); `BREAK_STDOUT=2` prints the same line to **stderr** (the fix). The setting only affects that one run.

## My results

### Step 1: typing MCP messages by hand
```
→ {"jsonrpc":"2.0","id":1,"method":"initialize", ...}
[server] received initialize
← {"jsonrpc": "2.0", "id": 1, "result": {"protocolVersion": "2025-11-25", "capabilities": {"tools": {}},
   "serverInfo": {"name": "handbook-tools-raw", "version": "1.0"}}}

→ {"jsonrpc":"2.0","id":2,"method":"tools/list"}
← {"jsonrpc": "2.0", "id": 2, "result": {"tools": [{"name": "get_current_time", ...}, {"name": "calculate", ...},
   {"name": "search_handbook", ...}, {"name": "list_open_tickets", ...}, {"name": "get_ticket", ...}]}}

→ {"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"calculate","arguments":{"expression":"1234 * 5678"}}}
← {"jsonrpc": "2.0", "id": 3, "result": {"content": [{"type": "text", "text": "7006652"}], "isError": false}}

→ {"jsonrpc":"2.0","id":4,"method":"tools/call","params":{"name":"get_ticket","arguments":{"ticket_id":"T-1004"}}}
← {"jsonrpc": "2.0", "id": 4, "result": {"content": [{"type": "text", "text": "{\"id\": \"T-1004\", \"status\": \"open\",
   \"summary\": \"Delivery delay complaint\", ... \"customer_asked_for_manager\": true, \"minutes_waiting\": 25}"}], "isError": false}}

→ {"jsonrpc":"2.0","id":5,"method":"hello"}
← {"jsonrpc": "2.0", "id": 5, "error": {"code": -32601, "message": "Method not found: hello"}}
```

### Step 2: what the server costs
```
$ ps aux | grep mcp_server_raw
USER    PID    %CPU %MEM  VSZ        RSS    TT    STAT START   TIME     COMMAND
me      84990  0.0  0.2   435372000  79504  s000  S+   4:50PM  0:00.46  Python mcp_server_raw.py

$ ollama ps
NAME    ID    SIZE    PROCESSOR    CONTEXT    RUNNER    UNTIL          ← nothing loaded
```
| Column | Value | Meaning |
|---|---|---|
| %CPU | 0.0 | Idle while waiting for a message |
| RSS | 79,504 KB ≈ 78 MB | Real memory, mostly Python and the Chroma library |
| STAT | S+ | Sleeping, waiting for input |
| TIME | 0:00.46 | Under half a second of CPU in total |

No model was loaded: the calculator and ticket tools are plain Python.

### Step 3: the raw client
```
→ client sends:   {"jsonrpc": "2.0", "method": "notifications/initialized"}      ← no id, no reply
...
→ client sends:   {"jsonrpc": "2.0", "id": 5, "method": "tools/call", "params": {"name": "write_report", ...}}
← server replies: {"jsonrpc": "2.0", "id": 5, "result": {"content": [{"type": "text",
                   "text": "Error: this server does not offer a tool called write_report"}], "isError": true}}
```

### Step 4: SDK client → SDK server
```
Connected to mcp_server.py

Tools offered:
  - get_current_time: Get the current local date and time.            arguments: []
  - calculate: Evaluate an arithmetic expression exactly, ...          arguments: ['expression']
  - search_handbook: Search the Northwind Support contact-center ...   arguments: ['query']
  - list_open_tickets: List the open customer tickets ...              arguments: []
  - get_ticket: Get the full details of one ticket ...                 arguments: ['ticket_id']

calculate('1234 * 5678'):  7006652
search_handbook('how long are recordings kept'):  [recordings-policy.md] # Call recording policy ...
```

### Step 5: SDK client → my hand-written server
```
[server] received server/discover        ← the client tries the newest protocol version first
[server] received initialize             ← my server doesn't know it, so the client falls back
Connected to mcp_server_raw.py
[server] received notifications/initialized
[server] received tools/list
...same 5 tools...
calculate('1234 * 5678'):  7006652
```

### Step 6: adding a tool
```
$ python mcp_client.py
Tools offered:
  ...
  - count_open_tickets: Count how many customer tickets are currently open.
      arguments: []

count_open_tickets():
   5

$ python mcp_client.py raw
...same 5 tools as before, no count_open_tickets, so the client skips calling it
```

### Step 7: one stray print() to stdout
```
$ BREAK_STDOUT=1 python mcp_client_raw.py
→ client sends:   {"jsonrpc": "2.0", "id": 1, "method": "initialize", ...}
[server] received initialize
Traceback (most recent call last):
  File ".../mcp_client_raw.py", line 23, in receive
    reply = json.loads(server.stdout.readline())
json.decoder.JSONDecodeError: Expecting value: line 1 column 1 (char 0)

$ python mcp_client_raw.py
...works normally
```

## What I learned
| Finding | Lesson |
|---|---|
| I could use the server by typing JSON lines | MCP is just text messages; a server is an ordinary program |
| The server used ~78 MB, 0% CPU, and no model was loaded | MCP needs no GPU; only the LLM and AI-based tools do |
| `mcp_client_raw.py` started the server itself | That's how host apps run local servers: in the background, talking over stdin/stdout |
| `notifications/initialized` got no reply | Messages without an `id` are notifications, not questions |
| `hello` got a protocol error; `write_report` got `isError: true` | Broken messages are protocol errors; tool problems come back as results the model can read |
| The SDK built the tool list from docstrings and type hints | Real servers are normal functions; the SDK handles the protocol |
| The official client worked with my 50-line server | It's a standard: anything that follows the rules works together |
| The client sent `server/discover`, then fell back to `initialize` | **Version negotiation:** clients try the newest version and fall back to one both sides support |
| After adding `count_open_tickets` to the server, the unchanged client listed and called it; against the raw server it skipped it | **Write once, every app sees it.** Clients discover tools at runtime instead of hard-coding them |
| One `print()` to stdout crashed the client with `JSONDecodeError` | stdout belongs to the protocol; logs must go to stderr. The most common beginner MCP bug |

## Next
Lesson 12 builds the **host**: my local Qwen model connected to this MCP server, so the model discovers and calls the tools through the standard protocol instead of having them built in. That completes the original goal: a local LLM with my own RAG and my own MCP server.
