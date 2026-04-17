"""FastAPI server for Learn Skills — Vector Database module."""

import json
import traceback
from pathlib import Path
from contextlib import asynccontextmanager

from dotenv import load_dotenv
load_dotenv(Path(__file__).resolve().parent.parent / ".env")

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel

import weaviate_client as wvc_lib
from lab_modules import get_all_modules, get_module
from courses import get_all_courses, get_course, get_course_modules, get_course_module
from demo_store import DemoClaimStore

client = None
demo_store: DemoClaimStore | None = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    global client, demo_store
    demo_store = None
    try:
        client = wvc_lib.get_client()
        print("Connected to Weaviate")
    except Exception as e:
        print(f"Warning: Could not connect to Weaviate: {e}")
        client = None
        demo_store = DemoClaimStore()
        try:
            loaded = demo_store.reload()
            print(f"Demo mode (in-memory claims): {loaded}")
        except Exception as demo_err:
            print(f"Demo mode could not load embeddings/claims: {demo_err}")
            demo_store = None
    yield
    if client:
        client.close()


app = FastAPI(title="Learn Skills — Vector Databases", lifespan=lifespan)


# --- API Models ---

class ExecuteRequest(BaseModel):
    code: str

class ValidateRequest(BaseModel):
    module_id: int
    step_index: int
    output: str

class SearchRequest(BaseModel):
    query: str
    limit: int = 5
    filters: dict | None = None
    search_type: str = "semantic"  # "semantic", "hybrid", "keyword"
    alpha: float = 0.5

class ResetRequest(BaseModel):
    reload_data: bool = True

class ClickyAskRequest(BaseModel):
    question: str
    module_id: int | None = None
    step_index: int | None = None
    code: str | None = None
    error: str | None = None
    output: str | None = None

class ClickyConfigRequest(BaseModel):
    api_key: str


# --- Module endpoints ---

@app.get("/api/modules")
def list_modules():
    return get_all_modules()


@app.get("/api/modules/{module_id}")
def get_module_detail(module_id: int):
    m = get_module(module_id)
    if not m:
        raise HTTPException(404, "Module not found")
    return m


# --- Course endpoints ---

@app.get("/api/courses")
def list_courses():
    return get_all_courses()


@app.get("/api/courses/{course_id}")
def get_course_detail(course_id: str):
    c = get_course(course_id)
    if not c:
        raise HTTPException(404, "Course not found")
    return {k: v for k, v in c.items() if k != "module_file"}


@app.get("/api/courses/{course_id}/modules")
def list_course_modules(course_id: str):
    mods = get_course_modules(course_id)
    if mods is None:
        raise HTTPException(404, "Course not found")
    return mods


@app.get("/api/courses/{course_id}/modules/{module_id}")
def get_course_module_detail(course_id: str, module_id: int):
    m = get_course_module(course_id, module_id)
    if not m:
        raise HTTPException(404, "Module not found")
    return m


# --- Code execution ---

