"""The tools the model is allowed to use.

Each tool has two halves:
  1. a normal Python function that does the work (the model never runs it)
  2. a description in JSON Schema that the model reads to decide when and how to call it
"""
import ast, operator, sys
from datetime import datetime
from pathlib import Path
import chromadb

LESSON7 = Path(__file__).resolve().parent.parent / "07-documents-vector-db"
sys.path.insert(0, str(LESSON7))
from ollama_client import embed     # noqa: E402

# ---- Tool 1: the clock. A model has no idea what time it is.
def get_current_time():
    return datetime.now().strftime("%A %d %B %Y, %H:%M")

# ---- Tool 2: a calculator. Models predict digits like words, so they get big sums wrong.
# Safe on purpose: it only understands numbers and + - * / ** %. It never uses eval().
_OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
        ast.Div: operator.truediv, ast.Pow: operator.pow, ast.Mod: operator.mod,
        ast.USub: operator.neg, ast.UAdd: operator.pos}

def calculate(expression):
    def ev(node):
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in _OPS:
            return _OPS[type(node.op)](ev(node.left), ev(node.right))
        if isinstance(node, ast.UnaryOp) and type(node.op) in _OPS:
            return _OPS[type(node.op)](ev(node.operand))
        raise ValueError("only numbers and + - * / ** % are allowed")
    return str(ev(ast.parse(expression, mode="eval").body))

# ---- Tool 3: handbook search. Lesson 7's vector database, now offered as a tool.
_collection = None

def search_handbook(query):
    global _collection
    if _collection is None:
        _collection = chromadb.PersistentClient(path=str(LESSON7 / "chroma_db")).get_collection("handbook")
    res = _collection.query(query_embeddings=embed(["search_query: " + query]), n_results=2)
    return "\n\n".join(f"[{m['source']}] {d}" for d, m in zip(res["documents"][0], res["metadatas"][0]))

# ---- What the model sees: name, what it's for, and what arguments it takes
TOOLS = [
    {"type": "function", "function": {
        "name": "get_current_time",
        "description": "Get the current local date and time.",
        "parameters": {"type": "object", "properties": {}, "required": []}}},
    {"type": "function", "function": {
        "name": "calculate",
        "description": "Evaluate an arithmetic expression exactly, for example '1234 * 5678' or '(90 - 30) / 7'.",
        "parameters": {"type": "object",
                       "properties": {"expression": {"type": "string", "description": "The arithmetic expression"}},
                       "required": ["expression"]}}},
    {"type": "function", "function": {
        "name": "search_handbook",
        "description": "Search the Northwind Support contact-center handbook: transfers, call recordings, "
                       "breaks and agent status, escalations. Returns the most relevant passages.",
        "parameters": {"type": "object",
                       "properties": {"query": {"type": "string", "description": "What to look up"}},
                       "required": ["query"]}}},
]

FUNCTIONS = {"get_current_time": get_current_time, "calculate": calculate, "search_handbook": search_handbook}

def run_tool(name, arguments):
    """Run the function the model asked for. Errors go back to the model as text."""
    if name not in FUNCTIONS:
        return f"Error: there is no tool called {name}"
    try:
        return str(FUNCTIONS[name](**(arguments or {})))
    except Exception as e:
        return f"Error: {e}"
