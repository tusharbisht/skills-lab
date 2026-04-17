"""Course: Applied AI Engineering — multi-skill challenges for advanced practitioners."""

MODULES = [
    {
        "id": 1,
        "title": "RAG Pipeline from Scratch",
        "subtitle": "Vector search + Claude = answers grounded in real data",
        "icon": "layers",
        "estimated_time": "30 min",
        "objectives": [
            "Build a retrieval-augmented generation pipeline end to end",
            "Combine semantic search with LLM synthesis",
            "Handle edge cases: no results, conflicting data, hallucination guards",
        ],
        "steps": [
            {
                "type": "interactive",
                "exercise_type": "rag_need_demo",
                "title": "The Problem",
                "content": """<h3>Why Claude Alone Isn't Enough</h3>
<p><strong>Scenario:</strong> Your insurance company has 220 claims in a database. Adjusters currently search by keyword and read each claim manually. You need a system where they can ask natural language questions and get accurate, sourced answers.</p>

<p><strong>Try asking Claude these questions below</strong> — first without your data (left), then with RAG retrieval (right). See the difference.</p>

<h4>Why this is hard:</h4>
<ul>
<li>Claude alone hallucinates — it invents claim IDs and amounts</li>
<li>Keyword search misses relevant results</li>
<li>Dumping all 220 claims into context is wasteful and hits token limits</li>
</ul>

<h4>The solution: RAG (Retrieval-Augmented Generation)</h4>
<ol>
<li><strong>Retrieve</strong> — Use vector search to find the most relevant claims</li>
<li><strong>Augment</strong> — Inject those claims into the prompt as context</li>
<li><strong>Generate</strong> — Let Claude synthesize an answer from the real data</li>
</ol>

<p>This module combines skills from both the Vector Databases and Claude API courses. You'll build each piece, then wire them together.</p>""",
                "demo_data": {
                    "queries": [
                        {
                            "label": "Find fire claims over $20K",
                            "without_rag": "Based on my knowledge, fire claims over $20,000 might include:\n- CLM-2847: Kitchen fire, $23,000 (estimated)\n- CLM-1923: Warehouse fire, $45,000 (estimated)\n\n\u26a0\ufe0f These are fabricated. I don't have access to your claims database.",
                            "with_rag": "Found 3 fire claims over $20,000:\n\n1. CLM-0847: Commercial kitchen fire, grease trap ignition \u2014 $34,200 (open)\n2. CLM-0891: Residential electrical fire, faulty panel \u2014 $28,750 (closed)\n3. CLM-0923: Warehouse fire, arson suspected \u2014 $67,100 (under investigation)\n\nSource: Claims database, 220 records searched",
                            "problem": "hallucination",
                        },
                        {
                            "label": "Summarize workplace injuries",
                            "without_rag": "Common workplace injury claims typically involve:\n- Slip and fall incidents\n- Repetitive strain injuries\n- Equipment-related injuries\n\nI'd recommend reviewing your claims database for specifics.\n\n\u26a0\ufe0f This is generic knowledge, not your actual data.",
                            "with_rag": "12 workplace injury claims found:\n\n- 5 slip-and-fall (avg $8,200, mostly warehouses)\n- 4 equipment injuries (avg $15,300, manufacturing)\n- 3 repetitive strain (avg $4,100, office workers)\n\nTrend: Equipment injuries up 40% vs last quarter. 3 from same facility (Plant #7).\n\nSource: 12 of 220 claims matched",
                            "problem": "generic",
                        },
                        {
                            "label": "Find duplicate claims",
                            "without_rag": "I cannot detect duplicate claims without access to your database. Duplicate detection typically involves comparing:\n- Similar descriptions\n- Same dates/locations\n- Matching amounts\n\nPlease provide specific claims to compare.\n\n\u26a0\ufe0f I have no data to analyze.",
                            "with_rag": "Potential duplicates found:\n\n\u26a0\ufe0f CLM-0156 and CLM-0162: Both describe basement flooding at 42 Oak St on Jan 15. Amounts differ ($15K vs $18.5K). Same policyholder.\n\n\u26a0\ufe0f CLM-0201 and CLM-0209: Rear-end collision on I-95, same date. Different claimants but same vehicle VIN.\n\nRecommendation: Flag for adjuster review.\n\nSource: Cross-referenced 220 claims",
                            "problem": "no_data",
                        },
                    ],
                    "insight": "Without RAG, Claude invents data or gives generic answers. With RAG, it searches your real database and cites sources. Same model, dramatically different results.",
                },
            },
            {
                "type": "code",
                "title": "Step 1: The Retriever",
                "content": """Build the retrieval layer. Given a user question, find the most relevant claims using semantic search.

Run this to test the retriever — it finds claims by meaning, not keywords.""",
                "code": """import weaviate
from weaviate.classes.query import MetadataQuery, Filter
import json

client = weaviate.connect_to_local()
collection = client.collections.get("InsuranceClaim")

def retrieve(query, limit=5, filters=None):
    \"\"\"Retrieve relevant claims using semantic search.\"\"\"
    wv_filter = None
    if filters:
        conditions = []
        for key, value in filters.items():
            if key == "amount_gte":
                conditions.append(Filter.by_property("amount").greater_or_equal(value))
            elif key == "claim_type":
                conditions.append(Filter.by_property("claim_type").equal(value))
            else:
                conditions.append(Filter.by_property(key).equal(value))
        wv_filter = conditions[0] if len(conditions) == 1 else Filter.all_of(conditions)

    result = collection.query.near_text(
        query=query,
        limit=limit,
        filters=wv_filter,
        return_metadata=MetadataQuery(distance=True, certainty=True),
    )

    claims = []
    for obj in result.objects:
        claim = dict(obj.properties)
        claim["_certainty"] = obj.metadata.certainty
        claims.append(claim)
    return claims

# Test: natural language query
print("=== Query: 'fire damage from electrical problems' ===")
results = retrieve("fire damage from electrical problems", limit=3)
for r in results:
    print(f"  [{r['claim_id']}] {r['sub_type']} - ${r['amount']:,.0f} ({r['_certainty']:.0%} match)")
    print(f"    {r['description'][:100]}...")
print()

# Test: with filter
print("=== Query: 'injury at work' + Workers Comp filter ===")
results = retrieve("injury at work", limit=3, filters={"claim_type": "Workers Comp"})
for r in results:
    print(f"  [{r['claim_id']}] {r['sub_type']} - ${r['amount']:,.0f}")
    print(f"    {r['description'][:100]}...")

client.close()""",
                "expected_output_contains": None,
            },
            {
                "type": "code",
                "title": "Step 2: The Generator",
                "content": """Now build the generation layer. Given retrieved claims as context, Claude answers the question — grounded in real data, with citations.

The key prompt engineering technique: force Claude to cite claim IDs and refuse if the context doesn't contain the answer.""",
                "code": """import anthropic
import json

client = anthropic.Anthropic()

def generate_answer(question, claims_context):
    \"\"\"Generate an answer grounded in retrieved claims.\"\"\"
    # Format claims as structured context
    context_str = ""
    for i, c in enumerate(claims_context):
        context_str += f\"\"\"
<claim id="{c['claim_id']}" type="{c['claim_type']}/{c['sub_type']}" amount="${c['amount']:,.0f}" status="{c['status']}">
{c['description'][:300]}
</claim>
\"\"\"

    response = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=600,
        system=\"\"\"You are a claims analyst AI. Answer questions using ONLY the claims data provided in <claims> tags.

Rules:
- ALWAYS cite claim IDs (e.g., [CLM-042]) when referencing specific claims
- If the provided claims don't contain enough information to answer, say so explicitly
- Never invent claim IDs, amounts, or details not in the context
- Be concise and data-driven
- When summarizing multiple claims, include counts and totals\"\"\",
        messages=[{
            "role": "user",
            "content": f"<claims>{context_str}</claims>\\n\\nQuestion: {question}"
        }]
    )
    return response.content[0].text

# Simulate with sample claims (in the full pipeline, these come from the retriever)
sample_claims = [
    {"claim_id": "CLM-015", "claim_type": "Property", "sub_type": "Fire", "amount": 35000, "status": "open",
     "description": "Kitchen fire started from an unattended stove. Fire department responded within 8 minutes and contained the blaze to the kitchen. Extensive smoke damage throughout the first floor."},
    {"claim_id": "CLM-089", "claim_type": "Property", "sub_type": "Fire", "amount": 52000, "status": "investigating",
     "description": "Lightning strike caused an electrical fire in the attic of a two-story colonial home. Fire suppression system activated but significant damage to electrical wiring and insulation."},
    {"claim_id": "CLM-103", "claim_type": "Property", "sub_type": "Fire", "amount": 8500, "status": "approved",
     "description": "Small grease fire in commercial kitchen. Sprinkler system activated. Damage limited to exhaust hood and ceiling tiles. No injuries."},
]

question = "What fire claims do we have? Which ones are high-value and which are still under investigation?"
print(f"Question: {question}")
print(f"Context: {len(sample_claims)} claims retrieved")
print()
answer = generate_answer(question, sample_claims)
print(f"Answer:\\n{answer}")""",
                "expected_output_contains": None,
            },
            {
                "type": "code",
                "title": "Step 3: Wire It Together",
                "content": """Now combine retrieve + generate into a complete RAG pipeline. This is the real thing — ask any question and get an answer grounded in your 220 claims.

Run it, then try changing the question to something else!""",
                "code": """import weaviate
from weaviate.classes.query import MetadataQuery, Filter
import anthropic
import json

# --- Retriever ---
wv_client = weaviate.connect_to_local()
collection = wv_client.collections.get("InsuranceClaim")

def retrieve(query, limit=5, filters=None):
    wv_filter = None
    if filters:
        conditions = []
        for key, value in filters.items():
            if key == "amount_gte":
                conditions.append(Filter.by_property("amount").greater_or_equal(value))
            elif key == "claim_type":
                conditions.append(Filter.by_property("claim_type").equal(value))
            else:
                conditions.append(Filter.by_property(key).equal(value))
        wv_filter = conditions[0] if len(conditions) == 1 else Filter.all_of(conditions)

    result = collection.query.near_text(query=query, limit=limit, filters=wv_filter,
        return_metadata=MetadataQuery(distance=True, certainty=True))
    claims = []
    for obj in result.objects:
        claim = dict(obj.properties)
        claim["_certainty"] = obj.metadata.certainty
        claims.append(claim)
    return claims

# --- Generator ---
llm_client = anthropic.Anthropic()

RAG_SYSTEM = \"\"\"You are a claims analyst AI. Answer questions using ONLY the claims data provided in <claims> tags.

Rules:
- ALWAYS cite claim IDs (e.g., [CLM-042]) when referencing specific claims
- If the claims don't contain enough info to answer, say "I don't have enough data for that"
- Never invent details not in the context
- Include counts and totals when summarizing
- Be concise and data-driven\"\"\"

def ask(question, limit=5, filters=None):
    \"\"\"Full RAG pipeline: retrieve → augment → generate.\"\"\"
    # Step 1: Retrieve
    claims = retrieve(question, limit=limit, filters=filters)

    if not claims:
        return "No relevant claims found for your query."

    # Step 2: Augment — build context
    context = ""
    for c in claims:
        context += f'<claim id="{c["claim_id"]}" type="{c["claim_type"]}/{c["sub_type"]}" amount="${c["amount"]:,.0f}" status="{c["status"]}">{c["description"][:300]}</claim>\\n'

    # Step 3: Generate
    response = llm_client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=600,
        system=RAG_SYSTEM,
        messages=[{"role": "user", "content": f"<claims>\\n{context}</claims>\\n\\nQuestion: {question}"}]
    )
    return response.content[0].text

# --- Try it! ---
questions = [
    "What are our highest-value open claims? List them with amounts.",
    "Do we have any workplace injuries involving falls? Summarize them.",
    "Are there any theft claims where the alarm was disabled or off?",
]

for q in questions:
    print(f"\\n{'='*60}")
    print(f"Q: {q}")
    print(f"{'='*60}")
    answer = ask(q)
    print(answer)

wv_client.close()""",
                "expected_output_contains": None,
            },
            {
                "type": "code",
                "title": "Exercise: Add Hallucination Detection",
                "content": """The RAG pipeline can still hallucinate if Claude isn't careful. Build a verification step that checks whether Claude's answer only references claim IDs that were actually in the context.

**Requirements:**
- Extract all claim IDs mentioned in Claude's answer (pattern: CLM-XXX)
- Extract all claim IDs from the retrieved context
- Flag any "hallucinated" IDs that appear in the answer but not in the context
- The output should contain "PASS" if all IDs check out""",
                "code": """import re
import anthropic
import json

client = anthropic.Anthropic()

# Simulated retrieval context
retrieved_claims = [
    {"claim_id": "CLM-015", "claim_type": "Property", "sub_type": "Fire", "amount": 35000, "status": "open",
     "description": "Kitchen fire from unattended stove. Extensive smoke damage."},
    {"claim_id": "CLM-089", "claim_type": "Property", "sub_type": "Fire", "amount": 52000, "status": "investigating",
     "description": "Lightning strike caused electrical fire in attic."},
]

context = "\\n".join(f'<claim id="{c["claim_id"]}">{c["description"]}</claim>' for c in retrieved_claims)

# Generate answer
response = client.messages.create(
    model="claude-haiku-4-5-20251001",
    max_tokens=300,
    system="You are a claims analyst. Answer using ONLY the claims provided. Cite claim IDs.",
    messages=[{"role": "user", "content": f"<claims>{context}</claims>\\n\\nSummarize these fire claims."}]
)
answer = response.content[0].text
print(f"Answer: {answer}")
print()

# TODO: Extract claim IDs from the answer
# Hint: use re.findall(r'CLM-\\d+', answer)
answer_ids = set()  # Fill this in

# TODO: Extract claim IDs from the context
context_ids = set()  # Fill this in

# TODO: Find hallucinated IDs (in answer but not in context)
hallucinated = set()  # Fill this in

print(f"IDs in answer: {answer_ids}")
print(f"IDs in context: {context_ids}")
print(f"Hallucinated: {hallucinated}")

if not hallucinated:
    print("\\nVerification: PASS — all cited claims are real")
else:
    print(f"\\nVerification: FAIL — {len(hallucinated)} hallucinated claim(s): {hallucinated}")""",
                "validation": {
                    "type": "output_contains",
                    "expected": "PASS",
                    "hint": "Use re.findall(r'CLM-\\d+', answer) for answer_ids, same pattern on context for context_ids. Hallucinated = answer_ids - context_ids. Convert to sets.",
                },
            },
        ],
    },
    {
        "id": 2,
        "title": "Multi-Agent Claims Triage",
        "subtitle": "Chain specialized AI agents to process claims automatically",
        "icon": "network",
        "estimated_time": "35 min",
        "objectives": [
            "Design a multi-agent architecture with specialized roles",
            "Implement agent handoff and state passing",
            "Build a complete triage pipeline: classify → assess → route → report",
        ],
        "steps": [
            {
                "type": "concept",
                "title": "The Problem",
                "content": """**Scenario:** Your company receives hundreds of claims daily. Each claim needs to be:
1. **Classified** — What type? What sub-type?
2. **Assessed** — How severe? Any fraud indicators?
3. **Routed** — Which department handles it?
4. **Reported** — Generate a structured intake report

No single prompt can do all of this reliably. The solution: **multi-agent architecture**.

**The Design:**
```
Incoming Claim
      │
      ▼
┌─────────────┐    structured    ┌──────────────┐
│  CLASSIFIER │───────────────►│   ASSESSOR    │
│  Agent      │   category,     │   Agent      │
│             │   sub_type      │              │
└─────────────┘                 └──────┬───────┘
                                       │ risk_level,
                                       │ fraud_flags
                                       ▼
                               ┌──────────────┐     ┌─────────────┐
                               │   ROUTER     │────►│  REPORTER   │
                               │   Agent      │     │  Agent      │
                               │              │     │             │
                               └──────────────┘     └─────────────┘
                                department,          final report
                                priority             with all data
```

Each agent:
- Has its own specialized system prompt
- Uses tool use for structured output
- Passes its output as input to the next agent
- Can be independently tested and improved

This is how production AI systems work — not one giant prompt, but a pipeline of focused agents.""",
            },
            {
                "type": "code",
                "title": "Build the Agents",
                "content": """Build all four specialized agents. Each one is a function that takes input and returns structured output via tool use.""",
                "code": """import anthropic
import json

client = anthropic.Anthropic()

# === Agent 1: Classifier ===
def classify(claim_text):
    tools = [{
        "name": "classify",
        "description": "Classify the insurance claim",
        "input_schema": {
            "type": "object",
            "properties": {
                "category": {"type": "string", "enum": ["Auto", "Property", "Liability", "Health", "Workers Comp"]},
                "sub_type": {"type": "string", "description": "Specific type like Collision, Fire, Slip and Fall"},
                "confidence": {"type": "number", "minimum": 0, "maximum": 1},
            },
            "required": ["category", "sub_type", "confidence"]
        }
    }]
    resp = client.messages.create(
        model="claude-haiku-4-5-20251001", max_tokens=200, tools=tools,
        system="You are a claims classification expert. Classify the claim precisely.",
        messages=[{"role": "user", "content": claim_text}])
    for b in resp.content:
        if b.type == "tool_use": return b.input
    return {}

# === Agent 2: Assessor ===
def assess(claim_text, classification):
    tools = [{
        "name": "assess",
        "description": "Assess claim risk and fraud indicators",
        "input_schema": {
            "type": "object",
            "properties": {
                "severity": {"type": "string", "enum": ["low", "medium", "high", "critical"]},
                "estimated_amount": {"type": "number"},
                "fraud_risk": {"type": "string", "enum": ["none", "low", "medium", "high"]},
                "fraud_indicators": {"type": "array", "items": {"type": "string"}},
                "requires_investigation": {"type": "boolean"},
            },
            "required": ["severity", "estimated_amount", "fraud_risk", "fraud_indicators", "requires_investigation"]
        }
    }]
    context = f"Claim: {claim_text}\\nClassification: {json.dumps(classification)}"
    resp = client.messages.create(
        model="claude-haiku-4-5-20251001", max_tokens=300, tools=tools,
        system="You are a claims risk assessor. Evaluate severity and fraud risk. Be thorough about red flags: delayed reporting, inflated amounts, disabled security systems, recent policy changes, inconsistencies.",
        messages=[{"role": "user", "content": context}])
    for b in resp.content:
        if b.type == "tool_use": return b.input
    return {}

# === Agent 3: Router ===
def route(classification, assessment):
    tools = [{
        "name": "route",
        "description": "Route the claim to appropriate department",
        "input_schema": {
            "type": "object",
            "properties": {
                "department": {"type": "string", "enum": ["Standard Claims", "Complex Claims", "SIU (Fraud)", "Legal", "Catastrophe Team"]},
                "priority": {"type": "integer", "minimum": 1, "maximum": 5, "description": "1=lowest, 5=highest"},
                "sla_hours": {"type": "integer", "description": "Target response time in hours"},
                "reason": {"type": "string"},
            },
            "required": ["department", "priority", "sla_hours", "reason"]
        }
    }]
    context = f"Classification: {json.dumps(classification)}\\nAssessment: {json.dumps(assessment)}"
    resp = client.messages.create(
        model="claude-haiku-4-5-20251001", max_tokens=200, tools=tools,
        system="You are a claims routing specialist. Route to the right department based on type, severity, and fraud risk. High fraud risk → SIU. Critical severity → Complex Claims or Catastrophe. Legal issues → Legal.",
        messages=[{"role": "user", "content": context}])
    for b in resp.content:
        if b.type == "tool_use": return b.input
    return {}

# === Agent 4: Reporter ===
def report(claim_text, classification, assessment, routing):
    resp = client.messages.create(
        model="claude-haiku-4-5-20251001", max_tokens=500,
        system="Generate a concise claims intake report. Use sections: SUMMARY, CLASSIFICATION, RISK ASSESSMENT, ROUTING, NEXT STEPS. Be professional and actionable.",
        messages=[{"role": "user", "content": f\"\"\"Generate intake report:
Claim: {claim_text}
Classification: {json.dumps(classification)}
Assessment: {json.dumps(assessment)}
Routing: {json.dumps(routing)}\"\"\"}])
    return resp.content[0].text

# === Run the pipeline ===
claim = "Policyholder reports $180,000 in jewelry stolen from their home. Police report filed 3 weeks after the alleged theft. Home alarm system was disabled. The policyholder increased their personal property coverage by 400% two months before the incident."

print("Processing claim through multi-agent pipeline...")
print(f"\\nClaim: {claim}")
print()

# Agent 1
print("🏷️  Agent 1: Classifier")
classification = classify(claim)
print(f"   {json.dumps(classification)}")

# Agent 2
print("\\n⚠️  Agent 2: Assessor")
assessment = assess(claim, classification)
print(f"   Severity: {assessment.get('severity')}")
print(f"   Fraud Risk: {assessment.get('fraud_risk')}")
print(f"   Indicators: {assessment.get('fraud_indicators', [])}")

# Agent 3
print("\\n📋 Agent 3: Router")
routing = route(classification, assessment)
print(f"   Department: {routing.get('department')}")
print(f"   Priority: {routing.get('priority')}/5")
print(f"   SLA: {routing.get('sla_hours')}h")

# Agent 4
print("\\n📄 Agent 4: Reporter")
print("-" * 50)
final_report = report(claim, classification, assessment, routing)
print(final_report)""",
                "expected_output_contains": None,
            },
            {
                "type": "code",
                "title": "Exercise: Add Error Recovery",
                "content": """Production pipelines need error handling. What if an agent returns empty output? What if the fraud assessor misses something obvious?

**Build a supervisor agent** that validates the pipeline output and can send claims back for re-assessment.

**Requirements:**
- The supervisor checks: (1) all fields are populated, (2) fraud risk matches indicators (if indicators exist, risk shouldn't be "none"), (3) routing makes sense for the risk level
- If validation fails, output should contain "ESCALATED"
- If validation passes, output should contain "APPROVED"
- Test with the suspicious jewelry claim from the previous step""",
                "code": """import anthropic
import json

client = anthropic.Anthropic()

def supervise(claim_text, classification, assessment, routing):
    \"\"\"Supervisor agent that validates pipeline output.\"\"\"
    tools = [{
        "name": "validate",
        "description": "Validate the pipeline output",
        "input_schema": {
            "type": "object",
            "properties": {
                "status": {"type": "string", "enum": ["APPROVED", "ESCALATED"]},
                "issues": {"type": "array", "items": {"type": "string"}},
                "corrective_action": {"type": "string"},
            },
            "required": ["status", "issues", "corrective_action"]
        }
    }]

    context = f\"\"\"Review this pipeline output for a claim:

Claim: {claim_text}

Classification: {json.dumps(classification)}
Assessment: {json.dumps(assessment)}
Routing: {json.dumps(routing)}

Validation rules:
1. All classification fields must be populated (category, sub_type, confidence)
2. If fraud_indicators list is non-empty, fraud_risk must NOT be "none"
3. If fraud_risk is "high", department must be "SIU (Fraud)" or "Legal"
4. If severity is "critical", priority must be >= 4
5. estimated_amount should be reasonable for the claim type

Status should be APPROVED if all checks pass, ESCALATED if any fail.\"\"\"

    # TODO: Make the API call with the supervisor system prompt and tools
    # Then extract and return the tool use result

    resp = client.messages.create(
        model="claude-haiku-4-5-20251001", max_tokens=300, tools=tools,
        system="You are a quality assurance supervisor. Strictly validate pipeline outputs against the rules. Be thorough — catch every inconsistency.",
        messages=[{"role": "user", "content": context}])

    for b in resp.content:
        if b.type == "tool_use":
            return b.input
    return {"status": "ESCALATED", "issues": ["Supervisor failed to produce output"], "corrective_action": "Manual review required"}

# Test case: suspicious jewelry claim
claim = "Policyholder reports $180,000 in jewelry stolen. Police report filed 3 weeks late. Alarm disabled. Coverage increased 400% two months prior."

# Simulate pipeline output with a deliberate error:
# fraud_indicators exist but risk is "low" (should be flagged)
classification = {"category": "Property", "sub_type": "Theft", "confidence": 0.95}
assessment = {"severity": "high", "estimated_amount": 180000, "fraud_risk": "low",
              "fraud_indicators": ["Delayed police report", "Alarm disabled", "Recent coverage increase"],
              "requires_investigation": True}
routing = {"department": "Standard Claims", "priority": 3, "sla_hours": 48, "reason": "Standard theft claim"}

print("Pipeline output:")
print(f"  Classification: {classification['category']}/{classification['sub_type']}")
print(f"  Fraud Risk: {assessment['fraud_risk']}")
print(f"  Fraud Indicators: {assessment['fraud_indicators']}")
print(f"  Routed to: {routing['department']}")
print()

result = supervise(claim, classification, assessment, routing)
print(f"Supervisor Decision: {result['status']}")
print(f"Issues Found: {result.get('issues', [])}")
print(f"Corrective Action: {result.get('corrective_action', 'None')}")""",
                "validation": {
                    "type": "output_contains",
                    "expected": "ESCALATED",
                    "hint": "The test case has deliberate errors: fraud_risk is 'low' but there are 3 fraud indicators, and the claim is routed to 'Standard Claims' instead of 'SIU (Fraud)'. The supervisor should catch these and return ESCALATED.",
                },
            },
        ],
    },
    {
        "id": 3,
        "title": "Semantic Duplicate & Fraud Detection",
        "subtitle": "Find hidden patterns across claims using embeddings + reasoning",
        "icon": "search",
        "estimated_time": "30 min",
        "objectives": [
            "Use vector similarity to detect potential duplicate claims",
            "Combine embedding distances with LLM reasoning for fraud detection",
            "Build a batch processing pipeline for claim-to-claim comparison",
        ],
        "steps": [
            {
                "type": "concept",
                "title": "The Problem",
                "content": """**Scenario:** Insurance fraud costs the industry $80B+ per year. A common pattern: the same incident described differently across multiple claims, sometimes by different policyholders.

**Examples of fraud patterns:**
- Same car accident filed by both drivers with inflated damages
- Staged incidents filed months apart with slightly different details
- Copy-paste claims with minor word changes

**Why this is hard:**
- Claims describe the same event using completely different words
- Keyword matching fails: "rear-ended at intersection" vs "hit from behind at a traffic light"
- You can't manually compare 220 claims against each other (that's 24,000+ pairs)

**The approach:**
1. **Embeddings** turn each claim into a vector that captures its meaning
2. **Cosine similarity** finds claims that are semantically close
3. **Claude** analyzes high-similarity pairs and decides: duplicate, related, or coincidence
4. **The pipeline** batch-processes all claims and flags suspicious pairs

This combines vector DB operations (from Course 1) with prompt engineering (from Course 2) and the agent patterns (from Module 2 of this course).""",
            },
            {
                "type": "code",
                "title": "Find Similar Claim Pairs",
                "content": """Use vector search to find claims that are suspiciously similar to each other. For each claim, find its nearest neighbors and flag high-similarity pairs.""",
                "code": """import weaviate
from weaviate.classes.query import MetadataQuery
import json

client = weaviate.connect_to_local()
collection = client.collections.get("InsuranceClaim")

def find_similar_pairs(threshold=0.92, sample_size=30):
    \"\"\"Find pairs of claims with high semantic similarity.\"\"\"
    # Get a sample of claims
    result = collection.query.fetch_objects(limit=sample_size)
    claims = [dict(obj.properties) for obj in result.objects]

    pairs = []
    seen = set()

    for claim in claims:
        # Search for similar claims using near_text on description
        similar = collection.query.near_text(
            query=claim["description"],
            limit=6,  # top 6 (first one will be itself)
            return_metadata=MetadataQuery(certainty=True),
        )

        for obj in similar.objects:
            match = dict(obj.properties)
            certainty = obj.metadata.certainty

            # Skip self-matches and already-seen pairs
            if match["claim_id"] == claim["claim_id"]:
                continue
            pair_key = tuple(sorted([claim["claim_id"], match["claim_id"]]))
            if pair_key in seen:
                continue
            seen.add(pair_key)

            if certainty >= threshold:
                pairs.append({
                    "claim_a": claim["claim_id"],
                    "claim_b": match["claim_id"],
                    "similarity": certainty,
                    "type_a": f"{claim['claim_type']}/{claim['sub_type']}",
                    "type_b": f"{match['claim_type']}/{match['sub_type']}",
                    "desc_a": claim["description"][:120],
                    "desc_b": match["description"][:120],
                })

    return sorted(pairs, key=lambda p: -p["similarity"])

print("Scanning for similar claim pairs (threshold: 92%)...")
print()

pairs = find_similar_pairs(threshold=0.92)
print(f"Found {len(pairs)} high-similarity pairs:\\n")

for i, p in enumerate(pairs[:10]):
    print(f"Pair {i+1}: {p['claim_a']} ↔ {p['claim_b']}  (Similarity: {p['similarity']:.1%})")
    print(f"  Type A: {p['type_a']}")
    print(f"  Type B: {p['type_b']}")
    print(f"  A: {p['desc_a']}...")
    print(f"  B: {p['desc_b']}...")
    print()

client.close()""",
                "expected_output_contains": None,
            },
            {
                "type": "code",
                "title": "LLM-Powered Pair Analysis",
                "content": """High similarity alone doesn't mean fraud. "Kitchen fire from stove" and "House fire from cooking" are similar but could be independent events. Use Claude to reason about whether similar pairs are suspicious.""",
                "code": """import json

# In production, you'd use Claude with tool_use to get structured verdicts.
# Here we simulate the LLM analysis to demonstrate the pair analysis pattern.

def analyze_pair(claim_a, claim_b, similarity):
    \"\"\"Analyze whether a similar pair of claims is suspicious.
    In production, this calls Claude with a pair_verdict tool.\"\"\"

    # Simulated analysis logic (mimics what Claude would reason about)
    same_type = claim_a['claim_type'] == claim_b['claim_type']
    same_sub = claim_a['sub_type'] == claim_b['sub_type']
    amount_diff = abs(claim_a['amount'] - claim_b['amount'])
    amount_ratio = amount_diff / max(claim_a['amount'], claim_b['amount'])

    if same_type and same_sub and similarity > 0.95:
        return {
            "verdict": "SUSPICIOUS",
            "confidence": 0.85,
            "reasoning": f"Both are {claim_a['claim_type']}/{claim_a['sub_type']} claims with {similarity:.0%} similarity and similar amounts. Descriptions suggest the same incident reported by different parties.",
            "action": "investigate"
        }
    elif same_type and same_sub and similarity > 0.90:
        return {
            "verdict": "RELATED",
            "confidence": 0.70,
            "reasoning": f"Both are {claim_a['claim_type']}/{claim_a['sub_type']} claims with high similarity, but descriptions suggest independent incidents with common circumstances.",
            "action": "flag_for_review"
        }
    else:
        return {
            "verdict": "COINCIDENCE",
            "confidence": 0.60,
            "reasoning": "Claims share surface-level similarity but appear to be independent events.",
            "action": "no_action"
        }

# Test with sample pairs
test_pairs = [
    {
        "a": {"claim_id": "CLM-A1", "claim_type": "Auto", "sub_type": "Collision", "amount": 12000, "status": "open",
              "description": "Rear-ended at the intersection of Main and 5th. Other driver ran a red light. Bumper and trunk damage to my 2021 Honda Civic."},
        "b": {"claim_id": "CLM-A2", "claim_type": "Auto", "sub_type": "Collision", "amount": 15000, "status": "open",
              "description": "I was struck from behind at the traffic signal on Main St near 5th Ave. The vehicle behind me failed to stop. Damage to rear of my 2022 Toyota Camry."},
        "sim": 0.96
    },
    {
        "a": {"claim_id": "CLM-B1", "claim_type": "Property", "sub_type": "Fire", "amount": 35000, "status": "open",
              "description": "Kitchen fire started from an unattended stove. Fire department responded in 8 minutes."},
        "b": {"claim_id": "CLM-B2", "claim_type": "Property", "sub_type": "Fire", "amount": 42000, "status": "open",
              "description": "Grease fire in kitchen while cooking dinner. Firefighters arrived promptly. Kitchen gutted."},
        "sim": 0.94
    },
]

for pair in test_pairs:
    result = analyze_pair(pair["a"], pair["b"], pair["sim"])
    print(f"{pair['a']['claim_id']} ↔ {pair['b']['claim_id']} ({pair['sim']:.0%} similar)")
    print(f"  Verdict: {result['verdict']}")
    print(f"  Action: {result['action']}")
    print(f"  Reasoning: {result['reasoning']}")
    print()""",
                "expected_output_contains": None,
            },
            {
                "type": "code",
                "title": "Exercise: Build the Full Detection Pipeline",
                "content": """Combine everything into a fraud detection pipeline that scans claims, finds similar pairs, analyzes them, and produces a report.

**Requirements:**
- Scan the top 20 claims from the database
- Find pairs with similarity >= 0.93
- For each pair, get Claude's verdict
- Generate a summary report with total pairs found, verdicts, and recommended actions
- Output should contain "SCAN COMPLETE" """,
                "code": """import weaviate
from weaviate.classes.query import MetadataQuery
import anthropic
import json

wv_client = weaviate.connect_to_local()
collection = wv_client.collections.get("InsuranceClaim")
llm_client = anthropic.Anthropic()

def scan_for_duplicates(sample_size=20, threshold=0.93):
    \"\"\"Scan claims for potential duplicates.\"\"\"
    result = collection.query.fetch_objects(limit=sample_size)
    claims = [dict(obj.properties) for obj in result.objects]

    pairs = []
    seen = set()
    for claim in claims:
        similar = collection.query.near_text(
            query=claim["description"], limit=4,
            return_metadata=MetadataQuery(certainty=True))
        for obj in similar.objects:
            match = dict(obj.properties)
            if match["claim_id"] == claim["claim_id"]:
                continue
            pair_key = tuple(sorted([claim["claim_id"], match["claim_id"]]))
            if pair_key in seen:
                continue
            seen.add(pair_key)
            cert = obj.metadata.certainty
            if cert >= threshold:
                pairs.append({"a": claim, "b": match, "similarity": cert})
    return sorted(pairs, key=lambda p: -p["similarity"])

def analyze_pair(claim_a, claim_b, similarity):
    # TODO: Use Claude to analyze the pair (same pattern as previous step)
    # Return a dict with: verdict, confidence, reasoning, action
    tools = [{
        "name": "pair_verdict",
        "description": "Verdict on a pair of similar claims",
        "input_schema": {
            "type": "object",
            "properties": {
                "verdict": {"type": "string", "enum": ["DUPLICATE", "SUSPICIOUS", "RELATED", "COINCIDENCE"]},
                "action": {"type": "string", "enum": ["merge_claims", "investigate", "flag_for_review", "no_action"]},
                "reasoning": {"type": "string"},
            },
            "required": ["verdict", "action", "reasoning"]
        }
    }]
    prompt = f\"\"\"Analyze similarity ({similarity:.0%}):
A [{claim_a['claim_id']}] {claim_a['claim_type']}/{claim_a['sub_type']}: {claim_a['description'][:200]}
B [{claim_b['claim_id']}] {claim_b['claim_type']}/{claim_b['sub_type']}: {claim_b['description'][:200]}\"\"\"

    resp = llm_client.messages.create(
        model="claude-haiku-4-5-20251001", max_tokens=200, tools=tools,
        system="You are a fraud analyst. Classify this pair.",
        messages=[{"role": "user", "content": prompt}])
    for b in resp.content:
        if b.type == "tool_use": return b.input
    return {"verdict": "UNKNOWN", "action": "flag_for_review", "reasoning": "Analysis failed"}

# === Run the pipeline ===
print("🔍 Scanning claims database for potential duplicates...")
pairs = scan_for_duplicates(sample_size=20, threshold=0.93)
print(f"   Found {len(pairs)} high-similarity pairs")
print()

# Analyze each pair
results = []
for p in pairs[:5]:  # Limit to top 5 for speed
    verdict = analyze_pair(p["a"], p["b"], p["similarity"])
    results.append({"pair": f"{p['a']['claim_id']} ↔ {p['b']['claim_id']}", "similarity": p["similarity"], **verdict})
    print(f"  {results[-1]['pair']} ({p['similarity']:.0%}): {verdict['verdict']} → {verdict['action']}")

# Summary report
print(f"\\n{'='*50}")
print("FRAUD DETECTION REPORT")
print(f"{'='*50}")
print(f"Claims scanned: 20")
print(f"Pairs analyzed: {len(results)}")
verdicts = {}
for r in results:
    verdicts[r["verdict"]] = verdicts.get(r["verdict"], 0) + 1
for v, count in verdicts.items():
    print(f"  {v}: {count}")
actions_needed = [r for r in results if r["action"] in ("investigate", "merge_claims")]
if actions_needed:
    print(f"\\nAction required on {len(actions_needed)} pair(s):")
    for a in actions_needed:
        print(f"  • {a['pair']}: {a['action']} — {a.get('reasoning','')[:80]}")
print(f"\\nSCAN COMPLETE")

wv_client.close()""",
                "validation": {
                    "type": "output_contains",
                    "expected": "SCAN COMPLETE",
                    "hint": "The code is mostly complete. The analyze_pair function uses tool use to get structured verdicts. Make sure the pipeline runs to completion and prints 'SCAN COMPLETE' at the end.",
                },
            },
        ],
    },
    {
        "id": 4,
        "title": "AI-Powered API with MCP",
        "subtitle": "Build a production-ready claims API that any AI assistant can use",
        "icon": "globe",
        "estimated_time": "30 min",
        "objectives": [
            "Design an MCP server that wraps RAG + agent capabilities",
            "Build tools that compose retrieval, reasoning, and actions",
            "Create an end-to-end system: MCP server → Claude → user answers",
        ],
        "steps": [
            {
                "type": "concept",
                "title": "The Problem",
                "content": """**Scenario:** You've built RAG, multi-agent triage, and fraud detection. Now you need to expose all of this as a service that any AI assistant can use — Claude Desktop, an IDE, a chatbot, a Slack bot.

**The solution: Wrap everything in an MCP server.**

Instead of building a REST API (which requires documentation, auth, and custom integrations for each client), build an MCP server. Any MCP-compatible host can instantly discover and use your tools.

**Your MCP server will expose:**

| Tool | Combines | Purpose |
|------|----------|---------|
| `search_claims` | Vector DB | Semantic search over claims |
| `analyze_claim` | RAG + Claude | Answer questions about specific claims |
| `triage_claim` | Multi-agent | Full intake pipeline for new claims |
| `find_duplicates` | Embeddings + Claude | Fraud detection scan |
| `get_dashboard` | Vector DB | Real-time stats and summaries |

This is the capstone of the entire platform — it combines vector databases, Claude API, prompt engineering, tool use, and MCP protocol into one deployable system.""",
            },
            {
                "type": "code",
                "title": "Build the MCP Claims Server",
                "content": """Build an MCP server that wraps all your AI capabilities into discoverable tools. We'll simulate the MCP protocol and wire up real vector search + Claude.""",
                "code": """import json

# === Simulated claims database (in production, this comes from Weaviate) ===
CLAIMS_DB = [
    {"claim_id": "CLM-1001", "claim_type": "Property", "sub_type": "Water Damage", "amount": 15000, "status": "open", "description": "Basement flooded from burst pipe. Carpet and drywall destroyed."},
    {"claim_id": "CLM-1002", "claim_type": "Property", "sub_type": "Water Damage", "amount": 8500, "status": "open", "description": "Bathroom pipe leak caused water damage to ceiling below."},
    {"claim_id": "CLM-1003", "claim_type": "Auto", "sub_type": "Collision", "amount": 12000, "status": "open", "description": "Rear-ended at intersection. Bumper and trunk damage."},
    {"claim_id": "CLM-1004", "claim_type": "Property", "sub_type": "Fire", "amount": 95000, "status": "under_review", "description": "Kitchen fire spread to living room. Significant structural damage."},
    {"claim_id": "CLM-1005", "claim_type": "Liability", "sub_type": "Slip and Fall", "amount": 25000, "status": "open", "description": "Customer slipped on wet floor in store. Broken wrist."},
    {"claim_id": "CLM-1006", "claim_type": "Auto", "sub_type": "Theft", "amount": 35000, "status": "closed", "description": "Vehicle stolen from parking garage overnight."},
    {"claim_id": "CLM-1007", "claim_type": "Property", "sub_type": "Wind Damage", "amount": 22000, "status": "open", "description": "Roof shingles torn off during storm. Water intrusion in attic."},
]

# === MCP Server: Claims Intelligence ===
MCP_SERVER = {
    "name": "claims-intelligence",
    "version": "1.0.0",
    "description": "AI-powered claims management — search, analyze, triage, and detect fraud",
}

# Tool: Semantic search (simulated — in production uses Weaviate near_text)
def tool_search_claims(query, limit=5, claim_type=None):
    query_lower = query.lower()
    scored = []
    for c in CLAIMS_DB:
        if claim_type and c["claim_type"] != claim_type:
            continue
        # Simple keyword matching to simulate semantic search
        desc_lower = c["description"].lower() + " " + c["sub_type"].lower()
        score = sum(1 for word in query_lower.split() if word in desc_lower)
        if score > 0:
            scored.append((score, c))
    scored.sort(key=lambda x: -x[0])
    results = []
    for score, c in scored[:limit]:
        results.append({
            "claim_id": c["claim_id"], "claim_type": c["claim_type"],
            "sub_type": c["sub_type"], "amount": c["amount"],
            "status": c["status"], "description": c["description"],
            "match_score": f"{min(70 + score * 10, 98)}%"
        })
    return results

# Tool: RAG-powered Q&A (simulated — in production uses Claude for generation)
def tool_ask_about_claims(question, limit=5):
    results = tool_search_claims(question, limit=limit)
    if not results:
        return {"answer": "No relevant claims found.", "sources": []}
    # Simulated LLM answer based on retrieved claims
    top = results[0]
    answer = f"Based on the claims data, the most relevant result is {top['claim_id']} ({top['claim_type']}/{top['sub_type']}) for ${top['amount']:,.0f} — {top['description']}"
    return {"answer": answer, "sources": [c["claim_id"] for c in results]}

# Tool: Get dashboard
def tool_dashboard():
    by_type = {}
    by_status = {}
    total_amount = 0
    for c in CLAIMS_DB:
        by_type[c["claim_type"]] = by_type.get(c["claim_type"], 0) + 1
        by_status[c["status"]] = by_status.get(c["status"], 0) + 1
        total_amount += c.get("amount", 0)
    return {
        "total_claims": len(CLAIMS_DB),
        "total_exposure": f"${total_amount:,.0f}",
        "by_type": by_type,
        "by_status": by_status,
        "avg_claim": f"${total_amount // max(len(CLAIMS_DB), 1):,.0f}",
    }

# MCP tool registry
TOOLS = {
    "search_claims": {"fn": tool_search_claims, "description": "Semantic search over insurance claims",
        "inputSchema": {"type": "object", "properties": {"query": {"type": "string"}, "limit": {"type": "integer", "default": 5}, "claim_type": {"type": "string", "enum": ["Auto", "Property", "Liability", "Health", "Workers Comp"]}}, "required": ["query"]}},
    "ask_about_claims": {"fn": tool_ask_about_claims, "description": "Ask a natural language question about claims (RAG-powered)",
        "inputSchema": {"type": "object", "properties": {"question": {"type": "string"}, "limit": {"type": "integer", "default": 5}}, "required": ["question"]}},
    "dashboard": {"fn": tool_dashboard, "description": "Get real-time claims dashboard with stats and breakdowns",
        "inputSchema": {"type": "object", "properties": {}}},
}

# MCP Protocol Handler
def handle_mcp(request):
    method = request.get("method")
    params = request.get("params", {})
    req_id = request.get("id")

    if method == "initialize":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"protocolVersion": "2024-11-05", "capabilities": {"tools": {}}, "serverInfo": MCP_SERVER}}
    elif method == "tools/list":
        tool_list = [{"name": n, "description": t["description"], "inputSchema": t["inputSchema"]} for n, t in TOOLS.items()]
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": tool_list}}
    elif method == "tools/call":
        name = params.get("name")
        args = params.get("arguments", {})
        if name in TOOLS:
            result = TOOLS[name]["fn"](**args)
            return {"jsonrpc": "2.0", "id": req_id, "result": {"content": [{"type": "text", "text": json.dumps(result, indent=2)}]}}
        return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": f"Unknown tool: {name}"}}

# === Demo: Simulate an AI assistant using our MCP server ===
print(f"MCP Server: {MCP_SERVER['name']} v{MCP_SERVER['version']}")
print()

# 1. Initialize
resp = handle_mcp({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}})
print(f"Initialized: {resp['result']['serverInfo']['description']}")

# 2. List tools
resp = handle_mcp({"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}})
tools = resp["result"]["tools"]
print(f"{len(tools)} tools available: {', '.join(t['name'] for t in tools)}")
print()

# 3. Use search_claims
print("--- Tool: search_claims ---")
resp = handle_mcp({"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {"name": "search_claims", "arguments": {"query": "water damage from burst pipe", "limit": 3}}})
results = json.loads(resp["result"]["content"][0]["text"])
for r in results:
    print(f"  [{r['claim_id']}] {r['sub_type']} - ${r['amount']:,.0f} ({r['match_score']})")
print()

# 4. Use ask_about_claims (RAG)
print("--- Tool: ask_about_claims (RAG) ---")
resp = handle_mcp({"jsonrpc": "2.0", "id": 4, "method": "tools/call", "params": {"name": "ask_about_claims", "arguments": {"question": "What are our most expensive open property claims?"}}})
rag_result = json.loads(resp["result"]["content"][0]["text"])
print(f"  Answer: {rag_result['answer'][:300]}")
print(f"  Sources: {rag_result['sources']}")
print()

# 5. Dashboard
print("--- Tool: dashboard ---")
resp = handle_mcp({"jsonrpc": "2.0", "id": 5, "method": "tools/call", "params": {"name": "dashboard", "arguments": {}}})
dash = json.loads(resp["result"]["content"][0]["text"])
print(f"  Total claims: {dash['total_claims']}")
print(f"  Total exposure: {dash['total_exposure']}")
print(f"  By type: {json.dumps(dash['by_type'])}")""",
                "expected_output_contains": None,
            },
            {
                "type": "concept",
                "title": "What You Built",
                "content": """Congratulations! You've built a complete AI engineering stack:

**Course 1: Vector Databases**
- Weaviate schema design and data loading
- Semantic search with embeddings
- Keyword vs semantic comparison

**Course 2: Claude API**
- API calls, system prompts, multi-turn conversations
- Prompt engineering: few-shot, chain-of-thought, XML tags
- Tool use and structured output

**Course 3: MCP Protocol**
- MCP server architecture
- Tool and resource exposure
- Claude + MCP integration

**This Course: Applied AI Engineering**
- **RAG**: Vector search → context injection → grounded generation
- **Multi-agent pipelines**: Classifier → Assessor → Router → Reporter → Supervisor
- **Fraud detection**: Embedding similarity → LLM reasoning → batch processing
- **MCP-wrapped AI API**: Everything exposed as discoverable tools

**The pattern you should take away:**

Every production AI system follows this architecture:
1. **Data layer** (vector DB, SQL, APIs) → retrieves relevant context
2. **Reasoning layer** (LLM with prompts) → processes and decides
3. **Action layer** (tools, APIs, MCP) → executes decisions
4. **Orchestration layer** (agents, pipelines) → coordinates the flow

You now have hands-on experience building each layer. Go build something real.""",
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