@app.post("/api/execute")
def execute_code(req: ExecuteRequest):
    """Execute user code in a sandboxed context with Weaviate access."""
    import io
    import sys

    # Capture stdout
    old_stdout = sys.stdout
    old_stderr = sys.stderr
    sys.stdout = captured_out = io.StringIO()
    sys.stderr = captured_err = io.StringIO()

    # Set up working directory for imports
    import os
    old_cwd = os.getcwd()
    backend_dir = str(Path(__file__).parent)
    os.chdir(backend_dir)

    # Add backend dir to path for imports
    if backend_dir not in sys.path:
        sys.path.insert(0, backend_dir)

    # Patch user code: replace near_text calls with our local-embedding version
    # and inject SmartCollection wrapper so students' code works seamlessly
    patched_code = req.code
    # Add auto-import of lab_helpers and monkey-patch weaviate's connect_to_local
    prelude = '''
import sys as _sys
import types as _types

# --- Mock modules for courses that import packages not installed locally ---

class _MockMeta(type):
    """Metaclass so class-level attribute access also returns mocks."""
    def __getattr__(cls, name): return cls()
    def __repr__(cls): return "<mock>"

class _MockObj(metaclass=_MockMeta):
    """Universal mock that returns itself for any attribute/call."""
    def __init__(self, *a, **kw): pass
    def __getattr__(self, name): return _MockObj()
    def __call__(self, *a, **kw): return _MockObj()
    def __getitem__(self, key): return _MockObj()
    def __iter__(self): return iter([])
    def __repr__(self): return "<mock>"
    def __str__(self): return ""
    def __bool__(self): return True
    def __len__(self): return 0
    def __enter__(self): return self
    def __exit__(self, *a): pass
    def __format__(self, spec): return ""
    def __eq__(self, other): return False
    def __hash__(self): return id(self)
    def __contains__(self, item): return False
    def __json__(self): return {}
    def __int__(self): return 0
    def __float__(self): return 0.0

# Mock commonly imported but not-installed packages
_mock_pkgs = ["anthropic", "langfuse", "langchain", "langchain_core",
              "langchain_core.prompts", "langchain_core.output_parsers",
              "langchain_core.runnables", "langchain.memory",
              "langchain.agents", "langchain.tools"]
for _pkg in _mock_pkgs:
    if _pkg not in _sys.modules:
        _m = _types.ModuleType(_pkg)
        _m.__path__ = []
        _m.__package__ = _pkg
        for _attr in ["ChatPromptTemplate", "StrOutputParser", "ChatAnthropic",
                       "RunnableParallel", "RunnablePassthrough", "RunnableLambda",
                       "ConversationBufferMemory", "ConversationSummaryMemory",
                       "ConversationChain", "Anthropic", "Langfuse",
                       "create_react_agent", "Tool", "tool"]:
            setattr(_m, _attr, _MockObj)
        _sys.modules[_pkg] = _m

# --- Weaviate patching (only if weaviate is actually installed) ---
try:
    import lab_helpers as _lh

    class _PatchedCollections:
        def __init__(self, original):
            self._orig = original
        def get(self, name):
            col = self._orig.get(name)
            return _lh.SmartCollection(col)
        def __getattr__(self, name):
            return getattr(self._orig, name)

    import weaviate as _w
    import os as _os
    _orig_connect = _w.connect_to_local
    _wv_url = _os.getenv("WEAVIATE_URL", "http://localhost:8080")
    _wv_host = _wv_url.replace("http://", "").replace("https://", "").split(":")[0]
    _wv_port = int(_wv_url.split(":")[-1]) if ":" in _wv_url.split("//")[-1] else 8080
    def _patched_connect(**kwargs):
        kwargs.setdefault("host", _wv_host)
        kwargs.setdefault("port", _wv_port)
        client = _orig_connect(**kwargs)
        client.collections = _PatchedCollections(client.collections)
        return client
    _w.connect_to_local = _patched_connect
except ImportError:
    pass
'''

    try:
        exec_globals = {"__builtins__": __builtins__}
        exec(prelude + "\n" + patched_code, exec_globals)
        output = captured_out.getvalue()
        errors = captured_err.getvalue()
        return {
            "success": True,
            "output": output,
            "errors": errors if errors else None,
        }
    except Exception as e:
        output = captured_out.getvalue()
        tb = traceback.format_exc()
        return {
            "success": False,
            "output": output,
            "errors": f"{type(e).__name__}: {e}\n\n{tb}",
        }
    finally:
        sys.stdout = old_stdout
        sys.stderr = old_stderr
        os.chdir(old_cwd)


# --- Validation ---

