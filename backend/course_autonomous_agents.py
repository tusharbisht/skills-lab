"""Course: Autonomous AI Agents — combining LangChain agents, MCP protocol,
and Claude tool use to build sophisticated agent systems."""

MODULES = [
    # ── Module 1: From Chains to Agents ─────────────────────────────────
    {
        "id": 1,
        "title": "From Chains to Agents",
        "subtitle": "When static pipelines aren't enough — let the LLM drive",
        "icon": "brain",
        "estimated_time": "30 min",
        "objectives": [
            "Understand the limitations of static chains and why agents exist",
            "Learn the ReAct pattern (Reasoning + Acting)",
            "Build a simple agent loop from scratch with tool selection",
            "Handle dynamic decision-making based on observations",
        ],
        "steps": [
            # Step 1 — concept
                        # Step 1 — interactive
            {
                "type": "interactive",
                "exercise_type": "agent_decision_demo",
                "title": "The Limitation of Static Chains",
                "content": """<h4>Chains are powerful — until they aren't</h4>
<p>A <strong>chain</strong> is a predetermined sequence of steps: retrieve → summarize → respond. It works great when you know the workflow in advance.</p>

<p>But what happens when the problem is <em>open-ended</em>?</p>

<p><strong>Try it yourself:</strong> A stolen vehicle claim just arrived. Walk through the investigation below — at each step, choose what an investigator should do next.</p>

<h4>Enter: Agents</h4>
<p>An <strong>agent</strong> is an LLM that decides what to do next based on observations. Instead of following a script, it <em>reasons</em> about each step.</p>

<p>The dominant pattern is <strong>ReAct</strong> (Reasoning + Acting):</p>
<pre style="background:#0d1117;padding:12px;border-radius:6px;color:#c9d1d9;">
Thought: I need to verify coverage first.
Action:  check_policy("POL-7721")
Observation: Theft IS covered. Deductible: $500.
Thought: Should check for fraud indicators.
Action:  check_fraud_risk("CLM-NEW")
Observation: Medium risk — flags detected.
Thought: Need more evidence before deciding.
Action:  request_documents(["police_report", "loan_statement"])
</pre>

<p>The key insight: <strong>the LLM chooses which tool to call and when to stop</strong>. It's a loop, not a pipeline.</p>""",
                "demo_data": {
                    "scenario": "A new claim just arrived: 'My car was stolen from the mall parking lot on Saturday night.' Your job: investigate and recommend a decision.",
                    "steps": [
                        {
                            "question": "What would you do first?",
                            "options": [
                                {"label": "Check if the policy covers theft", "correct": True, "explanation": "Smart first move — verify coverage before investigating further."},
                                {"label": "Approve the claim immediately", "correct": False, "explanation": "Too hasty — you haven't verified coverage, checked for fraud, or confirmed details."},
                                {"label": "Search for similar past claims", "correct": False, "explanation": "Useful later, but you should verify basic coverage first."},
                                {"label": "Deny the claim", "correct": False, "explanation": "No basis for denial — you haven't investigated yet."}
                            ],
                            "tool_used": "check_policy(POL-7721)",
                            "result": "Policy POL-7721: Auto Comprehensive — theft IS covered. Deductible: $500. Vehicle: 2022 Toyota Camry, value: $28,000."
                        },
                        {
                            "question": "Coverage confirmed. What next?",
                            "options": [
                                {"label": "Run a fraud risk check", "correct": True, "explanation": "Good — theft claims have higher fraud rates. Always check."},
                                {"label": "Approve the claim now", "correct": False, "explanation": "Still premature — haven't verified the theft or checked for red flags."},
                                {"label": "Ask for more documents", "correct": False, "explanation": "Not wrong, but a fraud check first helps you know WHAT to ask for."},
                                {"label": "Search police reports", "correct": False, "explanation": "Close — but run fraud check first to know what to look for in the police report."}
                            ],
                            "tool_used": "check_fraud_risk(CLM-NEW)",
                            "result": "[!] MEDIUM RISK -- Flags: (1) Claim filed 72hrs after alleged theft, (2) Vehicle loan balance exceeds current value by $4,000, (3) No police report attached."
                        },
                        {
                            "question": "Fraud flags detected. Now what?",
                            "options": [
                                {"label": "Request police report and investigate flags", "correct": True, "explanation": "Correct — the medium risk doesn't mean fraud, but you need to investigate the specific flags."},
                                {"label": "Deny the claim for fraud", "correct": False, "explanation": "Can't deny based on risk flags alone — that's a lawsuit waiting to happen."},
                                {"label": "Approve with reduced payout", "correct": False, "explanation": "No basis for reduction. Investigate first, then decide."},
                                {"label": "Ignore the flags and approve", "correct": False, "explanation": "Ignoring fraud flags is a compliance violation."}
                            ],
                            "tool_used": "request_documents(CLM-NEW, ['police_report', 'loan_statement'])",
                            "result": "Document request sent to policyholder. SLA: 5 business days. Claim status: PENDING INVESTIGATION."
                        }
                    ],
                    "insight": "You just made 3 decisions using 3 different tools. An AI agent does this same reasoning — but processes hundreds of claims simultaneously, 24/7, with consistent logic. That's the power of autonomous agents."
                },
            },
            # Step 2 — concept
            {
                "type": "concept",
                "title": "Agent Architecture Deep Dive",
                "content": """<h4>The Agent Loop</h4>
<p>Every agent follows the same core loop:</p>
<pre style="background:#0d1117;padding:12px;border-radius:6px;color:#c9d1d9;">
while not done:
    thought  = llm.reason(history)
    action   = llm.pick_tool(thought, available_tools)
    result   = execute(action)
    history.append(thought, action, result)
    if llm.should_stop(history):
        done = True
</pre>

<h4>Critical design decisions</h4>
<table style="width:100%;border-collapse:collapse;margin:12px 0;">
<tr style="border-bottom:1px solid #333;"><td style="padding:8px;"><strong>Tool selection</strong></td><td style="padding:8px;">How does the agent choose which tool? LLM picks from descriptions, or structured function calling.</td></tr>
<tr style="border-bottom:1px solid #333;"><td style="padding:8px;"><strong>Stopping condition</strong></td><td style="padding:8px;">When is the agent "done"? Max steps, confidence threshold, or explicit "final answer" token.</td></tr>
<tr style="border-bottom:1px solid #333;"><td style="padding:8px;"><strong>Error recovery</strong></td><td style="padding:8px;">What if a tool fails? Retry, try alternative tool, or escalate to human.</td></tr>
<tr style="border-bottom:1px solid #333;"><td style="padding:8px;"><strong>Memory</strong></td><td style="padding:8px;">How much history does the agent carry? Full transcript, summary, or sliding window.</td></tr>
</table>

<h4>Agent types</h4>
<ul>
<li><strong>Single-agent</strong> — one LLM with multiple tools. Simple, good for focused tasks.</li>
<li><strong>Multi-agent</strong> — multiple specialized LLMs coordinating. Better for complex workflows.</li>
<li><strong>Hierarchical</strong> — a "manager" agent delegates to "worker" agents. Best for large-scale systems.</li>
</ul>

<div style="background:#1a1a2e;padding:16px;border-radius:8px;border-left:4px solid #00d2ff;margin:12px 0;">
<strong>When to use agents vs chains:</strong><br/>
Use a <strong>chain</strong> when the workflow is predictable and steps are fixed.<br/>
Use an <strong>agent</strong> when the next step depends on the result of the current step, or the number of steps is unknown.
</div>""",
            },
            # Step 3 — code
            {
                "type": "code",
                "title": "Build a ReAct Agent from Scratch",
                "content": """<p>Let's build an agent with <strong>no frameworks</strong> — just a Python loop. The agent reasons about what tool to call, calls it, observes the result, and decides the next step.</p>
<p>This is the <em>exact same logic</em> that LangChain agents and Claude tool-use implement under the hood.</p>""",
                "code": """import json

# ── Available tools ──────────────────────────────────────────────────
def search_claims(query):
    \"\"\"Search the claims database by keyword.\"\"\"
    db = [
        {"id": "CLM-1001", "desc": "Car collision at intersection", "amount": 12000, "status": "open"},
        {"id": "CLM-1002", "desc": "Rear-end collision in parking lot", "amount": 5500, "status": "open"},
        {"id": "CLM-1003", "desc": "Water damage from burst pipe", "amount": 18000, "status": "closed"},
    ]
    return [c for c in db if any(w in c["desc"].lower() for w in query.lower().split())]

def get_policy(policy_id):
    \"\"\"Look up policy details by ID.\"\"\"
    policies = {"POL-500": {"holder": "Jane Smith", "type": "auto", "limit": 50000}}
    return policies.get(policy_id, {"error": "Policy not found"})

def calculate_payout(amount, deductible=1000):
    \"\"\"Calculate payout after deductible.\"\"\"
    return {"payout": amount - deductible, "deductible_applied": deductible}

tools = {
    "search_claims": {"fn": search_claims, "desc": "Search claims by keyword"},
    "get_policy":    {"fn": get_policy, "desc": "Look up policy details"},
    "calculate_payout": {"fn": calculate_payout, "desc": "Calculate payout after deductible"},
}

# ── Simulated ReAct agent loop ──────────────────────────────────────
question = "What collision claims are open for policy POL-500 and what would the total payout be?"
print(f"User: {question}\\n")

# Step 1: Search for collision claims
print("Thought: I need to find collision claims first.")
results = search_claims("collision")
print(f"Action: search_claims('collision')")
print(f"Observation: Found {len(results)} claims: {json.dumps(results, indent=2)}\\n")

# Step 2: Check the policy
print("Thought: Let me verify the policy details.")
policy = get_policy("POL-500")
print(f"Action: get_policy('POL-500')")
print(f"Observation: {json.dumps(policy)}\\n")

# Step 3: Calculate total payout for open claims
total = sum(c["amount"] for c in results if c["status"] == "open")
print(f"Thought: Total open collision claims = ${total}. Let me calculate payout.")
payout = calculate_payout(total)
print(f"Action: calculate_payout({total})")
print(f"Observation: {json.dumps(payout)}\\n")

print(f"Answer: There are 2 open collision claims totaling ${total}. "
      f"After the ${payout['deductible_applied']} deductible, the payout would be ${payout['payout']}.")""",
                "expected_output": "Answer: There are 2 open collision claims totaling $17500. After the $1000 deductible, the payout would be $16500.",
            },
            # Step 4 — exercise
            {
                "type": "exercise",
                "exercise_type": "code_exercise",
                "title": "Add Fraud Detection to the Agent",
                "content": """<h4>Your task</h4>
<p>Extend the agent with a new tool called <code>check_fraud_score</code> that takes a claim ID and returns a fraud score (0-100). If the score is above 70, the agent should <strong>flag the claim and halt processing</strong> instead of calculating a payout.</p>
<ul>
<li>Add the <code>check_fraud_score</code> tool</li>
<li>After searching for claims, check each open claim's fraud score</li>
<li>If any score &gt; 70, print a flag message and stop</li>
<li>Otherwise, proceed with payout calculation</li>
</ul>""",
                "code": """import json

def search_claims(query):
    db = [
        {"id": "CLM-1001", "desc": "Car collision at intersection", "amount": 12000, "status": "open"},
        {"id": "CLM-1002", "desc": "Rear-end collision in parking lot", "amount": 5500, "status": "open"},
    ]
    return [c for c in db if any(w in c["desc"].lower() for w in query.lower().split())]

def calculate_payout(amount, deductible=1000):
    return {"payout": amount - deductible, "deductible_applied": deductible}

# TODO: Add check_fraud_score(claim_id) tool
# It should return a dict with "claim_id" and "fraud_score"
# Use simulated data: CLM-1001 → score 85, CLM-1002 → score 25

# TODO: Run the agent loop
# 1. Search for "collision" claims
# 2. For each open claim, check fraud score
# 3. If any fraud score > 70, print that the agent flags it and halts
# 4. Otherwise, calculate payout

print("--- Agent Fraud Detection Exercise ---")
# Your code here
""",
                "validation": {
                    "type": "output_contains",
                    "expected": ["fraud", "agent"],
                },
                "hints": [
                    "Define check_fraud_score with a dict mapping claim IDs to scores: {'CLM-1001': 85, 'CLM-1002': 25}",
                    "After searching, loop through results and call check_fraud_score on each",
                    "Use an if-statement: if score > 70, print a message with 'fraud' and 'agent' in it, then break",
                ],
            },
        ],
    },
    # ── Module 2: Multi-Agent Systems ───────────────────────────────────
    {
        "id": 2,
        "title": "Multi-Agent Systems",
        "subtitle": "Specialized agents working together on complex problems",
        "icon": "users",
        "estimated_time": "35 min",
        "objectives": [
            "Understand why single agents hit limits on complex workflows",
            "Learn multi-agent patterns: supervisor, pipeline, debate",
            "Build a 3-agent pipeline with message passing",
            "Design parallel agent execution with veto capabilities",
        ],
        "steps": [
            # Step 1 — concept
            {
                "type": "concept",
                "title": "Why Multi-Agent?",
                "content": """<h4>Single agents hit a ceiling</h4>
<p>Give one agent too many tools and responsibilities and it starts to struggle:</p>
<ul>
<li><strong>Context overload</strong> — too many tool descriptions, too much history, the LLM loses focus</li>
<li><strong>Conflicting responsibilities</strong> — an agent asked to "be thorough" AND "be fast" makes bad tradeoffs</li>
<li><strong>No specialization</strong> — a generalist agent is mediocre at everything</li>
</ul>

<h4>Multi-agent patterns</h4>
<table style="width:100%;border-collapse:collapse;margin:12px 0;">
<tr style="border-bottom:1px solid #333;">
<td style="padding:8px;"><strong>Supervisor</strong></td>
<td style="padding:8px;">One "boss" agent delegates tasks to specialized workers. The boss decides who does what and synthesizes results.</td>
</tr>
<tr style="border-bottom:1px solid #333;">
<td style="padding:8px;"><strong>Pipeline</strong></td>
<td style="padding:8px;">Agents execute sequentially — each one's output becomes the next one's input. Like an assembly line.</td>
</tr>
<tr style="border-bottom:1px solid #333;">
<td style="padding:8px;"><strong>Debate</strong></td>
<td style="padding:8px;">Multiple agents argue different positions, then a judge agent picks the best answer. Great for high-stakes decisions.</td>
</tr>
</table>

<div style="background:#1a1a2e;padding:16px;border-radius:8px;border-left:4px solid #e94560;margin:12px 0;">
<strong>Insurance pipeline example:</strong>
<pre style="background:#0d1117;padding:12px;border-radius:6px;color:#c9d1d9;margin-top:8px;">
Claim comes in
    │
    ▼
┌──────────────┐    ┌───────────────────┐    ┌──────────────────┐
│ Triage Agent │───▶│ Investigation     │───▶│ Decision Agent   │
│ • Classifies │    │ Agent             │    │ • Approve/deny   │
│ • Prioritizes│    │ • Gathers evidence│    │ • Calculate pay  │
│ • Routes     │    │ • Checks policy   │    │ • Set follow-up  │
└──────────────┘    └───────────────────┘    └──────────────────┘
</pre>
Each agent has <em>different tools</em> and <em>different instructions</em>. The Triage Agent doesn't need payout tools. The Decision Agent doesn't need search tools.
</div>

<p>The key benefit: each agent is <strong>focused and expert</strong> at its specific task.</p>""",
            },
            # Step 2 — code
            {
                "type": "code",
                "title": "Build a 3-Agent Pipeline",
                "content": """<p>We'll build a claims processing pipeline with three agents that pass messages to each other. Each agent has its own tools and responsibilities.</p>""",
                "code": """import json

# ── Shared message bus ───────────────────────────────────────────────
pipeline_messages = []

def send_message(from_agent, to_agent, content):
    \"\"\"Send a message between agents.\"\"\"
    msg = {"from": from_agent, "to": to_agent, "content": content}
    pipeline_messages.append(msg)
    print(f"  [{from_agent} -> {to_agent}]: {json.dumps(content)}")
    return msg

# ── Agent 1: Triage Agent ───────────────────────────────────────────
def triage_agent(claim):
    \"\"\"Classify and prioritize incoming claims.\"\"\"
    print("\\n=== TRIAGE AGENT ===")
    print(f"Thought: Incoming claim — let me classify it.")

    # Classification logic
    category = "auto" if any(w in claim["desc"].lower() for w in ["car", "collision", "vehicle"]) else "property"
    priority = "high" if claim["amount"] > 10000 else "standard"

    result = {
        "claim_id": claim["id"],
        "category": category,
        "priority": priority,
        "amount": claim["amount"],
        "desc": claim["desc"],
    }
    print(f"Action: Classified as {category}/{priority}")
    send_message("triage_agent", "investigation_agent", result)
    return result

# ── Agent 2: Investigation Agent ────────────────────────────────────
def investigation_agent():
    \"\"\"Gather evidence and verify claim details.\"\"\"
    print("\\n=== INVESTIGATION AGENT ===")

    # Get the message from triage
    msg = [m for m in pipeline_messages if m["to"] == "investigation_agent"][-1]
    claim_data = msg["content"]
    print(f"Thought: Received {claim_data['claim_id']} — {claim_data['priority']} priority. Let me investigate.")

    # Simulated investigation tools
    policy_db = {"CLM-1001": {"policy": "POL-500", "holder": "Jane Smith", "limit": 50000, "active": True}}
    history_db = {"CLM-1001": {"prior_claims": 2, "prior_total": 8000}}

    policy = policy_db.get(claim_data["claim_id"], {"error": "No policy found"})
    history = history_db.get(claim_data["claim_id"], {"prior_claims": 0})

    print(f"Action: lookup_policy -> {json.dumps(policy)}")
    print(f"Action: check_history -> {json.dumps(history)}")

    evidence = {
        "claim_id": claim_data["claim_id"],
        "category": claim_data["category"],
        "amount": claim_data["amount"],
        "policy": policy,
        "claim_history": history,
        "risk_flags": [],
    }

    if history.get("prior_claims", 0) > 3:
        evidence["risk_flags"].append("frequent_claimant")
    if claim_data["amount"] > policy.get("limit", float("inf")) * 0.5:
        evidence["risk_flags"].append("high_value_relative_to_limit")

    print(f"Observation: Risk flags = {evidence['risk_flags']}")
    send_message("investigation_agent", "decision_agent", evidence)
    return evidence

# ── Agent 3: Decision Agent ─────────────────────────────────────────
def decision_agent():
    \"\"\"Make final recommendation on the claim.\"\"\"
    print("\\n=== DECISION AGENT ===")

    msg = [m for m in pipeline_messages if m["to"] == "decision_agent"][-1]
    evidence = msg["content"]
    print(f"Thought: Reviewing evidence for {evidence['claim_id']}.")

    # Decision logic
    if evidence["risk_flags"]:
        decision = "flagged_for_review"
        payout = 0
        reason = f"Risk flags detected: {evidence['risk_flags']}"
    elif not evidence["policy"].get("active", False):
        decision = "denied"
        payout = 0
        reason = "Policy is not active"
    else:
        decision = "approved"
        deductible = 1000
        payout = evidence["amount"] - deductible
        reason = f"Claim within policy limits. Payout: ${payout} (after ${deductible} deductible)"

    result = {
        "claim_id": evidence["claim_id"],
        "decision": decision,
        "payout": payout,
        "reason": reason,
    }
    print(f"Action: Final decision — {decision}")
    print(f"Observation: {reason}")
    return result

# ── Run the pipeline ────────────────────────────────────────────────
claim = {"id": "CLM-1001", "desc": "Car collision at intersection", "amount": 12000}
print(f"Incoming claim: {json.dumps(claim)}")

triage_agent(claim)
investigation_agent()
final = decision_agent()

print(f"\\n{'='*50}")
print(f"PIPELINE RESULT: {json.dumps(final, indent=2)}")
print(f"Messages exchanged: {len(pipeline_messages)}")""",
                "expected_output": "PIPELINE RESULT:",
            },
            # Step 3 — exercise
            {
                "type": "exercise",
                "exercise_type": "code_exercise",
                "title": "Add a Parallel Fraud Detection Agent",
                "content": """<h4>Your task</h4>
<p>Add a 4th agent — a <strong>Fraud Detection Agent</strong> — that runs in parallel with the Investigation Agent. The Fraud Detection Agent performs its own checks (e.g., checking claim patterns, verifying details). If it detects fraud, it can <strong>veto</strong> the Decision Agent's recommendation.</p>

<p>Requirements:</p>
<ul>
<li>Create a <code>fraud_detection_agent()</code> that reads the triage message and runs a <code>fraud_check</code></li>
<li>It should send a message to the Decision Agent with a fraud verdict</li>
<li>The Decision Agent should check <em>both</em> the investigation results AND the fraud verdict</li>
<li>If fraud is detected, the decision should be "denied" regardless of other evidence</li>
<li>Print how many agents participated in the pipeline</li>
</ul>""",
                "code": """import json

pipeline_messages = []

def send_message(from_agent, to_agent, content):
    msg = {"from": from_agent, "to": to_agent, "content": content}
    pipeline_messages.append(msg)
    print(f"  [{from_agent} -> {to_agent}]: {json.dumps(content)}")
    return msg

def triage_agent(claim):
    print("\\n=== TRIAGE AGENT ===")
    category = "auto" if "collision" in claim["desc"].lower() else "property"
    priority = "high" if claim["amount"] > 10000 else "standard"
    result = {"claim_id": claim["id"], "category": category, "priority": priority,
              "amount": claim["amount"], "desc": claim["desc"]}
    send_message("triage_agent", "investigation_agent", result)
    send_message("triage_agent", "fraud_detection_agent", result)
    return result

def investigation_agent():
    print("\\n=== INVESTIGATION AGENT ===")
    msg = [m for m in pipeline_messages if m["to"] == "investigation_agent"][-1]
    claim_data = msg["content"]
    evidence = {"claim_id": claim_data["claim_id"], "amount": claim_data["amount"],
                "policy_active": True, "risk_flags": []}
    send_message("investigation_agent", "decision_agent", evidence)
    return evidence

# TODO: Implement fraud_detection_agent()
# It should:
# 1. Read the triage message addressed to "fraud_detection_agent"
# 2. Run a fraud_check (simulate: CLM-1001 has fraud_score 82)
# 3. Send a message to "decision_agent" with the fraud verdict

# TODO: Modify decision_agent to check both investigation AND fraud messages
# If fraud_check verdict is "fraud_detected", deny the claim

agents = ["triage_agent", "investigation_agent", "decision_agent"]  # TODO: add fraud agent

claim = {"id": "CLM-1001", "desc": "Car collision at intersection", "amount": 12000}
print(f"Incoming claim: {json.dumps(claim)}")

triage_agent(claim)
investigation_agent()
# TODO: Run fraud_detection_agent() in parallel
# TODO: Run decision_agent() that considers both results

print(f"\\nTotal agents in pipeline: {len(agents)}")
""",
                "validation": {
                    "type": "output_contains",
                    "expected": ["agents", "fraud_check"],
                },
                "hints": [
                    "Create fraud_detection_agent() that reads messages where 'to' == 'fraud_detection_agent'",
                    "Simulate fraud scores with a dict: {'CLM-1001': 82} — score > 70 means fraud_detected",
                    "In decision_agent, filter pipeline_messages for messages from 'fraud_detection_agent' to 'decision_agent'",
                    "Add 'fraud_detection_agent' to the agents list and print the count",
                ],
            },
        ],
    },
    # ── Module 3: Tool Integration with MCP ─────────────────────────────
    {
        "id": 3,
        "title": "Tool Integration with MCP",
        "subtitle": "Standardized tool discovery and execution for agents",
        "icon": "plug",
        "estimated_time": "30 min",
        "objectives": [
            "Understand MCP as a standard protocol for exposing tools to AI agents",
            "Build an MCP-compatible tool server with JSON-RPC",
            "Connect an agent to discover and use MCP tools dynamically",
            "Combine MCP resources and tools in a single agent",
        ],
        "steps": [
            # Step 1 — concept
            {
                "type": "concept",
                "title": "MCP — The Standard for Agent Tools",
                "content": """<h4>The tool integration problem</h4>
<p>Every agent framework defines tools differently:</p>
<ul>
<li>LangChain has <code>@tool</code> decorators</li>
<li>Claude has JSON schema tool definitions</li>
<li>OpenAI has function calling specs</li>
</ul>
<p>If you build a useful tool (say, "search insurance claims"), you have to rewrite it for each framework.</p>

<h4>MCP (Model Context Protocol) solves this</h4>
<p><strong>MCP</strong> is an open standard — a universal way to expose tools to AI agents. Think of it like USB for AI tools:</p>

<div style="background:#1a1a2e;padding:16px;border-radius:8px;border-left:4px solid #00d2ff;margin:12px 0;">
<pre style="background:#0d1117;padding:12px;border-radius:6px;color:#c9d1d9;">
┌──────────────┐         ┌──────────────┐
│   AI Agent   │◄──MCP──▶│  Tool Server │
│ (any framework)│        │ (your tools) │
└──────────────┘         └──────────────┘
        │                        │
   JSON-RPC request         JSON-RPC response
   "tools/list"             {tools: [...]}
   "tools/call"             {result: ...}
</pre>
</div>

<h4>Why MCP over custom tool definitions?</h4>
<table style="width:100%;border-collapse:collapse;margin:12px 0;">
<tr style="border-bottom:1px solid #333;"><td style="padding:8px;"><strong>Standardized</strong></td><td style="padding:8px;">One protocol — any agent can connect to any MCP server</td></tr>
<tr style="border-bottom:1px solid #333;"><td style="padding:8px;"><strong>Discoverable</strong></td><td style="padding:8px;">Agents can ask "what tools do you have?" at runtime</td></tr>
<tr style="border-bottom:1px solid #333;"><td style="padding:8px;"><strong>Composable</strong></td><td style="padding:8px;">Plug in multiple servers — claims tools + email tools + calendar tools</td></tr>
<tr style="border-bottom:1px solid #333;"><td style="padding:8px;"><strong>Decoupled</strong></td><td style="padding:8px;">Update tools without changing agent code</td></tr>
</table>

<p>MCP also supports <strong>resources</strong> — read-only data the agent can access (like a database summary or a configuration file) — alongside tools.</p>

<p>An agent connected to MCP can <strong>dynamically discover and use new tools without code changes</strong>. Add a new MCP server, and the agent can use it immediately.</p>""",
            },
            # Step 2 — code
            {
                "type": "code",
                "title": "Build an MCP-Compatible Tool Server",
                "content": """<p>We'll build a simplified MCP server that exposes insurance tools using the <strong>JSON-RPC 2.0</strong> protocol — the same protocol real MCP servers use.</p>""",
                "code": """import json

# ── MCP Tool Server ──────────────────────────────────────────────────

class MCPToolServer:
    \"\"\"A simplified MCP-compatible tool server using JSON-RPC 2.0.\"\"\"

    def __init__(self, name, version="1.0.0"):
        self.name = name
        self.version = version
        self._tools = {}
        self._resources = {}

    def register_tool(self, name, description, input_schema, handler):
        \"\"\"Register a tool with the MCP server.\"\"\"
        self._tools[name] = {
            "name": name,
            "description": description,
            "inputSchema": input_schema,
            "handler": handler,
        }

    def register_resource(self, uri, name, description, content_fn):
        \"\"\"Register a resource with the MCP server.\"\"\"
        self._resources[uri] = {
            "uri": uri,
            "name": name,
            "description": description,
            "content_fn": content_fn,
        }

    def handle_request(self, request_json):
        \"\"\"Handle an incoming JSON-RPC 2.0 request.\"\"\"
        req = json.loads(request_json) if isinstance(request_json, str) else request_json
        method = req.get("method")
        req_id = req.get("id")

        if method == "initialize":
            return self._respond(req_id, {
                "protocolVersion": "2024-11-05",
                "serverInfo": {"name": self.name, "version": self.version},
                "capabilities": {"tools": {}, "resources": {}},
            })
        elif method == "tools/list":
            tools = [{"name": t["name"], "description": t["description"],
                       "inputSchema": t["inputSchema"]} for t in self._tools.values()]
            return self._respond(req_id, {"tools": tools})
        elif method == "tools/call":
            tool_name = req["params"]["name"]
            args = req["params"].get("arguments", {})
            if tool_name not in self._tools:
                return self._error(req_id, -32602, f"Unknown tool: {tool_name}")
            result = self._tools[tool_name]["handler"](**args)
            return self._respond(req_id, {"content": [{"type": "text", "text": json.dumps(result)}]})
        elif method == "resources/list":
            resources = [{"uri": r["uri"], "name": r["name"],
                          "description": r["description"]} for r in self._resources.values()]
            return self._respond(req_id, {"resources": resources})
        elif method == "resources/read":
            uri = req["params"]["uri"]
            if uri not in self._resources:
                return self._error(req_id, -32602, f"Unknown resource: {uri}")
            content = self._resources[uri]["content_fn"]()
            return self._respond(req_id, {"contents": [{"uri": uri, "text": content}]})
        else:
            return self._error(req_id, -32601, f"Method not found: {method}")

    def _respond(self, req_id, result):
        return {"jsonrpc": "2.0", "id": req_id, "result": result}

    def _error(self, req_id, code, message):
        return {"jsonrpc": "2.0", "id": req_id, "error": {"code": code, "message": message}}


# ── Register insurance tools ────────────────────────────────────────

server = MCPToolServer("insurance-tools")

def search_claims(query):
    db = [
        {"id": "CLM-1001", "desc": "Car collision at intersection", "amount": 12000, "status": "open"},
        {"id": "CLM-1002", "desc": "Water damage from burst pipe", "amount": 18000, "status": "closed"},
    ]
    return [c for c in db if any(w in c["desc"].lower() for w in query.lower().split())]

def get_policy(policy_id):
    policies = {"POL-500": {"holder": "Jane Smith", "type": "auto", "limit": 50000}}
    return policies.get(policy_id, {"error": "Policy not found"})

def calculate_payout(amount, deductible=1000):
    return {"payout": amount - deductible, "deductible_applied": deductible}

server.register_tool("search_claims", "Search insurance claims by keyword",
    {"type": "object", "properties": {"query": {"type": "string"}}, "required": ["query"]},
    search_claims)

server.register_tool("get_policy", "Look up policy details by ID",
    {"type": "object", "properties": {"policy_id": {"type": "string"}}, "required": ["policy_id"]},
    get_policy)

server.register_tool("calculate_payout", "Calculate payout after deductible",
    {"type": "object", "properties": {"amount": {"type": "number"}, "deductible": {"type": "number"}},
     "required": ["amount"]},
    calculate_payout)


# ── Test the server with JSON-RPC requests ──────────────────────────

print("=== MCP Tool Server Demo ===\\n")

# Initialize
resp = server.handle_request({"jsonrpc": "2.0", "method": "initialize", "id": 1})
print(f"Initialize: {resp['result']['serverInfo']['name']} v{resp['result']['serverInfo']['version']}")

# List tools
resp = server.handle_request({"jsonrpc": "2.0", "method": "tools/list", "id": 2})
print(f"\\nAvailable tools ({len(resp['result']['tools'])}):")
for tool in resp["result"]["tools"]:
    print(f"  - {tool['name']}: {tool['description']}")

# Call a tool
resp = server.handle_request({"jsonrpc": "2.0", "method": "tools/call", "id": 3,
    "params": {"name": "search_claims", "arguments": {"query": "collision"}}})
print(f"\\nSearch results: {resp['result']['content'][0]['text']}")

resp = server.handle_request({"jsonrpc": "2.0", "method": "tools/call", "id": 4,
    "params": {"name": "calculate_payout", "arguments": {"amount": 12000}}})
print(f"Payout calc: {resp['result']['content'][0]['text']}")

print("\\nMCP server is working! Any agent can now connect and use these tools.")""",
                "expected_output": "MCP server is working!",
            },
            # Step 3 — code
            {
                "type": "code",
                "title": "Connect an Agent to the MCP Server",
                "content": """<p>Now let's build an agent that <strong>discovers</strong> available tools from the MCP server and uses them dynamically. The agent doesn't know what tools exist ahead of time — it asks the server.</p>""",
                "code": """import json

# ── Reuse the MCP server from the previous step ─────────────────────

class MCPToolServer:
    def __init__(self, name, version="1.0.0"):
        self.name = name
        self.version = version
        self._tools = {}

    def register_tool(self, name, description, input_schema, handler):
        self._tools[name] = {"name": name, "description": description,
                              "inputSchema": input_schema, "handler": handler}

    def handle_request(self, request):
        req = json.loads(request) if isinstance(request, str) else request
        method = req.get("method")
        req_id = req.get("id")
        if method == "tools/list":
            tools = [{"name": t["name"], "description": t["description"],
                       "inputSchema": t["inputSchema"]} for t in self._tools.values()]
            return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": tools}}
        elif method == "tools/call":
            tool_name = req["params"]["name"]
            args = req["params"].get("arguments", {})
            if tool_name not in self._tools:
                return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32602, "message": f"Unknown tool: {tool_name}"}}
            result = self._tools[tool_name]["handler"](**args)
            return {"jsonrpc": "2.0", "id": req_id, "result": {"content": [{"type": "text", "text": json.dumps(result)}]}}


# ── Set up server with tools ─────────────────────────────────────────

server = MCPToolServer("insurance-tools")

server.register_tool("search_claims", "Search insurance claims by keyword",
    {"type": "object", "properties": {"query": {"type": "string"}}, "required": ["query"]},
    lambda query: [c for c in [
        {"id": "CLM-1001", "desc": "Car collision at intersection", "amount": 12000, "status": "open"},
        {"id": "CLM-1002", "desc": "Water damage from burst pipe", "amount": 18000, "status": "closed"},
    ] if any(w in c["desc"].lower() for w in query.lower().split())])

server.register_tool("get_policy", "Look up policy details by ID",
    {"type": "object", "properties": {"policy_id": {"type": "string"}}, "required": ["policy_id"]},
    lambda policy_id: {"POL-500": {"holder": "Jane Smith", "type": "auto", "limit": 50000}}.get(policy_id, {"error": "Not found"}))

server.register_tool("calculate_payout", "Calculate payout after deductible",
    {"type": "object", "properties": {"amount": {"type": "number"}}, "required": ["amount"]},
    lambda amount, deductible=1000: {"payout": amount - deductible, "deductible_applied": deductible})


# ── MCP-Connected Agent ──────────────────────────────────────────────

class MCPAgent:
    \"\"\"An agent that discovers and uses tools from an MCP server.\"\"\"

    def __init__(self, mcp_server):
        self.server = mcp_server
        self.available_tools = []
        self.call_id = 0

    def _next_id(self):
        self.call_id += 1
        return self.call_id

    def discover_tools(self):
        \"\"\"Ask the MCP server what tools are available.\"\"\"
        resp = self.server.handle_request({
            "jsonrpc": "2.0", "method": "tools/list", "id": self._next_id()
        })
        self.available_tools = resp["result"]["tools"]
        print(f"Agent discovered {len(self.available_tools)} tools:")
        for t in self.available_tools:
            print(f"  - {t['name']}: {t['description']}")
        return self.available_tools

    def call_tool(self, tool_name, arguments):
        \"\"\"Call a tool on the MCP server.\"\"\"
        resp = self.server.handle_request({
            "jsonrpc": "2.0", "method": "tools/call", "id": self._next_id(),
            "params": {"name": tool_name, "arguments": arguments}
        })
        if "error" in resp:
            return {"error": resp["error"]["message"]}
        return json.loads(resp["result"]["content"][0]["text"])

    def select_tool(self, task_description):
        \"\"\"Simulate LLM tool selection based on task description.\"\"\"
        keywords = {
            "search_claims": ["search", "find", "claims", "look up claims"],
            "get_policy": ["policy", "policyholder", "coverage"],
            "calculate_payout": ["payout", "calculate", "deductible", "payment"],
        }
        for tool_name, kws in keywords.items():
            if any(kw in task_description.lower() for kw in kws):
                return tool_name
        return None

    def run(self, question):
        \"\"\"Run the agent on a question.\"\"\"
        print(f"\\nQuestion: {question}")
        print("-" * 50)

        # Step 1: Discover tools
        self.discover_tools()

        # Step 2: Agent reasoning loop
        tasks = [
            "Search for collision claims",
            "Get policy details for POL-500",
            "Calculate payout for the claim amount of 12000",
        ]

        results = {}
        for task in tasks:
            tool = self.select_tool(task)
            if tool:
                print(f"\\nThought: {task}")
                print(f"Action: {tool}")

                if tool == "search_claims":
                    result = self.call_tool(tool, {"query": "collision"})
                elif tool == "get_policy":
                    result = self.call_tool(tool, {"policy_id": "POL-500"})
                elif tool == "calculate_payout":
                    result = self.call_tool(tool, {"amount": 12000})
                else:
                    result = {"error": "Unknown args"}

                print(f"Observation: {json.dumps(result)}")
                results[tool] = result

        print(f"\\nAgent completed. Tools called: {list(results.keys())}")
        return results


# ── Run it ───────────────────────────────────────────────────────────

agent = MCPAgent(server)
results = agent.run("What collision claims exist and what's the payout for POL-500?")
print(f"\\nFinal results: {len(results)} tool calls via MCP protocol")""",
                "expected_output": "tool calls via MCP protocol",
            },
            # Step 4 — exercise
            {
                "type": "exercise",
                "exercise_type": "code_exercise",
                "title": "MCP Resources + Tools Agent",
                "content": """<h4>Your task</h4>
<p>MCP servers can expose <strong>resources</strong> (read-only data) alongside tools. Build an agent that uses both.</p>

<p>Requirements:</p>
<ul>
<li>Add a <code>register_resource</code> method to the MCP server (uri, name, description, content)</li>
<li>Register a resource <code>claims://summary</code> that returns a summary of the claims database</li>
<li>Handle <code>resources/list</code> and <code>resources/read</code> methods in the server</li>
<li>Build an agent that first reads the mcp resource to understand the data, then uses tools</li>
<li>Print "mcp" and "resource" somewhere in the output</li>
</ul>""",
                "code": """import json

class MCPToolServer:
    def __init__(self, name):
        self.name = name
        self._tools = {}
        # TODO: Add self._resources = {}

    def register_tool(self, name, description, input_schema, handler):
        self._tools[name] = {"name": name, "description": description,
                              "inputSchema": input_schema, "handler": handler}

    # TODO: Add register_resource(self, uri, name, description, content)
    # TODO: Handle "resources/list" and "resources/read" in handle_request

    def handle_request(self, request):
        req = json.loads(request) if isinstance(request, str) else request
        method = req.get("method")
        req_id = req.get("id")
        if method == "tools/list":
            tools = [{"name": t["name"], "description": t["description"]}
                     for t in self._tools.values()]
            return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": tools}}
        elif method == "tools/call":
            t = self._tools[req["params"]["name"]]
            result = t["handler"](**req["params"].get("arguments", {}))
            return {"jsonrpc": "2.0", "id": req_id,
                    "result": {"content": [{"type": "text", "text": json.dumps(result)}]}}
        # TODO: Handle resources/list and resources/read
        return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": "Not found"}}

server = MCPToolServer("insurance-mcp")

server.register_tool("search_claims", "Search claims", {},
    lambda query="": [{"id": "CLM-1001", "amount": 12000}])

# TODO: Register a resource with uri="claims://summary"
# Content: "Claims DB: 3 total, 2 open, 1 closed. Total value: $35,500"

# TODO: Build an agent that:
# 1. Lists available resources via resources/list
# 2. Reads the claims://summary resource
# 3. Uses the search_claims tool
# 4. Prints "mcp" and "resource" in the output

print("--- MCP Resource + Tool Agent ---")
# Your code here
""",
                "validation": {
                    "type": "output_contains",
                    "expected": ["mcp", "resource"],
                },
                "hints": [
                    "Add self._resources = {} in __init__ and a register_resource method that stores {uri, name, description, content}",
                    "For resources/list, return a list of {uri, name, description} objects",
                    "For resources/read, look up the uri in self._resources and return the content",
                    "The agent should call resources/list, then resources/read with the uri, then use tools",
                ],
            },
        ],
    },
    # ── Module 4: Production Agent Patterns ─────────────────────────────
    {
        "id": 4,
        "title": "Production Agent Patterns",
        "subtitle": "Guardrails, observability, and human escalation",
        "icon": "shield",
        "estimated_time": "30 min",
        "objectives": [
            "Add guardrails to prevent runaway agents — budget limits, action approval",
            "Build observability into agent systems — trace every step",
            "Implement error recovery with retry, fallback, and human escalation",
            "Design cost-effective agent systems with token budgets",
        ],
        "steps": [
            # Step 1 — concept
            {
                "type": "concept",
                "title": "Making Agents Production-Ready",
                "content": """<h4>Agents in production are scary</h4>
<p>A demo agent that loops 3 times is fun. A production agent that loops 300 times, calls expensive APIs, and approves $100K payouts is <em>terrifying</em>. You need guardrails.</p>

<h4>The four pillars of production agents</h4>

<div style="background:#1a1a2e;padding:16px;border-radius:8px;border-left:4px solid #e94560;margin:12px 0;">
<strong>1. Guardrails</strong> — prevent the agent from going off the rails
<ul>
<li><strong>Token/cost budget</strong> — hard cap on how much the agent can spend</li>
<li><strong>Step limit</strong> — max number of reasoning steps (prevent infinite loops)</li>
<li><strong>Action approval</strong> — high-stakes actions require human approval</li>
<li><strong>Output validation</strong> — check agent outputs before acting on them</li>
</ul>
</div>

<div style="background:#1a1a2e;padding:16px;border-radius:8px;border-left:4px solid #00d2ff;margin:12px 0;">
<strong>2. Observability</strong> — see exactly what the agent is doing
<ul>
<li><strong>Step tracing</strong> — log every thought, action, and observation</li>
<li><strong>Token counting</strong> — track costs per step and per run</li>
<li><strong>Latency tracking</strong> — identify slow tools</li>
<li><strong>Decision audit trail</strong> — why did the agent choose this tool?</li>
</ul>
</div>

<div style="background:#1a1a2e;padding:16px;border-radius:8px;border-left:4px solid #ffd700;margin:12px 0;">
<strong>3. Error Recovery</strong> — handle failures gracefully
<ul>
<li><strong>Retry</strong> — transient failures get retried with backoff</li>
<li><strong>Fallback</strong> — if tool A fails, try tool B</li>
<li><strong>Escalate</strong> — if the agent is stuck, hand off to a human</li>
<li><strong>Graceful degradation</strong> — partial results are better than no results</li>
</ul>
</div>

<div style="background:#1a1a2e;padding:16px;border-radius:8px;border-left:4px solid #00ff88;margin:12px 0;">
<strong>4. Cost Control</strong> — agents can be expensive
<ul>
<li><strong>Model routing</strong> — use cheap models for easy steps, expensive for hard ones</li>
<li><strong>Caching</strong> — don't re-call tools with the same input</li>
<li><strong>Early termination</strong> — if the agent already has a good answer, stop</li>
</ul>
</div>

<p>In the next step, we'll build all of these into a real agent.</p>""",
            },
            # Step 2 — code
            {
                "type": "code",
                "title": "Build a Production Agent with Guardrails",
                "content": """<p>This agent has <strong>token budget tracking</strong>, <strong>action approval for high-stakes decisions</strong>, <strong>step limits</strong>, and <strong>automatic human escalation</strong> when confidence is low.</p>""",
                "code": """import json
from datetime import datetime

# ── Production Agent Framework ───────────────────────────────────────

class AgentTrace:
    \"\"\"Records every step the agent takes for observability.\"\"\"

    def __init__(self):
        self.steps = []
        self.start_time = datetime.now()

    def log(self, step_type, detail):
        entry = {
            "step": len(self.steps) + 1,
            "type": step_type,
            "detail": detail,
            "timestamp": datetime.now().isoformat(),
        }
        self.steps.append(entry)
        return entry

    def summary(self):
        return {
            "total_steps": len(self.steps),
            "types": {t: sum(1 for s in self.steps if s["type"] == t)
                      for t in set(s["type"] for s in self.steps)},
        }


class GuardrailAgent:
    \"\"\"An agent with production-grade guardrails.\"\"\"

    def __init__(self, name, token_budget=10000, max_steps=20,
                 approval_threshold=25000):
        self.name = name
        self.token_budget = token_budget
        self.tokens_used = 0
        self.max_steps = max_steps
        self.current_step = 0
        self.approval_threshold = approval_threshold  # $ amount requiring approval
        self.trace = AgentTrace()
        self.tools = {}
        self.tool_cache = {}
        self.escalated = False

    def register_tool(self, name, fn, cost_tokens=100, requires_approval=False):
        self.tools[name] = {
            "fn": fn,
            "cost_tokens": cost_tokens,
            "requires_approval": requires_approval,
        }

    def _check_budget(self, tool_name):
        cost = self.tools[tool_name]["cost_tokens"]
        if self.tokens_used + cost > self.token_budget:
            self.trace.log("guardrail", f"BUDGET EXCEEDED — cannot call {tool_name}")
            return False
        return True

    def _check_step_limit(self):
        if self.current_step >= self.max_steps:
            self.trace.log("guardrail", "MAX STEPS REACHED — stopping agent")
            return False
        return True

    def _check_approval(self, tool_name, args):
        \"\"\"Check if this action needs human approval.\"\"\"
        tool = self.tools[tool_name]
        if tool["requires_approval"]:
            amount = args.get("amount", 0)
            if amount > self.approval_threshold:
                self.trace.log("guardrail",
                    f"ACTION REQUIRES APPROVAL: {tool_name} with amount ${amount}")
                return False  # Would wait for human approval in production
        return True

    def call_tool(self, tool_name, args=None):
        \"\"\"Call a tool with all guardrails applied.\"\"\"
        args = args or {}
        self.current_step += 1

        # Guardrail 1: Step limit
        if not self._check_step_limit():
            return {"error": "Max steps exceeded", "escalate": True}

        # Guardrail 2: Budget
        if not self._check_budget(tool_name):
            return {"error": "Token budget exceeded", "escalate": True}

        # Guardrail 3: Approval
        if not self._check_approval(tool_name, args):
            return {"error": "Requires human approval", "needs_approval": True}

        # Check cache
        cache_key = f"{tool_name}:{json.dumps(args, sort_keys=True)}"
        if cache_key in self.tool_cache:
            self.trace.log("cache_hit", f"{tool_name} — using cached result")
            return self.tool_cache[cache_key]

        # Execute
        try:
            result = self.tools[tool_name]["fn"](**args)
            self.tokens_used += self.tools[tool_name]["cost_tokens"]
            self.tool_cache[cache_key] = result
            self.trace.log("tool_call", {
                "tool": tool_name, "args": args, "tokens": self.tools[tool_name]["cost_tokens"],
                "budget_remaining": self.token_budget - self.tokens_used,
            })
            return result
        except Exception as e:
            self.trace.log("error", f"{tool_name} failed: {str(e)}")
            return {"error": str(e)}

    def escalate_to_human(self, reason):
        \"\"\"Escalate to a human operator.\"\"\"
        self.escalated = True
        self.trace.log("escalation", reason)
        print(f"  *** ESCALATION: {reason} ***")


# ── Set up the agent ────────────────────────────────────────────────

agent = GuardrailAgent("claims-processor", token_budget=5000, max_steps=10,
                        approval_threshold=25000)

# Register tools with costs and approval requirements
agent.register_tool("search_claims",
    lambda query: [{"id": "CLM-1001", "desc": "Car collision", "amount": 45000, "status": "open"}],
    cost_tokens=200)

agent.register_tool("get_policy",
    lambda policy_id: {"holder": "Jane Smith", "type": "auto", "limit": 50000, "active": True},
    cost_tokens=100)

agent.register_tool("approve_payout",
    lambda amount, claim_id: {"approved": True, "amount": amount, "claim_id": claim_id},
    cost_tokens=500, requires_approval=True)

agent.register_tool("flag_for_review",
    lambda claim_id, reason: {"flagged": True, "claim_id": claim_id, "reason": reason},
    cost_tokens=50)


# ── Run the agent ────────────────────────────────────────────────────

print("=== Production Agent with Guardrails ===\\n")

# Step 1: Search
print("Step 1: Search claims")
claims = agent.call_tool("search_claims", {"query": "collision"})
print(f"  Result: {json.dumps(claims)}")

# Step 2: Get policy
print("\\nStep 2: Get policy")
policy = agent.call_tool("get_policy", {"policy_id": "POL-500"})
print(f"  Result: {json.dumps(policy)}")

# Step 3: Try to approve a high-value payout (triggers guardrail!)
print("\\nStep 3: Approve payout of $44,000")
result = agent.call_tool("approve_payout", {"amount": 44000, "claim_id": "CLM-1001"})
print(f"  Result: {json.dumps(result)}")

if result.get("needs_approval"):
    print("  -> Guardrail triggered! Needs human approval for amounts > $25,000")
    agent.escalate_to_human("Payout of $44,000 exceeds approval threshold of $25,000")

# Step 4: Flag for review instead
print("\\nStep 4: Flag for manual review")
flag = agent.call_tool("flag_for_review",
    {"claim_id": "CLM-1001", "reason": "High value claim requires human approval"})
print(f"  Result: {json.dumps(flag)}")

# Step 5: Try calling search again (should hit cache)
print("\\nStep 5: Search again (should use cache)")
claims2 = agent.call_tool("search_claims", {"query": "collision"})
print(f"  Result: {json.dumps(claims2)} (from cache)")

# ── Observability report ─────────────────────────────────────────────
print(f"\\n{'='*50}")
print(f"AGENT REPORT")
print(f"  Tokens used: {agent.tokens_used}/{agent.token_budget}")
print(f"  Steps taken: {agent.current_step}/{agent.max_steps}")
print(f"  Escalated: {agent.escalated}")
print(f"  Cache hits: {sum(1 for s in agent.trace.steps if s['type'] == 'cache_hit')}")
print(f"  Trace: {json.dumps(agent.trace.summary(), indent=2)}")""",
                "expected_output": "AGENT REPORT",
            },
            # Step 3 — exercise
            {
                "type": "exercise",
                "exercise_type": "code_exercise",
                "title": "Complete Production Agent System",
                "content": """<h4>Your task</h4>
<p>Build a complete production agent system for processing insurance claims with:</p>
<ul>
<li><strong>Budget guardrail</strong> — agent stops when token budget is exhausted</li>
<li><strong>Action logging</strong> — every tool call is logged with timestamp</li>
<li><strong>Human escalation</strong> — claims over $50,000 are automatically escalated</li>
<li>Process a batch of 3 claims, showing how the guardrail and escalation work</li>
</ul>

<p>The output must contain the words "guardrail" and "escalation".</p>""",
                "code": """import json
from datetime import datetime

# TODO: Build a ProductionAgent class with:
# - token_budget (set to 1000)
# - action_log (list of dicts with tool, args, timestamp)
# - escalation_threshold = 50000
# - A call_tool method that checks budget, logs actions, and auto-escalates

# TODO: Register tools:
# - evaluate_claim(claim_id, amount): returns approval/denial
# - escalate_to_human(claim_id, reason): returns escalation confirmation

# TODO: Process these claims:
claims = [
    {"id": "CLM-2001", "amount": 8000, "type": "auto"},
    {"id": "CLM-2002", "amount": 75000, "type": "property"},  # Should trigger escalation
    {"id": "CLM-2003", "amount": 15000, "type": "auto"},
]

print("=== Production Agent Exercise ===")
# Process each claim, showing guardrail and escalation behavior
# Your code here
""",
                "validation": {
                    "type": "output_contains",
                    "expected": ["guardrail", "escalation"],
                },
                "hints": [
                    "Create a class with __init__(self, budget, escalation_threshold) and an action_log list",
                    "In call_tool, check if tokens_used + cost > budget — if so, print 'guardrail' and stop",
                    "Before evaluating a claim, check if amount > escalation_threshold — if so, call escalate_to_human",
                    "Loop through the claims list and process each one, printing the action log at the end",
                ],
            },
        ],
    },
]


# ── Public API ───────────────────────────────────────────────────────

def get_all_modules():
    """Return lightweight metadata for all modules (no step content)."""
    return [
        {
            "id": m["id"],
            "title": m["title"],
            "subtitle": m["subtitle"],
            "step_count": len(m["steps"]),
            "estimated_time": m["estimated_time"],
            "objectives": m["objectives"],
        }
        for m in MODULES
    ]


def get_module(module_id: int):
    """Return full module data including all steps, or None."""
    for m in MODULES:
        if m["id"] == module_id:
            return m
    return None
