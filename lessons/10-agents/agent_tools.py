"""Tools for the agent: Lesson 9's three tools plus three new ones.

New:
  list_open_tickets   see which tickets are open (id and summary only)
  get_ticket          read one ticket's full details
  write_report        save a report file, but only after a human says yes
"""
import json, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "09-tool-calling"))
import tools as lesson9      # noqa: E402  clock, calculator, handbook search

TICKETS = json.loads((HERE / "tickets.json").read_text())   # made-up sample tickets
REPORTS = HERE / "reports"

def list_open_tickets():
    # Only id and summary, so the agent has to look up details itself
    return json.dumps([{"id": t["id"], "summary": t["summary"]} for t in TICKETS if t["status"] == "open"])

def get_ticket(ticket_id):
    for t in TICKETS:
        if t["id"].lower() == str(ticket_id).strip().lower():
            return json.dumps(t)
    return f"Error: no ticket with id {ticket_id}"

def write_report(filename, content):
    # A tool with a real side effect, so a human approves it first ("human in the loop")
    name = re.sub(r"[^A-Za-z0-9_-]", "-", Path(str(filename)).stem)[:50] or "report"
    path = REPORTS / f"{name}.md"                    # always inside reports/, never anywhere else
    preview = content[:400] + ("…" if len(content) > 400 else "")
    print(f"\n  The agent wants to save reports/{path.name}:\n  " + preview.replace("\n", "\n  "))
    if input("  Allow this? [y/N] ").strip().lower() != "y":
        return ("DENIED by the user. Do not call write_report again. "
                "Tell the user the report was not saved.")
    REPORTS.mkdir(exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return f"Saved to reports/{path.name}"

NEW_TOOLS = [
    {"type": "function", "function": {
        "name": "list_open_tickets",
        "description": "List the open customer tickets (id and short summary only).",
        "parameters": {"type": "object", "properties": {}, "required": []}}},
    {"type": "function", "function": {
        "name": "get_ticket",
        "description": "Get the full details of one ticket: transfers, refund amount, whether the "
                       "customer asked for a manager, and minutes waiting.",
        "parameters": {"type": "object",
                       "properties": {"ticket_id": {"type": "string", "description": "For example T-1001"}},
                       "required": ["ticket_id"]}}},
    {"type": "function", "function": {
        "name": "write_report",
        "description": "Save a markdown report file. Only use this when the user asks for a report to be saved.",
        "parameters": {"type": "object",
                       "properties": {"filename": {"type": "string", "description": "Short file name"},
                                      "content": {"type": "string", "description": "The report in markdown"}},
                       "required": ["filename", "content"]}}},
]

TOOLS = lesson9.TOOLS + NEW_TOOLS
FUNCTIONS = {**lesson9.FUNCTIONS, "list_open_tickets": list_open_tickets,
             "get_ticket": get_ticket, "write_report": write_report}

def run_tool(name, arguments):
    if name not in FUNCTIONS:
        return f"Error: there is no tool called {name}"
    try:
        return str(FUNCTIONS[name](**(arguments or {})))
    except Exception as e:
        return f"Error: {e}"