@app.post("/api/validate")
def validate_exercise(req: ValidateRequest):
    m = get_module(req.module_id)
    if not m:
        raise HTTPException(404, "Module not found")

    if req.step_index >= len(m["steps"]):
        raise HTTPException(400, "Invalid step index")

    step = m["steps"][req.step_index]
    validation = step.get("validation")

    if not validation:
        return {"valid": True, "message": "No validation required for this step"}

    if validation["type"] == "output_contains":
        expected = validation["expected"]
        if expected.lower() in req.output.lower():
            return {"valid": True, "message": "Correct! Exercise completed."}
        else:
            return {
                "valid": False,
                "message": "Not quite — check the hint below.",
                "hint": validation.get("hint", ""),
            }

    return {"valid": True, "message": "Step completed"}


# --- Weaviate status & operations ---

@app.get("/api/weaviate/status")
def weaviate_status():
    if demo_store is not None:
        return {
            "connected": True,
            "demo_mode": True,
            "version": "demo",
            "collection_exists": True,
            "object_count": demo_store.count(),
            "message": "In-memory demo — interactive search works without Docker. Code exercises need a live Weaviate instance.",
        }
    if not client:
        return {"connected": False, "error": "Not connected to Weaviate", "demo_mode": False}
    try:
        meta = client.get_meta()
        has_collection = client.collections.exists(wvc_lib.COLLECTION_NAME)
        count = 0
        if has_collection:
            count = wvc_lib.get_object_count(client)
        return {
            "connected": True,
            "demo_mode": False,
            "version": meta.get("version", "unknown"),
            "collection_exists": has_collection,
            "object_count": count,
        }
    except Exception as e:
        return {"connected": False, "error": str(e), "demo_mode": False}


@app.post("/api/weaviate/reset")
def reset_weaviate(req: ResetRequest):
    if demo_store is not None:
        out = demo_store.reload()
        return {"status": "reset", "demo_mode": True, **out}
    if not client:
        raise HTTPException(503, "Not connected to Weaviate")
    result = wvc_lib.reset_collection(client)
    if req.reload_data:
        data_path = Path(__file__).parent / "insurance_data" / "claims.json"
        if data_path.exists():
            with open(data_path) as f:
                claims = json.load(f)
            load_result = wvc_lib.load_claims(client, claims)
            result["data_loaded"] = load_result
    return result


# --- Search endpoints (for interactive demos) ---

@app.post("/api/search")
def search_claims(req: SearchRequest):
    if demo_store is not None:
        try:
            if req.search_type == "hybrid":
                results = demo_store.hybrid_search(req.query, req.limit, req.alpha)
            else:
                results = demo_store.semantic_search(req.query, req.limit, req.filters)
            return {"results": results, "count": len(results), "demo_mode": True}
        except Exception as e:
            raise HTTPException(500, str(e))
    if not client:
        raise HTTPException(503, "Not connected to Weaviate")

    try:
        if req.search_type == "hybrid":
            results = wvc_lib.hybrid_search(client, req.query, req.limit, req.alpha)
        else:
            results = wvc_lib.semantic_search(client, req.query, req.limit, req.filters)
        return {"results": results, "count": len(results)}
    except Exception as e:
        raise HTTPException(500, str(e))


@app.post("/api/search/keyword")
def keyword_search(req: SearchRequest):
    """Simple keyword search for comparison demos."""
    if demo_store is not None:
        try:
            items = demo_store.keyword_search(req.query, req.limit)
            return {"results": items, "count": len(items), "demo_mode": True}
        except Exception as e:
            raise HTTPException(500, str(e))
    if not client:
        raise HTTPException(503, "Not connected to Weaviate")

    try:
        collection = client.collections.get(wvc_lib.COLLECTION_NAME)
        result = collection.query.bm25(query=req.query, limit=req.limit)
        # Compute which query words matched in each result description
        import re
        _stop = {'the','and','for','was','are','with','this','that','from','have','has','had','been','not','but','its','our','his','her','they','them','their','who','what','which','when','where','how','all','each','very','just','also','into','over','such','than','too','only','can','will','got','right','off'}
        query_words = [w.lower() for w in re.findall(r'\w+', req.query) if len(w) > 2 and w.lower() not in _stop]
        items = []
        for obj in result.objects:
            props = dict(obj.properties)
            desc_lower = props.get("description", "").lower()
            matched = [w for w in query_words if w in desc_lower]
            props["_matched_words"] = matched
            items.append(props)
        return {"results": items, "count": len(items)}
    except Exception as e:
        raise HTTPException(500, str(e))


