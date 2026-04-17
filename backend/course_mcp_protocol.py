"""Course: Model Context Protocol (MCP) — modules, exercises, and validation."""

MODULES = [
    {
        "id": 1,
        "title": "What Is MCP?",
        "subtitle": "The protocol that connects AI to the real world",
        "icon": "plug",
        "estimated_time": "15 min",
        "objectives": [
            "Understand the problem MCP solves",
            "Learn the MCP architecture: hosts, clients, servers",
            "See how MCP differs from tool use and plugins",
        ],
        "steps": [
            {
                "type": "interactive",
                "exercise_type": "integration_chaos",
                "title": "The Integration Problem",
                "content": """<h3>The Integration Spaghetti Problem</h3>
<p>Every AI application needs to connect to external data and tools — databases, APIs, file systems, calendars. Before MCP, every integration was custom:</p>
<ul>
<li>ChatGPT plugins? OpenAI-specific.</li>
<li>Claude tool use? Anthropic-specific.</li>
<li>LangChain tools? Framework-specific.</li>
</ul>

<p><strong>MCP (Model Context Protocol)</strong> is an open standard that solves this. Think of it like USB for AI:</p>
<ul>
<li><strong>Before USB</strong>: Every device had its own connector</li>
<li><strong>After USB</strong>: One standard connector works everywhere</li>
</ul>

<p><strong>Click each tool below</strong> to see how much custom code you'd write without MCP vs. with it.</p>

<h4>MCP Architecture:</h4>
<pre>
┌─────────┐     ┌────────────┐     ┌────────────┐
│  HOST    │────▶│   CLIENT   │────▶│   SERVER   │
│ (Claude, │     │ (connects  │     │ (provides  │
│  IDE)    │     │  to servers)│     │  tools &   │
└─────────┘     └────────────┘     │  resources) │
                                    └────────────┘
</pre>

<ul>
<li><strong>Host</strong>: The AI application (Claude Desktop, an IDE, your app)</li>
<li><strong>Client</strong>: Maintains connections to MCP servers</li>
<li><strong>Server</strong>: Exposes tools, resources, and prompts</li>
</ul>""",
                "demo_data": {
                    "tools": [
                        {"name": "Claims Database", "icon": "DB", "custom_code": "# Custom SQL connector\nimport psycopg2\nconn = psycopg2.connect(...)\ndef search_claims(query):\n    cursor = conn.cursor()\n    cursor.execute('SELECT * FROM claims WHERE...')\n    return format_for_claude(cursor.fetchall())\n# 47 lines of glue code", "mcp_code": "# MCP: Just declare the tool\n@server.tool()\ndef search_claims(query: str) -> list:\n    \"\"\"Search insurance claims\"\"\"\n    return db.search(query)\n# Claude discovers and uses it automatically"},
                        {"name": "Policy PDFs", "icon": "PDF", "custom_code": "# Custom PDF parser + API\nimport PyPDF2, re\ndef extract_policy(path):\n    reader = PyPDF2.PdfReader(path)\n    text = ''.join(p.extract_text() for p in reader.pages)\n    return parse_policy_fields(text)\n# 63 lines of parsing + formatting", "mcp_code": "# MCP: Expose as a resource\n@server.resource('policy://{policy_id}')\ndef get_policy(policy_id: str) -> str:\n    \"\"\"Read policy document\"\"\"\n    return extract_text(policy_id)\n# Claude reads it like a file"},
                        {"name": "Email System", "icon": "@", "custom_code": "# Custom email integration\nimport smtplib\nfrom email.mime.text import MimeText\ndef send_notification(to, subject, body):\n    msg = MimeText(body)\n    msg['Subject'] = subject\n    server = smtplib.SMTP('smtp.company.com')\n    server.send_message(msg)\n# 35 lines + auth handling", "mcp_code": "# MCP: Just another tool\n@server.tool()\ndef send_email(to: str, subject: str, body: str):\n    \"\"\"Send notification email\"\"\"\n    return mailer.send(to, subject, body)\n# Same pattern as every other tool"},
                        {"name": "Fraud Detection API", "icon": "!!", "custom_code": "# Custom REST client\nimport requests\ndef check_fraud(claim_id):\n    resp = requests.post(\n        'https://fraud-api.internal/check',\n        headers={'Authorization': f'Bearer {token}'},\n        json={'claim_id': claim_id}\n    )\n    return translate_response(resp.json())\n# 52 lines + error handling + retries", "mcp_code": "# MCP: Wrap the API\n@server.tool()\ndef check_fraud(claim_id: str) -> dict:\n    \"\"\"Check claim for fraud indicators\"\"\"\n    return fraud_api.check(claim_id)\n# Standardized interface, auto-discovered"},
                    ],
                    "insight": "Without MCP: 4 tools = 4 different integration patterns, ~200 lines of glue code. With MCP: 4 tools = 1 pattern, ~20 lines. Add a 5th tool? Just 5 more lines.",
                },
            },
            {
                "type": "concept",
                "title": "MCP vs Tool Use",
                "content": """You might wonder: how is MCP different from Claude's built-in tool use?

**Tool Use** (what you learned in the Claude API course):
- Tools are defined *inside* your API call
- Your code handles tool execution
- Tight coupling between your app and the tools

**MCP**:
- Tools are defined *by the server*, separate from your app
- Any MCP client can discover and use them
- Loose coupling — swap servers without changing your app

Think of it this way:
- **Tool use** = cooking at home (you define the recipe and do the cooking)
- **MCP** = ordering at a restaurant (the kitchen exposes a menu, you just order)

The power of MCP is **composability**: one server for Slack, one for GitHub, one for your database — and any AI host can use all of them simultaneously.

**The protocol itself is simple JSON-RPC over stdio or HTTP:**
```json
{"jsonrpc": "2.0", "method": "tools/list", "id": 1}
```
```json
{"jsonrpc": "2.0", "result": {"tools": [...]}, "id": 1}
```

Let's build one!""",
            },
            {
                "type": "code",
                "title": "Explore the Protocol",
                "content": """MCP uses JSON-RPC 2.0 — a simple request/response format. Let's build a message by hand to understand the protocol.

Run this to see what MCP messages look like.""",
                "code": """import json

# MCP uses JSON-RPC 2.0 for all communication
# Let's build the key message types

# 1. Initialize — client introduces itself to server
initialize_request = {
    "jsonrpc": "2.0",
    "id": 1,
    "method": "initialize",
    "params": {
        "protocolVersion": "2024-11-05",
        "capabilities": {"tools": {}},
        "clientInfo": {"name": "our-app", "version": "1.0.0"}
    }
}
print("=== Initialize Request ===")
print(json.dumps(initialize_request, indent=2))

# 2. List tools — client asks what tools are available
list_tools_request = {
    "jsonrpc": "2.0",
    "id": 2,
    "method": "tools/list",
    "params": {}
}
print("\\n=== List Tools Request ===")
print(json.dumps(list_tools_request, indent=2))

# 3. Call tool — client invokes a tool
call_tool_request = {
    "jsonrpc": "2.0",
    "id": 3,
    "method": "tools/call",
    "params": {
        "name": "search_claims",
        "arguments": {"query": "water damage", "limit": 5}
    }
}
print("\\n=== Call Tool Request ===")
print(json.dumps(call_tool_request, indent=2))

# 4. Tool response — server returns the result
tool_response = {
    "jsonrpc": "2.0",
    "id": 3,
    "result": {
        "content": [
            {"type": "text", "text": "Found 5 claims matching 'water damage':\\n1. CLM-042: Burst pipe...\\n2. CLM-089: Flooding..."}
        ]
    }
}
print("\\n=== Tool Response ===")
print(json.dumps(tool_response, indent=2))

print("\\n✅ That's the entire protocol! Simple JSON messages back and forth.")""",
                "expected_output_contains": None,
            },
        ],
    },
    {
        "id": 2,
        "title": "Building an MCP Server",
        "subtitle": "Create a server that exposes tools and resources",
        "icon": "server",
        "estimated_time": "25 min",
        "objectives": [
            "Build an MCP server using the Python SDK",
            "Expose tools with input schemas",
            "Add resources for data access",
        ],
        "steps": [
            {
                "type": "concept",
                "title": "MCP Server Architecture",
                "content": """An MCP server is a program that:
1. Listens for JSON-RPC messages
2. Responds to capability queries (what tools/resources it has)
3. Executes tool calls and returns results

The `mcp` Python SDK makes this simple:

```python
from mcp.server.fastmcp import FastMCP

# Create server
mcp = FastMCP("my-server")

# Add a tool
@mcp.tool()
def search_claims(query: str, limit: int = 5) -> str:
    \"\"\"Search insurance claims by description.\"\"\"
    # Your implementation here
    return f"Found claims matching '{query}'"

# Run it
mcp.run()
```

That's it! The SDK handles:
- JSON-RPC message parsing
- Schema generation from type hints
- Error handling and protocol compliance

Let's build a claims server step by step.""",
            },
            {
                "type": "code",
                "title": "Build a Claims MCP Server",
                "content": """Let's build a simulated MCP server for insurance claims. We'll implement the core protocol handlers manually to understand how it works under the hood.""",
                "code": """import json

# Simulated claims database
CLAIMS_DB = [
    {"id": "CLM-001", "type": "Auto", "description": "Rear-ended at stoplight", "amount": 5000, "status": "open"},
    {"id": "CLM-002", "type": "Property", "description": "Burst pipe flooded basement", "amount": 15000, "status": "open"},
    {"id": "CLM-003", "type": "Workers Comp", "description": "Employee fell from ladder", "amount": 25000, "status": "investigating"},
    {"id": "CLM-004", "type": "Auto", "description": "Hail damage to fleet vehicles", "amount": 8000, "status": "approved"},
    {"id": "CLM-005", "type": "Liability", "description": "Customer slipped on wet floor", "amount": 12000, "status": "open"},
]

# Our MCP server's tool definitions
TOOLS = [
    {
        "name": "search_claims",
        "description": "Search insurance claims by keyword",
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Search query"},
                "status": {"type": "string", "enum": ["open", "approved", "denied", "investigating"], "description": "Filter by status"}
            },
            "required": ["query"]
        }
    },
    {
        "name": "get_claim",
        "description": "Get details of a specific claim by ID",
        "inputSchema": {
            "type": "object",
            "properties": {
                "claim_id": {"type": "string", "description": "The claim ID (e.g., CLM-001)"}
            },
            "required": ["claim_id"]
        }
    },
    {
        "name": "get_stats",
        "description": "Get summary statistics of all claims",
        "inputSchema": {"type": "object", "properties": {}}
    }
]

# Tool implementations
def search_claims(query, status=None):
    results = [c for c in CLAIMS_DB if query.lower() in c["description"].lower()]
    if status:
        results = [c for c in results if c["status"] == status]
    return results

def get_claim(claim_id):
    for c in CLAIMS_DB:
        if c["id"] == claim_id:
            return c
    return None

def get_stats():
    total = len(CLAIMS_DB)
    by_type = {}
    for c in CLAIMS_DB:
        by_type[c["type"]] = by_type.get(c["type"], 0) + 1
    total_amount = sum(c["amount"] for c in CLAIMS_DB)
    return {"total_claims": total, "by_type": by_type, "total_amount": total_amount}

# MCP protocol handler
def handle_request(request):
    method = request.get("method")
    params = request.get("params", {})
    req_id = request.get("id")

    if method == "initialize":
        return {"jsonrpc": "2.0", "id": req_id, "result": {
            "protocolVersion": "2024-11-05",
            "capabilities": {"tools": {}},
            "serverInfo": {"name": "claims-server", "version": "1.0.0"}
        }}
    elif method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}}
    elif method == "tools/call":
        name = params.get("name")
        args = params.get("arguments", {})
        if name == "search_claims":
            result = search_claims(**args)
        elif name == "get_claim":
            result = get_claim(**args)
        elif name == "get_stats":
            result = get_stats()
        else:
            return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": f"Unknown tool: {name}"}}
        return {"jsonrpc": "2.0", "id": req_id, "result": {
            "content": [{"type": "text", "text": json.dumps(result, indent=2)}]
        }}

# Simulate the protocol exchange
requests = [
    {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2024-11-05", "capabilities": {}, "clientInfo": {"name": "test", "version": "1.0"}}},
    {"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}},
    {"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {"name": "search_claims", "arguments": {"query": "flood"}}},
    {"jsonrpc": "2.0", "id": 4, "method": "tools/call", "params": {"name": "get_stats", "arguments": {}}},
]

for req in requests:
    print(f"→ {req['method']}")
    response = handle_request(req)
    result = response.get("result", {})
    # Pretty print just the key info
    if req["method"] == "initialize":
        print(f"  ✅ Server: {result.get('serverInfo', {}).get('name')}")
    elif req["method"] == "tools/list":
        tool_names = [t["name"] for t in result.get("tools", [])]
        print(f"  📋 Available tools: {', '.join(tool_names)}")
    elif req["method"] == "tools/call":
        content = result.get("content", [{}])[0].get("text", "")
        print(f"  📦 Result: {content[:150]}")
    print()""",
                "expected_output_contains": None,
            },
            {
                "type": "code",
                "title": "Exercise: Add a New Tool",
                "content": """Add a `update_status` tool to the MCP server that changes a claim's status.

**Requirements:**
- Tool takes `claim_id` (string) and `new_status` (enum: open, approved, denied, investigating)
- Update the claim in the database and return the updated claim
- Test by updating CLM-003 to "approved"
- Output should contain "approved" """,
                "code": """import json

CLAIMS_DB = [
    {"id": "CLM-001", "type": "Auto", "description": "Rear-ended at stoplight", "amount": 5000, "status": "open"},
    {"id": "CLM-002", "type": "Property", "description": "Burst pipe flooded basement", "amount": 15000, "status": "open"},
    {"id": "CLM-003", "type": "Workers Comp", "description": "Employee fell from ladder", "amount": 25000, "status": "investigating"},
]

TOOLS = [
    {
        "name": "update_status",
        "description": "Update the status of a claim",
        "inputSchema": {
            "type": "object",
            "properties": {
                # TODO: Define claim_id and new_status properties
                # new_status should be an enum with: open, approved, denied, investigating
            },
            "required": ["claim_id", "new_status"]
        }
    }
]

def update_status(claim_id, new_status):
    # TODO: Find the claim, update its status, return the updated claim
    # Return None if claim not found
    pass

def handle_request(request):
    method = request.get("method")
    params = request.get("params", {})
    req_id = request.get("id")

    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}}
    elif method == "tools/call":
        name = params.get("name")
        args = params.get("arguments", {})
        if name == "update_status":
            result = update_status(**args)
            return {"jsonrpc": "2.0", "id": req_id, "result": {
                "content": [{"type": "text", "text": json.dumps(result, indent=2)}]
            }}

# Test: update CLM-003 to approved
request = {
    "jsonrpc": "2.0", "id": 1,
    "method": "tools/call",
    "params": {"name": "update_status", "arguments": {"claim_id": "CLM-003", "new_status": "approved"}}
}

response = handle_request(request)
result_text = response["result"]["content"][0]["text"]
print(f"Updated claim: {result_text}")""",
                "validation": {
                    "type": "output_contains",
                    "expected": "approved",
                    "hint": "In update_status: loop through CLAIMS_DB, find the claim with matching id, set claim['status'] = new_status, and return the claim dict. For inputSchema properties: claim_id as {\"type\": \"string\"} and new_status as {\"type\": \"string\", \"enum\": [\"open\", \"approved\", \"denied\", \"investigating\"]}.",
                },
            },
        ],
    },
    {
        "id": 3,
        "title": "Connecting Claude to MCP",
        "subtitle": "Wire up an AI model to your MCP server",
        "icon": "link",
        "estimated_time": "25 min",
        "objectives": [
            "Connect Claude API to an MCP server",
            "Let Claude discover and use MCP tools",
            "Build an end-to-end AI + MCP workflow",
        ],
        "steps": [
            {
                "type": "concept",
                "title": "The AI + MCP Pattern",
                "content": """The magic happens when you connect Claude to an MCP server. The flow:

1. **Your app** connects to the MCP server and discovers tools
2. **Your app** converts MCP tool definitions to Claude's tool format
3. **Claude** decides which tools to call based on the user's request
4. **Your app** forwards tool calls to the MCP server
5. **Results** flow back through your app to Claude

```
User → Your App → Claude API (decides tool) → Your App → MCP Server (executes)
                                                ↑                        ↓
                                                └────── result ──────────┘
```

This pattern is powerful because:
- Claude handles the **reasoning** (which tool, what arguments)
- MCP handles the **execution** (database queries, API calls)
- Your app is just the **orchestrator** (connecting the pieces)

The key insight: MCP tool schemas map directly to Claude's tool use format. An MCP `inputSchema` IS a Claude tool `input_schema`.""",
            },
            {
                "type": "code",
                "title": "Claude + MCP: Full Loop",
                "content": """Watch Claude use MCP tools to answer questions about insurance claims. This is the complete AI + MCP workflow.""",
                "code": """import anthropic
import json

client = anthropic.Anthropic()

# === MCP Server (simulated) ===
CLAIMS_DB = [
    {"id": "CLM-001", "type": "Auto", "sub_type": "Collision", "description": "Rear-ended at stoplight. Bumper and trunk damage.", "amount": 5200, "status": "open"},
    {"id": "CLM-002", "type": "Property", "sub_type": "Water Damage", "description": "Burst pipe in basement. Drywall and carpet destroyed.", "amount": 15000, "status": "open"},
    {"id": "CLM-003", "type": "Workers Comp", "sub_type": "Workplace Injury", "description": "Employee fell from ladder at construction site. Broken leg.", "amount": 45000, "status": "investigating"},
    {"id": "CLM-004", "type": "Auto", "sub_type": "Collision", "description": "Hail damage to 3 fleet vehicles in parking lot.", "amount": 8500, "status": "approved"},
    {"id": "CLM-005", "type": "Liability", "sub_type": "Slip and Fall", "description": "Customer slipped on wet floor in store. Back injury.", "amount": 22000, "status": "open"},
]

MCP_TOOLS = {
    "search_claims": {
        "description": "Search claims by keyword. Returns matching claims.",
        "inputSchema": {"type": "object", "properties": {"query": {"type": "string"}}, "required": ["query"]}
    },
    "get_claim": {
        "description": "Get a specific claim by ID",
        "inputSchema": {"type": "object", "properties": {"claim_id": {"type": "string"}}, "required": ["claim_id"]}
    },
    "get_summary": {
        "description": "Get summary stats: total claims, total amount, claims by type",
        "inputSchema": {"type": "object", "properties": {}}
    }
}

def execute_mcp_tool(name, args):
    if name == "search_claims":
        results = [c for c in CLAIMS_DB if args["query"].lower() in c["description"].lower() or args["query"].lower() in c["type"].lower()]
        return json.dumps(results, indent=2)
    elif name == "get_claim":
        for c in CLAIMS_DB:
            if c["id"] == args["claim_id"]:
                return json.dumps(c, indent=2)
        return "Claim not found"
    elif name == "get_summary":
        by_type = {}
        for c in CLAIMS_DB:
            by_type[c["type"]] = by_type.get(c["type"], 0) + 1
        return json.dumps({"total": len(CLAIMS_DB), "total_amount": sum(c["amount"] for c in CLAIMS_DB), "by_type": by_type})

# === Convert MCP tools to Claude format ===
claude_tools = [
    {"name": name, "description": tool["description"], "input_schema": tool["inputSchema"]}
    for name, tool in MCP_TOOLS.items()
]

# === Run the AI + MCP loop ===
user_question = "What open claims do we have related to water or flooding? Give me the total amount."

messages = [{"role": "user", "content": user_question}]

print(f"User: {user_question}")
print()

# Step 1: Ask Claude (it will decide to use tools)
response = client.messages.create(
    model="claude-haiku-4-5-20251001",
    max_tokens=500,
    system="You are a claims analyst assistant. Use the available tools to answer questions about insurance claims. Be specific with numbers and IDs.",
    tools=claude_tools,
    messages=messages,
)

# Step 2: Process tool calls
while response.stop_reason == "tool_use":
    # Collect all tool uses and results
    messages.append({"role": "assistant", "content": response.content})

    tool_results = []
    for block in response.content:
        if block.type == "tool_use":
            print(f"🔧 Claude calls MCP tool: {block.name}({json.dumps(block.input)})")
            result = execute_mcp_tool(block.name, block.input)
            print(f"   → MCP returns: {result[:100]}...")
            print()
            tool_results.append({
                "type": "tool_result",
                "tool_use_id": block.id,
                "content": result
            })

    messages.append({"role": "user", "content": tool_results})

    # Step 3: Send results back to Claude
    response = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=500,
        system="You are a claims analyst assistant. Use the available tools to answer questions about insurance claims. Be specific with numbers and IDs.",
        tools=claude_tools,
        messages=messages,
    )

# Final response
for block in response.content:
    if block.type == "text":
        print(f"Claude: {block.text}")""",
                "expected_output_contains": None,
            },
            {
                "type": "code",
                "title": "Exercise: Add a Tool and Query",
                "content": """Add an `update_status` tool to the MCP server and ask Claude to approve CLM-004.

**Requirements:**
- Add `update_status` tool with `claim_id` and `new_status` parameters
- Add it to both MCP_TOOLS and the execution function
- Ask Claude: "Approve claim CLM-004 and confirm the update"
- Output should contain "approved" """,
                "code": """import anthropic
import json

client = anthropic.Anthropic()

CLAIMS_DB = [
    {"id": "CLM-001", "type": "Auto", "description": "Rear-ended at stoplight", "amount": 5200, "status": "open"},
    {"id": "CLM-004", "type": "Auto", "description": "Hail damage to fleet", "amount": 8500, "status": "open"},
]

MCP_TOOLS = {
    "get_claim": {
        "description": "Get a specific claim by ID",
        "inputSchema": {"type": "object", "properties": {"claim_id": {"type": "string"}}, "required": ["claim_id"]}
    },
    # TODO: Add update_status tool definition here
}

def execute_mcp_tool(name, args):
    if name == "get_claim":
        for c in CLAIMS_DB:
            if c["id"] == args["claim_id"]:
                return json.dumps(c)
        return "Not found"
    # TODO: Add update_status handler here
    # Find the claim, update its status, return the updated claim

# Convert to Claude format
claude_tools = [
    {"name": name, "description": tool["description"], "input_schema": tool["inputSchema"]}
    for name, tool in MCP_TOOLS.items()
]

# Ask Claude to approve the claim
messages = [{"role": "user", "content": "Approve claim CLM-004 and confirm the update."}]

response = client.messages.create(
    model="claude-haiku-4-5-20251001",
    max_tokens=400,
    system="You are a claims manager. Use tools to manage claims.",
    tools=claude_tools,
    messages=messages,
)

# Tool use loop
while response.stop_reason == "tool_use":
    messages.append({"role": "assistant", "content": response.content})
    tool_results = []
    for block in response.content:
        if block.type == "tool_use":
            print(f"Tool: {block.name}({json.dumps(block.input)})")
            result = execute_mcp_tool(block.name, block.input)
            print(f"Result: {result}")
            tool_results.append({"type": "tool_result", "tool_use_id": block.id, "content": result})
    messages.append({"role": "user", "content": tool_results})
    response = client.messages.create(
        model="claude-haiku-4-5-20251001", max_tokens=400,
        system="You are a claims manager. Use tools to manage claims.",
        tools=claude_tools, messages=messages)

for block in response.content:
    if block.type == "text":
        print(f"\\nClaude: {block.text}")""",
                "validation": {
                    "type": "output_contains",
                    "expected": "approved",
                    "hint": "Add update_status to MCP_TOOLS with inputSchema having claim_id (string) and new_status (string, enum: open/approved/denied). In execute_mcp_tool, find the claim in CLAIMS_DB, set c['status'] = args['new_status'], and return json.dumps(c).",
                },
            },
        ],
    },
    {
        "id": 4,
        "title": "Capstone: Build a Complete MCP Application",
        "subtitle": "Put it all together with resources and multi-tool workflows",
        "icon": "trophy",
        "estimated_time": "25 min",
        "objectives": [
            "Add MCP resources alongside tools",
            "Build a multi-step workflow with Claude orchestration",
            "Create a production-ready MCP application pattern",
        ],
        "steps": [
            {
                "type": "concept",
                "title": "Beyond Tools: Resources & Prompts",
                "content": """MCP servers can expose three types of capabilities:

**Tools** (what we've built so far)
- Functions the AI can call
- Like `search_claims`, `update_status`
- AI decides when/how to use them

**Resources**
- Read-only data the AI can access
- Like files, database records, API responses
- Identified by URIs: `claims://CLM-001`, `stats://summary`
- Think of them as "documents" the AI can read

**Prompts**
- Reusable prompt templates
- Like `analyze_claim`, `generate_report`
- Parameterized: `analyze_claim(claim_id="CLM-001")`

In a production MCP server, you'd typically expose:
- **Resources** for data browsing (read)
- **Tools** for actions (write/compute)
- **Prompts** for common workflows (templates)

For our capstone, we'll build a claims management MCP server with all three, orchestrated by Claude.""",
            },
            {
                "type": "code",
                "title": "Full MCP Server with Resources",
                "content": """Build a complete MCP claims server with tools AND resources, then let Claude use both to analyze claims.""",
                "code": """import anthropic
import json

client = anthropic.Anthropic()

# === Complete MCP Claims Server ===
CLAIMS = [
    {"id": "CLM-101", "type": "Property", "sub_type": "Fire", "description": "Kitchen fire from unattended stove. Smoke damage throughout first floor.", "amount": 35000, "status": "open", "filed": "2024-03-15", "policyholder": "Maria Santos"},
    {"id": "CLM-102", "type": "Auto", "sub_type": "Collision", "description": "Multi-vehicle pileup on I-95. Three cars involved.", "amount": 28000, "status": "investigating", "filed": "2024-03-14", "policyholder": "James Chen"},
    {"id": "CLM-103", "type": "Workers Comp", "sub_type": "Chemical Exposure", "description": "Lab technician exposed to chemical fumes. Respiratory issues.", "amount": 52000, "status": "open", "filed": "2024-03-16", "policyholder": "TechCorp Industries"},
    {"id": "CLM-104", "type": "Liability", "sub_type": "Product Defect", "description": "Defective space heater caused burns. Product recall pending.", "amount": 75000, "status": "open", "filed": "2024-03-10", "policyholder": "SafeHome LLC"},
    {"id": "CLM-105", "type": "Property", "sub_type": "Theft", "description": "Break-in at jewelry store. $90,000 in merchandise stolen. Alarm was disabled.", "amount": 90000, "status": "investigating", "filed": "2024-03-12", "policyholder": "Diamond Gallery"},
]

# MCP Resources (read-only data)
def get_resource(uri):
    if uri == "claims://all":
        return json.dumps([{"id": c["id"], "type": c["type"], "amount": c["amount"], "status": c["status"]} for c in CLAIMS])
    elif uri.startswith("claims://"):
        cid = uri.replace("claims://", "")
        for c in CLAIMS:
            if c["id"] == cid:
                return json.dumps(c, indent=2)
        return "Not found"
    elif uri == "stats://dashboard":
        total = sum(c["amount"] for c in CLAIMS)
        open_count = sum(1 for c in CLAIMS if c["status"] == "open")
        return json.dumps({"total_claims": len(CLAIMS), "open_claims": open_count, "total_exposure": total, "avg_amount": total // len(CLAIMS)})

# MCP Tools
MCP_TOOLS = {
    "search_claims": {
        "description": "Search claims by keyword or type",
        "inputSchema": {"type": "object", "properties": {"query": {"type": "string"}}, "required": ["query"]}
    },
    "risk_assessment": {
        "description": "Get risk factors for a specific claim",
        "inputSchema": {"type": "object", "properties": {"claim_id": {"type": "string"}}, "required": ["claim_id"]}
    },
    "recommend_action": {
        "description": "Record a recommended action for a claim",
        "inputSchema": {
            "type": "object",
            "properties": {
                "claim_id": {"type": "string"},
                "action": {"type": "string", "enum": ["approve", "deny", "investigate_further", "request_documents"]},
                "reason": {"type": "string"}
            },
            "required": ["claim_id", "action", "reason"]
        }
    }
}

def execute_tool(name, args):
    if name == "search_claims":
        q = args["query"].lower()
        results = [c for c in CLAIMS if q in c["description"].lower() or q in c["type"].lower() or q in c.get("sub_type", "").lower()]
        return json.dumps([{"id": c["id"], "type": f"{c['type']}/{c['sub_type']}", "amount": c["amount"], "status": c["status"]} for c in results])
    elif name == "risk_assessment":
        for c in CLAIMS:
            if c["id"] == args["claim_id"]:
                risk_factors = []
                if c["amount"] > 50000: risk_factors.append("High value claim (>$50K)")
                if c["status"] == "investigating": risk_factors.append("Already under investigation")
                if "disabled" in c["description"].lower() or "recall" in c["description"].lower():
                    risk_factors.append("Suspicious circumstances noted")
                return json.dumps({"claim_id": c["id"], "risk_level": "high" if len(risk_factors) >= 2 else "medium" if risk_factors else "low", "factors": risk_factors})
        return "Claim not found"
    elif name == "recommend_action":
        return json.dumps({"status": "recorded", "claim_id": args["claim_id"], "action": args["action"], "reason": args["reason"]})

# === Wire Claude to MCP ===
claude_tools = [{"name": n, "description": t["description"], "input_schema": t["inputSchema"]} for n, t in MCP_TOOLS.items()]

# Pre-load dashboard resource for context
dashboard = get_resource("stats://dashboard")

question = "Review the high-value claims (over $50K) and give me a risk assessment for each. What actions do you recommend?"

messages = [{"role": "user", "content": f"Dashboard: {dashboard}\\n\\nQuestion: {question}"}]

print(f"📊 Dashboard: {dashboard}")
print(f"\\n❓ Question: {question}\\n")

response = client.messages.create(
    model="claude-haiku-4-5-20251001", max_tokens=800,
    system="You are a senior claims analyst. Use the available tools to research claims and make recommendations. Be thorough and data-driven.",
    tools=claude_tools, messages=messages)

while response.stop_reason == "tool_use":
    messages.append({"role": "assistant", "content": response.content})
    tool_results = []
    for block in response.content:
        if block.type == "tool_use":
            print(f"🔧 {block.name}({json.dumps(block.input)})")
            result = execute_tool(block.name, block.input)
            print(f"   → {result[:120]}...")
            tool_results.append({"type": "tool_result", "tool_use_id": block.id, "content": result})
    messages.append({"role": "user", "content": tool_results})
    response = client.messages.create(
        model="claude-haiku-4-5-20251001", max_tokens=800,
        system="You are a senior claims analyst. Use the available tools to research claims and make recommendations.",
        tools=claude_tools, messages=messages)
    print()

print("\\n" + "="*60)
print("ANALYSIS:")
print("="*60)
for block in response.content:
    if block.type == "text":
        print(block.text)""",
                "expected_output_contains": None,
            },
            {
                "type": "quiz",
                "title": "MCP Knowledge Check",
                "content": "Test your understanding of the Model Context Protocol.",
                "quiz_data": {
                    "pairs": [
                        {
                            "query": "Looking up a claim by ID in MCP",
                            "correct": "tool",
                            "explanation": "Looking up data is a tool call — it takes parameters and returns results."
                        },
                        {
                            "query": "Browsing all available claims",
                            "correct": "resource",
                            "explanation": "Browsing read-only data is a resource — accessed by URI like claims://all."
                        },
                        {
                            "query": "Running a fraud check on a claim",
                            "correct": "tool",
                            "explanation": "Fraud checks involve computation and parameters — that's a tool."
                        },
                        {
                            "query": "Getting the claims dashboard stats",
                            "correct": "resource",
                            "explanation": "Dashboard stats are read-only data — a resource at stats://dashboard."
                        },
                    ]
                },
            },
        ],
    },
]


def get_all_modules():
    return [
        {
            "id": m["id"],
            "title": m["title"],
            "subtitle": m["subtitle"],
            "icon": m["icon"],
            "estimated_time": m["estimated_time"],
            "step_count": len(m["steps"]),
        }
        for m in MODULES
    ]


def get_module(module_id: int):
    for m in MODULES:
        if m["id"] == module_id:
            return m
    return None