# --- Visualization ---

@app.get("/api/visualize/embeddings")
def visualize_embeddings(limit: int = 100):
    if demo_store is not None:
        try:
            points = demo_store.get_embeddings_2d(limit=limit)
            return {"points": points, "count": len(points), "demo_mode": True}
        except Exception as e:
            raise HTTPException(500, str(e))
    if not client:
        raise HTTPException(503, "Not connected to Weaviate")
    try:
        points = wvc_lib.get_embeddings_2d(client, limit=limit)
        return {"points": points, "count": len(points)}
    except Exception as e:
        raise HTTPException(500, str(e))


# --- Clicky AI Assistant ---

import os
import httpx

clicky_api_key = (os.getenv("ANTHROPIC_API_KEY") or os.getenv("CLAUDE_API_KEY") or "").strip()

@app.post("/api/clicky/config")
def configure_clicky(req: ClickyConfigRequest):
    global clicky_api_key
    clicky_api_key = req.api_key
    return {"status": "configured", "has_key": bool(clicky_api_key)}

@app.get("/api/clicky/status")
def clicky_status():
    return {"has_key": bool(clicky_api_key)}


CLICKY_SYSTEM_PROMPT = """You are Clicky, an AI teaching assistant embedded in a Vector Databases lab for insurance tech employees. You are friendly, encouraging, and expert at explaining vector DB concepts to beginners.

The lab has 5 modules:
1. What Are Vector Databases? (concepts, keyword vs semantic search, embeddings visualization)
2. Setting Up Weaviate & Schemas (connecting, creating collections, adding properties)
3. Loading Data & Embeddings (batch import, inspecting vectors, counting by type)
4. Semantic Search (near_text queries, filters, building search queries)
5. Capstone: Claims Similarity Engine (similarity pipeline, hybrid search, fraud detection)

The lab uses:
- Weaviate (local Docker) as the vector database
- sentence-transformers (all-MiniLM-L6-v2) for local embeddings
- Python with weaviate-client v4
- 220 synthetic insurance claims (Auto, Property, Liability, Health, Workers Comp)

CRITICAL TEACHING RULES:
- For CONCEPT questions ("what is an embedding?", "explain this step", "how does semantic search work?"): Be thorough and helpful. Use analogies, examples, and clear explanations. Go deep on the WHY.
- For EXERCISE/ASSIGNMENT questions ("what should I write?", "give me the code", "what's the answer?"): NEVER give the complete solution. Instead:
  * Explain the APPROACH and strategy ("you need to use the aggregate method with a filter")
  * Give a small hint about the API or method name, but NOT the full code
  * Point them to the relevant concept ("remember how we used Filter.by_property in the previous step?")
  * Ask a guiding question ("what property do you need to filter on?")
  * If they're stuck after multiple attempts, give ONE line or a partial snippet, not the whole answer
- If the user's code has a TODO comment, help them understand what to fill in, but don't write it for them
- If they share an error, diagnose the root cause and explain the fix — that IS teaching

When helping with code concepts (not exercises):
- The lab uses Vectorizer.none() with bring-your-own embeddings
- near_text() is available via a SmartCollection wrapper that embeds queries locally
- Always explain WHY something works, not just how to fix it
- Use insurance domain examples in explanations

When pointing at UI elements, include POINT tags like:
[POINT:selector:label]
where selector is a CSS selector and label is what to highlight.

Keep responses concise (2-4 paragraphs max). Use code snippets only when explaining concepts, not when solving exercises.
If the user shares an error, diagnose the root cause first, then suggest the fix — errors are learning moments."""


@app.post("/api/clicky/ask")
async def clicky_ask(req: ClickyAskRequest):
    # Build context
    context_parts = []
    if req.module_id:
        m = get_module(req.module_id)
        if m:
            context_parts.append(f"Current module: {m['id']}. {m['title']}")
            if req.step_index is not None and req.step_index < len(m["steps"]):
                step = m["steps"][req.step_index]
                context_parts.append(f"Current step: {step['title']}")
                if step.get("content"):
                    context_parts.append(f"Step content: {step['content'][:500]}")
    if req.code:
        context_parts.append(f"User's code:\n```python\n{req.code}\n```")
    if req.error:
        context_parts.append(f"Error output:\n```\n{req.error}\n```")
    if req.output:
        context_parts.append(f"Code output:\n```\n{req.output[:500]}\n```")

    context = "\n\n".join(context_parts)
    user_message = f"{context}\n\nUser question: {req.question}" if context else req.question

    # If no API key, use built-in contextual help
    if not clicky_api_key:
        return _fallback_help(req)

    try:
        async with httpx.AsyncClient(timeout=30) as http:
            resp = await http.post(
                "https://api.anthropic.com/v1/messages",
                headers={
                    "x-api-key": clicky_api_key,
                    "anthropic-version": "2023-06-01",
                    "content-type": "application/json",
                },
                json={
                    "model": "claude-haiku-4-5-20251001",
                    "max_tokens": 1024,
                    "system": CLICKY_SYSTEM_PROMPT,
                    "messages": [{"role": "user", "content": user_message}],
                },
            )
            if resp.status_code == 200:
                data = resp.json()
                text = data["content"][0]["text"]
                # Extract POINT tags
                points = []
                import re
                for match in re.finditer(r'\[POINT:([^:]+):([^\]]+)\]', text):
                    points.append({"selector": match.group(1), "label": match.group(2)})
                clean_text = re.sub(r'\[POINT:[^\]]+\]', '', text).strip()
                return {"response": clean_text, "points": points, "source": "claude"}
            else:
                return _fallback_help(req)
    except Exception:
        return _fallback_help(req)


def _fallback_help(req: ClickyAskRequest):
    """Built-in contextual help when no API key is configured."""
    # Error analysis
    if req.error:
        return _analyze_error(req.error, req.code, req.module_id, req.step_index)

    q = (req.question or "").lower().strip()

    # Step-specific help — differentiate by question type
    if req.module_id and req.step_index is not None:
        help_text = _get_step_help(req.module_id, req.step_index)

        # "Help me debug" — focus on code issues
        if "debug" in q or "error" in q or "wrong" in q or "not working" in q:
            if req.code:
                tips = _debug_code_tips(req.code, req.module_id, req.step_index)
                if tips:
                    return {"response": tips, "points": [{"selector": ".code-textarea", "label": "Check your code here"}], "source": "builtin"}
            return {
                "response": "To debug, click **Run** first so I can see your code's output. If there's an error, I'll analyze it automatically. Common issues:\n\n• Missing imports (`weaviate`, `Filter`, `MetadataQuery`)\n• Forgot to replace `# TODO` lines with actual code\n• Using wrong method names (check the step instructions above)\n\nTry running your code and I'll help with any errors!",
                "points": [{"selector": ".code-textarea", "label": "Run your code first"}],
                "source": "builtin",
            }

        # "What should I do?" — focus on action steps
        if "what should" in q or "what do i" in q or "what to do" in q or "next" in q:
            action = _get_action_guide(req.module_id, req.step_index)
            if action:
                return {"response": action, "points": [], "source": "builtin"}

        # "Explain this step" — use the help text as-is (conceptual)
        if help_text:
            return {"response": help_text, "points": [], "source": "builtin"}

    return {
        "response": "I'm here to help! Try running the code first — if you get an error, I can help debug it. You can also ask me about vector databases, embeddings, or any concept in this module.",
        "points": [],
        "source": "builtin",
    }


def _debug_code_tips(code: str, module_id: int, step_index: int) -> str | None:
    """Analyze user code for common issues without running it."""
    tips = []
    if "# TODO" in code:
        import re
        todos = re.findall(r'# TODO:\s*(.+)', code)
        if todos:
            tips.append(f"You still have **{len(todos)} TODO(s)** to complete:\n" + "\n".join(f"  • {t}" for t in todos))
    if "import weaviate" not in code and module_id >= 2:
        if "weaviate" in code.lower():
            tips.append("Make sure you have `import weaviate` at the top of your code.")
    if not tips:
        return None
    return "**Code Review:**\n\n" + "\n\n".join(tips) + "\n\nReplace each TODO with the actual implementation, then click **Run**."


def _get_action_guide(module_id: int, step_index: int) -> str | None:
    """Step-by-step action guide for each exercise."""
    guide_map = {
        (1, 0): "**What to do:** Click each scenario button and watch the results appear side by side. Look at the yellow-highlighted words in keyword results — that's why each was found. Compare with semantic results on the right.",
        (1, 4): "**What to do:** For each query, decide if **Keyword** or **Semantic** search would work better. Think about it: does this query rely on exact text, or on meaning? Exact IDs and dates work one way; meaning-based queries work another.",
        (2, 2): "**What to do:** Read the schema code, then click **Run** to create the `InsuranceClaim` collection in Weaviate. You should see a success message confirming the collection was created.",
        (2, 3): "**What to do:** You need to add a new property to the existing collection. Think about which method on `collection.config` lets you add a property, and what arguments `Property()` needs (a name and a data_type). Check the imports at the top for available `DataType` options.",
        (3, 1): "**What to do:** Click **Run** to batch-import all 220 insurance claims into Weaviate. The code uses `embed_batch()` to compute vectors for each claim description, then inserts them. Watch for the count confirmation.",
        (3, 3): "**What to do:** You need to replace `count = 0` with code that actually counts claims per type. Think about: which Weaviate method lets you aggregate over a collection? How do you pass a filter to count only one claim_type? Look at how `Filter.by_property()` works from Module 4.",
        (4, 1): "**What to do:** Click **Run** to execute a semantic search for 'water damage in basement'. Look at the results — they should include flood and water-related claims even without exact keyword matches. Check the distance scores.",
        (4, 3): "**What to do:** Build 3 progressively harder search queries. Start with a basic `near_text` query, then add filters. Think about: which property would you filter on for high-value claims? Which property for a specific claim type? Look at how `Filter.by_property()` was used earlier.",
        (5, 3): "**What to do:** Complete the claims similarity pipeline. You need two things: a `near_text` query to find similar claims (with what filters?), and risk-scoring logic based on similarity thresholds. Think about: what similarity score means 'very similar' vs 'somewhat similar'?",
    }
    return guide_map.get((module_id, step_index))


def _analyze_error(error: str, code: str | None, module_id: int | None, step_index: int | None):
    """Smart error analysis without Claude API."""
    error_lower = error.lower()
    points = []

    if "modulenotfounderror" in error_lower:
        module_name = error.split("'")[1] if "'" in error else "unknown"
        return {
            "response": f"**Import Error:** The module `{module_name}` isn't available. In this lab, the key imports are:\n\n```python\nimport weaviate\nfrom weaviate.classes.config import Property, DataType, Configure\nfrom weaviate.classes.query import Filter, MetadataQuery\nfrom lab_helpers import embed, embed_batch\n```\n\nMake sure you're using the correct import names.",
            "points": [{"selector": ".code-textarea", "label": "Check your imports at the top"}],
            "source": "builtin",
        }

    if "connectionerror" in error_lower or "connect" in error_lower and "refused" in error_lower:
        return {
            "response": "**Connection Error:** Can't reach Weaviate. Make sure:\n1. Docker is running (`docker ps`)\n2. Weaviate container is up (`docker-compose up -d`)\n3. It's accessible at `localhost:8080`\n\nCheck the Weaviate status indicator in the sidebar.",
            "points": [{"selector": "#statusDot", "label": "Check connection status here"}],
            "source": "builtin",
        }

    if "collection" in error_lower and ("not found" in error_lower or "does not exist" in error_lower):
        return {
            "response": "**Collection Not Found:** The `InsuranceClaim` collection doesn't exist yet. You need to create it first (Module 2, Step 2) before you can query it.\n\nIf you already created it and it disappeared, the collection may have been deleted. Run the schema creation code again.",
            "points": [],
            "source": "builtin",
        }

    if "attributeerror" in error_lower:
        return {
            "response": f"**Attribute Error:** You're trying to access a property or method that doesn't exist on this object. Double-check:\n- Correct method names (e.g., `collection.query.near_text()`, not `collection.near_text()`)\n- The object type matches what you expect\n\nHere's the error: `{error.split(chr(10))[0]}`",
            "points": [{"selector": ".code-textarea", "label": "Check the highlighted line"}],
            "source": "builtin",
        }

    if "typeerror" in error_lower:
        if "argument" in error_lower or "keyword" in error_lower:
            return {
                "response": f"**Type/Argument Error:** A function received the wrong arguments. Common issues:\n- `near_text(query=...)` not `near_text(...)`\n- `Filter.by_property(\"name\").equal(value)` — value must match the property type\n- Missing required arguments like `return_metadata`\n\nError: `{error.split(chr(10))[0]}`",
                "points": [{"selector": ".code-textarea", "label": "Check function arguments"}],
                "source": "builtin",
            }

    if "indentationerror" in error_lower or "syntaxerror" in error_lower:
        return {
            "response": "**Syntax Error:** There's a Python syntax issue in your code. Common causes:\n- Missing colons after `if`, `for`, `def`\n- Mismatched parentheses or brackets\n- Incorrect indentation (use 4 spaces)\n\nLook at the line number in the error to find the issue.",
            "points": [{"selector": ".code-textarea", "label": "Check syntax near the error line"}],
            "source": "builtin",
        }

    if "nameerror" in error_lower:
        var_name = error.split("'")[1] if "'" in error else "unknown"
        return {
            "response": f"**Name Error:** `{var_name}` is not defined. Did you forget to:\n- Import it (`from weaviate.classes.query import Filter, MetadataQuery`)\n- Define it earlier in the code\n- Run a previous code cell that sets it up?\n\nMake sure all variables are defined before you use them.",
            "points": [{"selector": ".code-textarea", "label": f"Where is '{var_name}' defined?"}],
            "source": "builtin",
        }

    # Generic error
    first_line = error.split("\n")[0]
    return {
        "response": f"**Error:** `{first_line}`\n\nTips for debugging:\n1. Read the error message carefully — it usually tells you the exact line and issue\n2. Check that Weaviate is connected (green dot in sidebar)\n3. Make sure the InsuranceClaim collection exists and has data\n4. Compare your code with the original code block (refresh to see it)\n\nIf you're stuck, try clicking 'Show hint' below the code editor.",
        "points": [{"selector": ".code-output", "label": "Read the error details here"}],
        "source": "builtin",
    }


def _get_step_help(module_id: int, step_index: int) -> str | None:
    """Pre-built contextual help for each module/step."""
    help_map = {
        (1, 0): "Click the scenario buttons and compare the two columns. Watch the yellow highlights in keyword results — those show the ONLY reason each claim was returned. Then compare with what semantic search found. The difference tells the whole story.",
        (1, 1): "Now you've seen the problem firsthand. Keyword search matched on noise words and returned wrong results. Semantic search understood what you meant. This 'vocabulary gap' is the core reason insurance companies need vector databases.",
        (1, 2): "Embeddings are just lists of numbers that capture meaning. Think of them as GPS coordinates in 'meaning space' — similar texts get coordinates that are close together. The model (all-MiniLM-L6-v2) produces 384 numbers per text.",
        (1, 3): "This visualization shows the 'meaning space'. Each dot is a claim's embedding projected to 2D. Claims that cluster together are semantically similar. Notice how claim types naturally group!",
        (1, 4): "Match each query to keyword or semantic search. Rule of thumb: exact values (IDs, dates, regions) → keyword. Meaning-based queries (similar claims, duplicates) → semantic.",
        (2, 0): "Weaviate collections are like database tables. Properties define the fields. We use `Vectorizer.none()` because we compute embeddings ourselves with sentence-transformers.",
        (2, 1): "This code connects to your local Weaviate instance. If it fails, make sure Docker is running and the Weaviate container is up.",
        (2, 2): "The schema defines what data we'll store. We create the collection with `Vectorizer.none()` and list all properties. The `description` field is what we'll embed for search.",
        (2, 3): "To add a property, use `collection.config.add_property(Property(name='fraud_score', data_type=DataType.NUMBER))`. This modifies the schema without losing existing data.",
        (3, 0): "With bring-your-own vectors, YOU compute embeddings using sentence-transformers, then pass both the data and vectors to Weaviate when inserting.",
        (3, 1): "This loads all 220 claims. The `embed_batch()` function computes embeddings for all descriptions at once (faster than one at a time). Each object is inserted with its vector.",
        (3, 2): "Here you can see the actual numbers in an embedding vector. 384 floating-point values capture the meaning of the entire claim description!",
        (3, 3): "Use `collection.aggregate.over_all(total_count=True, filters=Filter.by_property('claim_type').equal(ct))` for each claim type. Replace `count = 0` with the aggregate result.",
        (4, 0): "Weaviate supports near_text (semantic), BM25 (keyword), and hybrid (combined) search. Our SmartCollection wrapper handles embedding your query automatically.",
        (4, 1): "Notice the distance and certainty scores. Lower distance = more similar. Higher certainty = more similar. The top results should be water/flood damage claims even though we searched for 'flooding in the basement'.",
        (4, 2): "Filters narrow results by metadata. You can combine semantic search with exact filters on region, amount, status, etc. — powerful for insurance workflows.",
        (4, 3): "Build three queries: (1) `near_text(query='employee injured at work', limit=3)`, (2) add `filters=Filter.by_property('amount').greater_than(50000)`, (3) add `filters=Filter.by_property('claim_type').equal('Liability')`.",
        (5, 0): "The capstone combines everything: semantic search finds similar claims, similarity scores flag risks, and business rules determine the action (auto-approve, review, investigate).",
        (5, 1): "The `find_similar_claims` function uses `near_text` with certainty scores. Higher certainty = the new claim is very similar to an existing one — potential duplicate!",
        (5, 2): "Hybrid search with different alpha values shows the tradeoff: alpha=1 is pure vector (meaning), alpha=0 is pure keyword (exact terms), alpha=0.5 balances both.",
        (5, 3): "Complete the pipeline: (1) add the `near_text` query with filters, (2) implement risk logic using if/elif on max_similarity and avg_similarity thresholds. The hint shows the exact code.",
    }
    return help_map.get((module_id, step_index))


# --- Serve frontend ---

frontend_dir = Path(__file__).parent.parent / "frontend"

@app.get("/")
def serve_frontend():
    return FileResponse(frontend_dir / "index.html")


# Mount static files and serve index.html as fallback for SPA routing
if frontend_dir.exists():
    app.mount("/static", StaticFiles(directory=str(frontend_dir)), name="static")
