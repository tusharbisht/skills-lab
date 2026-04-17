"""Course: LangChain — Building LLM-powered applications with chains, agents, and tools."""

MODULES = [
    {
        "id": 1,
        "title": "Why LangChain?",
        "subtitle": "The framework that tames LLM complexity",
        "estimated_time": "25 min",
        "objectives": [
            "Understand why raw LLM API calls become unmanageable at scale",
            "Learn the core LangChain abstractions: Models, Prompts, Chains, Agents, Tools, Memory",
            "Build your first LangChain chain with prompt templates",
        ],
        "steps": [
            {
                "title": "The Problem: Raw LLM Calls Get Messy Fast",
                "type": "interactive",
                "exercise_type": "code_complexity_demo",
                "content": """<h3>Why Do We Need a Framework?</h3>
<p>When you start building LLM-powered applications, your first API call feels magical. But as requirements grow, you quickly find yourself writing custom code for:</p>
<ul>
    <li><strong>Prompt templates</strong> — injecting variables into prompts, managing system messages</li>
    <li><strong>Chaining calls</strong> — feeding one LLM's output as another's input</li>
    <li><strong>Parsing outputs</strong> — extracting structured data from free-text responses</li>
    <li><strong>Managing memory</strong> — maintaining conversation context across calls</li>
    <li><strong>Connecting tools</strong> — letting the LLM search databases, call APIs, run calculations</li>
</ul>

<p><strong>Click each pipeline step below</strong> to see how code grows without a framework vs. with LangChain.</p>

<h3>A Real Example: Insurance Claims Processing</h3>
<p>Imagine building a claims processing pipeline with 5 chained LLM calls. Without a framework, you end up with spaghetti code. <strong>LangChain</strong> provides composable abstractions so each step is a clean, reusable building block.</p>""",
                "demo_data": {
                    "pipeline_steps": [
                        {"name": "Prompt Template", "without": "prompt = f\"You are a {role}. The claim is: {claim}\"\n# What about escaping? Multi-turn? Versioning?", "with": "prompt = ChatPromptTemplate.from_messages([\n    (\"system\", \"You are a {role}\"),\n    (\"user\", \"The claim is: {claim}\")\n])"},
                        {"name": "Chain Two Calls", "without": "result1 = call_llm(prompt1.format(claim=claim))\nparsed = json.loads(result1)\nresult2 = call_llm(prompt2.format(category=parsed['category']))\n# Error handling? Retries? Logging?", "with": "chain = classify_prompt | model | parser | summarize_prompt | model\nresult = chain.invoke({\"claim\": claim})"},
                        {"name": "Add Memory", "without": "history = []\ndef chat(msg):\n    history.append({\"role\": \"user\", \"content\": msg})\n    resp = call_llm(history)\n    history.append({\"role\": \"assistant\", \"content\": resp})\n    # Truncation? Summarization? Token limits?", "with": "memory = ConversationBufferMemory()\nchain = ConversationChain(llm=model, memory=memory)\nchain.predict(input=msg)"},
                        {"name": "Add Tools", "without": "if 'search' in response:\n    results = search_db(parse_query(response))\n    response2 = call_llm(f\"{response}\\nResults: {results}\")\nelif 'calculate' in response:\n    # More parsing... more if/else...", "with": "tools = [SearchTool(), CalculatorTool()]\nagent = create_react_agent(model, tools)\nagent.invoke({\"input\": query})"},
                    ],
                    "line_counts": {"without": 187, "with": 34},
                    "insight": "A real claims processing pipeline: 187 lines of fragile custom code vs 34 lines with LangChain. And the LangChain version gets streaming, async, and error handling for free.",
                },
            },
            {
                "title": "Core Concepts Overview",
                "type": "concept",
                "content": """<h3>The Six Building Blocks of LangChain</h3>
<p>LangChain organizes LLM application development around six core abstractions:</p>

<ul>
    <li><strong>Models</strong> — Wrappers around LLM providers (Anthropic, OpenAI, etc.). You swap models without changing your application logic. <code>ChatAnthropic(model="claude-haiku-4-5-20251001")</code></li>
    <li><strong>Prompts</strong> — Templates with variables that get filled at runtime. No more f-string spaghetti. <code>ChatPromptTemplate.from_messages([("system", "..."), ("user", "{input}")])</code></li>
    <li><strong>Chains</strong> — Compose multiple steps into a pipeline. Each step's output feeds into the next. Think of them as Unix pipes for LLMs.</li>
    <li><strong>Agents</strong> — Instead of a fixed chain, the LLM <em>decides</em> what to do next. It observes, thinks, picks a tool, acts, and repeats until the task is done.</li>
    <li><strong>Tools</strong> — External capabilities the agent can use: search a database, call an API, run a calculation, read a file.</li>
    <li><strong>Memory</strong> — Conversation state that persists across calls. The LLM is stateless by default — memory fixes that.</li>
</ul>

<h3>How They Fit Together</h3>
<p>A typical LangChain application looks like this:</p>
<pre><code>User Input
    → Prompt Template (fills in variables)
    → Model (generates response)
    → Output Parser (extracts structured data)
    → Next Chain Step or Final Output</code></pre>
<p>For more complex scenarios, an <strong>Agent</strong> wraps this loop and decides which <strong>Tools</strong> to call, using <strong>Memory</strong> to track what has happened so far.</p>""",
            },
            {
                "title": "Your First LangChain Chain",
                "type": "code",
                "content": """<p>Let's build a simple chain: a <strong>prompt template</strong> that classifies insurance claims. We use simulated LLM responses so you don't need API keys to follow along.</p>
<p>The key concept here is <strong>separation of concerns</strong>: the prompt template handles formatting, the model handles reasoning, and the output parser handles extraction. Even in this simple example, you can see how each piece is reusable.</p>""",
                "code": """from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

# Define a prompt template
prompt = ChatPromptTemplate.from_messages([
    ("system", "You are an insurance claims classifier. Classify the claim into exactly one category: Auto, Property, Liability, or Health."),
    ("user", "Claim: {claim_description}")
])

# Simulate the chain (in production, you'd use ChatAnthropic or ChatOpenAI)
claim = "Water pipe burst in the basement causing flooding and damage to the furnace"

# Format the prompt
formatted = prompt.format(claim_description=claim)
print("Formatted prompt:")
print(formatted)
print()

# Simulate LLM response
response = "Property"
print(f"Classification: {response}")
print(f"Chain completed: prompt template → LLM → output parser")""",
                "expected_output": """Formatted prompt:
System: You are an insurance claims classifier. Classify the claim into exactly one category: Auto, Property, Liability, or Health.
Human: Claim: Water pipe burst in the basement causing flooding and damage to the furnace

Classification: Property
Chain completed: prompt template → LLM → output parser""",
            },
            {
                "title": "Exercise: Structured Claim Summary",
                "type": "exercise",
                "exercise_type": "code_exercise",
                "content": """<h3>Your Turn: Build a Claim Summary Chain</h3>
<p>Build a chain that takes a claim description and outputs a <strong>structured summary</strong> with two fields:</p>
<ul>
    <li><strong>category</strong> — the claim type (Auto, Property, Liability, or Health)</li>
    <li><strong>severity</strong> — how severe the claim is (Low, Medium, High, or Critical)</li>
</ul>
<p>Use <code>ChatPromptTemplate</code> to create a prompt that asks for both fields. Simulate the LLM response and print the result as a dictionary.</p>
<p><em>Hint:</em> You can format the output as a Python dictionary with <code>"category"</code> and <code>"severity"</code> keys.</p>""",
                "code": """from langchain_core.prompts import ChatPromptTemplate

# TODO: Create a prompt template that asks for category AND severity
prompt = ChatPromptTemplate.from_messages([
    ("system", "You are an insurance claims analyst. Given a claim description, determine the category (Auto, Property, Liability, Health) and severity (Low, Medium, High, Critical)."),
    ("user", "Claim: {claim_description}")
])

claim = "Rear-ended at a stoplight, minor bumper damage, no injuries"

# TODO: Format the prompt
formatted = prompt.format(claim_description=claim)
print("Prompt sent to LLM:")
print(formatted)
print()

# TODO: Simulate the structured response
result = {
    "category": "___",   # Fill in the correct category
    "severity": "___"    # Fill in the correct severity
}

print(f"Structured summary: {result}")""",
                "validation": {
                    "type": "output_contains",
                    "expected": ["category", "severity"],
                },
                "hints": [
                    "For a minor rear-end collision with no injuries, the category is 'Auto' and the severity is 'Low'.",
                    "Replace the '___' placeholders with the correct values: \"Auto\" and \"Low\".",
                ],
            },
        ],
    },
    {
        "id": 2,
        "title": "Chains & LCEL",
        "subtitle": "Compose powerful pipelines with the pipe operator",
        "estimated_time": "30 min",
        "objectives": [
            "Understand LangChain Expression Language (LCEL) and the pipe operator",
            "Build multi-step chains that pass data between stages",
            "Use RunnableParallel to run chain steps simultaneously",
        ],
        "steps": [
            {
                "title": "LangChain Expression Language (LCEL)",
                "type": "concept",
                "content": """<h3>The Pipe Operator for LLMs</h3>
<p>LCEL (LangChain Expression Language) is the modern way to compose chains in LangChain. It uses the <strong>pipe operator</strong> <code>|</code> to connect steps:</p>
<pre><code>chain = prompt | model | parser</code></pre>
<p>This reads naturally: <em>"Take the prompt, pipe it to the model, pipe the result to the parser."</em></p>

<h3>Why LCEL?</h3>
<p>When you compose chains with LCEL, you get these capabilities <strong>for free</strong>:</p>
<ul>
    <li><strong>Streaming</strong> — stream tokens as they're generated, no extra code</li>
    <li><strong>Batch processing</strong> — run multiple inputs through the chain in parallel</li>
    <li><strong>Async support</strong> — <code>await chain.ainvoke()</code> works automatically</li>
    <li><strong>Fallbacks</strong> — <code>chain.with_fallbacks([backup_chain])</code> for resilience</li>
    <li><strong>Retries</strong> — <code>chain.with_retry()</code> handles transient failures</li>
</ul>

<h3>Key LCEL Components</h3>
<ul>
    <li><code>RunnablePassthrough</code> — passes input through unchanged, useful for injecting data into parallel branches</li>
    <li><code>RunnableParallel</code> — runs multiple chains simultaneously and collects results into a dict</li>
    <li><code>RunnableLambda</code> — wraps any Python function as a chain step</li>
</ul>

<p>Think of LCEL as building a data pipeline where each step transforms the data and passes it to the next step.</p>""",
            },
            {
                "title": "Multi-Step Chain: Classify Then Summarize",
                "type": "code",
                "content": """<p>Let's build a <strong>two-step chain</strong>: first classify a claim, then generate a summary based on that classification. This demonstrates how one step's output feeds into the next.</p>
<p>In a real application, each step would call an LLM. Here we simulate the responses to focus on the <strong>chain composition pattern</strong>.</p>""",
                "code": """from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnableLambda

# Step 1: Classification prompt
classify_prompt = ChatPromptTemplate.from_messages([
    ("system", "Classify this insurance claim as: Auto, Property, Liability, or Health. Reply with just the category."),
    ("user", "Claim: {claim_description}")
])

# Step 2: Summary prompt (uses the classification result)
summary_prompt = ChatPromptTemplate.from_messages([
    ("system", "You are an insurance analyst. Write a one-sentence summary for a {category} claim."),
    ("user", "Original claim: {claim_description}")
])

# Simulate LLM calls as functions
def simulate_classify(formatted_prompt):
    \"\"\"Simulates the classification LLM call.\"\"\"
    if "water" in str(formatted_prompt).lower() or "pipe" in str(formatted_prompt).lower():
        return "Property"
    elif "car" in str(formatted_prompt).lower() or "vehicle" in str(formatted_prompt).lower():
        return "Auto"
    return "Liability"

def simulate_summary(formatted_prompt):
    \"\"\"Simulates the summary LLM call.\"\"\"
    return "Property claim involving water damage to residential basement; recommend adjuster inspection within 48 hours."

# Build the chain manually (LCEL concept demonstration)
claim = "Water pipe burst in the basement causing flooding and damage to the furnace"

print("=== Step 1: Classification ===")
step1_formatted = classify_prompt.format(claim_description=claim)
classification = simulate_classify(step1_formatted)
print(f"Input: {claim}")
print(f"Classification: {classification}")
print()

print("=== Step 2: Summary ===")
step2_formatted = summary_prompt.format(
    category=classification,
    claim_description=claim
)
summary = simulate_summary(step2_formatted)
print(f"Summary: {summary}")
print()

print("=== Full Chain Result ===")
result = {"classification": classification, "summary": summary}
print(f"chain output: {result}")
print()
print("In LCEL, this would be: classify_chain | summary_chain")""",
                "expected_output": """=== Step 1: Classification ===
Input: Water pipe burst in the basement causing flooding and damage to the furnace
Classification: Property

=== Step 2: Summary ===
Summary: Property claim involving water damage to residential basement; recommend adjuster inspection within 48 hours.

=== Full Chain Result ===
chain output: {'classification': 'Property', 'summary': 'Property claim involving water damage to residential basement; recommend adjuster inspection within 48 hours.'}

In LCEL, this would be: classify_chain | summary_chain""",
            },
            {
                "title": "Parallel Chains with RunnableParallel",
                "type": "code",
                "content": """<p>Sometimes you need to run <strong>multiple analyses simultaneously</strong>. For example, you might want to classify a claim <em>and</em> analyze its sentiment at the same time. <code>RunnableParallel</code> does exactly this — it runs multiple chains in parallel and collects results into a dictionary.</p>
<p>This is a major performance win: instead of running steps sequentially (2x latency), parallel steps run concurrently (1x latency).</p>""",
                "code": """from langchain_core.runnables import RunnableParallel, RunnableLambda

# Define parallel analysis functions (simulating LLM calls)
def classify_claim(input_dict):
    \"\"\"Classify the claim type.\"\"\"
    desc = input_dict["claim_description"].lower()
    if "water" in desc or "flood" in desc or "pipe" in desc:
        return "Property"
    elif "car" in desc or "collision" in desc or "vehicle" in desc:
        return "Auto"
    elif "slip" in desc or "injury" in desc:
        return "Liability"
    return "Health"

def analyze_sentiment(input_dict):
    \"\"\"Analyze the emotional tone of the claim.\"\"\"
    desc = input_dict["claim_description"].lower()
    if any(w in desc for w in ["urgent", "critical", "destroyed", "total loss"]):
        return {"sentiment": "Distressed", "urgency": "High"}
    elif any(w in desc for w in ["damage", "burst", "flooding"]):
        return {"sentiment": "Concerned", "urgency": "Medium"}
    return {"sentiment": "Neutral", "urgency": "Low"}

def estimate_severity(input_dict):
    \"\"\"Estimate claim severity.\"\"\"
    desc = input_dict["claim_description"].lower()
    if any(w in desc for w in ["destroyed", "total loss", "critical"]):
        return "Critical"
    elif any(w in desc for w in ["flooding", "burst", "significant"]):
        return "High"
    elif any(w in desc for w in ["damage", "broken"]):
        return "Medium"
    return "Low"

# Simulate RunnableParallel behavior
claim_input = {
    "claim_description": "Water pipe burst in the basement causing flooding and damage to the furnace"
}

print("=== Running 3 analyses in parallel ===")
print(f"Input: {claim_input['claim_description']}")
print()

# In real LCEL:
# parallel_chain = RunnableParallel(
#     classification=classify_chain,
#     sentiment=sentiment_chain,
#     severity=severity_chain,
# )
# result = parallel_chain.invoke(claim_input)

# Simulated parallel execution
results = {
    "classification": classify_claim(claim_input),
    "sentiment": analyze_sentiment(claim_input),
    "severity": estimate_severity(claim_input),
}

print("Classification:", results["classification"])
print("Sentiment:", results["sentiment"])
print("Severity:", results["severity"])
print()

print("=== Combined Result ===")
print(f"RunnableParallel output: {results}")
print()
print("All 3 analyses ran in parallel — total latency = max(individual latencies)")""",
                "expected_output": """=== Running 3 analyses in parallel ===
Input: Water pipe burst in the basement causing flooding and damage to the furnace

Classification: Property
Sentiment: {'sentiment': 'Concerned', 'urgency': 'Medium'}
Severity: High

=== Combined Result ===
RunnableParallel output: {'classification': 'Property', 'sentiment': {'sentiment': 'Concerned', 'urgency': 'Medium'}, 'severity': 'High'}

All 3 analyses ran in parallel — total latency = max(individual latencies)""",
            },
            {
                "title": "Exercise: Three-Step Processing Chain",
                "type": "exercise",
                "exercise_type": "code_exercise",
                "content": """<h3>Your Turn: Build a 3-Step Chain</h3>
<p>Build a processing chain with three sequential steps:</p>
<ol>
    <li><strong>Extract key facts</strong> — pull out the important details from the claim</li>
    <li><strong>Classify</strong> — determine the claim type based on the facts</li>
    <li><strong>Generate recommendation</strong> — suggest an action based on the classification</li>
</ol>
<p>Simulate each step as a function. The output of each step should feed into the next. Print the results of each step clearly labeled.</p>""",
                "code": """# Three-step claims processing chain

claim = "Customer's vehicle was struck by a falling tree branch during a storm, cracking the windshield and denting the roof"

# Step 1: Extract key facts
def extract_facts(description):
    # TODO: Return a dict with keys like "object", "cause", "damage"
    facts = {
        "facts": "___"  # Replace with extracted facts dict
    }
    return facts

# Step 2: Classify based on facts
def classify(facts):
    # TODO: Return a classification string
    classification = "___"  # Replace with correct classification
    return classification

# Step 3: Generate recommendation
def generate_recommendation(classification, facts):
    # TODO: Return a recommendation string
    recommendation = "___"  # Replace with a recommendation
    return recommendation

# Run the chain
print("=== Step 1: Extract Facts ===")
facts = extract_facts(claim)
print(f"facts: {facts}")
print()

print("=== Step 2: Classification ===")
classification = classify(facts)
print(f"classification: {classification}")
print()

print("=== Step 3: Recommendation ===")
recommendation = generate_recommendation(classification, facts)
print(f"recommendation: {recommendation}")""",
                "validation": {
                    "type": "output_contains",
                    "expected": ["facts", "classification", "recommendation"],
                },
                "hints": [
                    "For the facts step, extract details like: object='vehicle', cause='falling tree branch', damage='cracked windshield, dented roof'.",
                    "A vehicle damaged by a tree branch is an 'Auto' claim. Recommend 'Send mobile adjuster for windshield and body damage assessment'.",
                ],
            },
        ],
    },
    {
        "id": 3,
        "title": "Tools & Agents",
        "subtitle": "Let the LLM decide what to do next",
        "estimated_time": "30 min",
        "objectives": [
            "Understand when to use agents instead of fixed chains",
            "Define custom tools with name, description, and function",
            "Implement the agent reasoning loop: observe → think → act → observe",
        ],
        "steps": [
            {
                "title": "When Chains Aren't Enough",
                "type": "concept",
                "content": """<h3>Chains vs. Agents</h3>
<p>A <strong>chain</strong> follows a fixed path: Step A → Step B → Step C. The steps are determined at build time. But what if the right path depends on the input?</p>
<p>An <strong>agent</strong> lets the LLM <em>decide</em> which tools to use and in what order. The agent follows a loop:</p>
<ol>
    <li><strong>Observe</strong> — look at the current state and user request</li>
    <li><strong>Think</strong> — reason about what to do next</li>
    <li><strong>Act</strong> — call a tool or produce a final answer</li>
    <li><strong>Observe</strong> — look at the tool's result, then loop back to Think</li>
</ol>

<h3>Tool Definition</h3>
<p>Every tool needs three things:</p>
<ul>
    <li><strong>Name</strong> — a clear identifier (e.g., <code>search_claims</code>)</li>
    <li><strong>Description</strong> — tells the LLM when to use this tool</li>
    <li><strong>Function</strong> — the actual code that runs</li>
</ul>

<h3>Insurance Use Case</h3>
<p>Imagine a claims investigation agent with access to these tools:</p>
<ul>
    <li><code>search_claims</code> — search the claims database by keyword</li>
    <li><code>check_policy_limit</code> — look up coverage limits for a policy</li>
    <li><code>calculate_payout</code> — compute the payout after deductible</li>
    <li><code>flag_for_review</code> — escalate suspicious claims to a human</li>
</ul>
<p>Given a question like <em>"What's the payout for water damage claims under policy POL-123?"</em>, the agent figures out it needs to: search for claims → check the policy → calculate the payout. No hardcoded order needed.</p>""",
            },
            {
                "title": "Custom Tools and Agent Loop",
                "type": "code",
                "content": """<p>Let's define three tools and simulate how an agent reasons through a multi-step question. Watch how the agent <strong>decides</strong> which tool to call at each step based on what it has learned so far.</p>""",
                "code": """# Define tools as simple functions
tools = {
    "search_claims": {
        "description": "Search insurance claims by keyword",
        "fn": lambda query: [
            {"id": "CLM-001", "description": "Water damage to basement", "amount": 15000},
            {"id": "CLM-047", "description": "Flood damage from burst pipe", "amount": 22000},
        ]
    },
    "check_policy_limit": {
        "description": "Check the coverage limit for a policy",
        "fn": lambda policy_id: {"policy_id": policy_id, "limit": 50000, "deductible": 1000}
    },
    "calculate_payout": {
        "description": "Calculate payout after deductible",
        "fn": lambda amount, deductible: amount - deductible
    }
}

# Simulate agent reasoning
print("Agent received: 'What is the payout for water damage claims under policy POL-123?'")
print()
print("Step 1 — Agent thinks: I need to search for water damage claims")
results = tools["search_claims"]["fn"]("water damage")
print(f"  → search_claims('water damage') = {results}")
print()
print("Step 2 — Agent thinks: I need to check the policy limit")
policy = tools["check_policy_limit"]["fn"]("POL-123")
print(f"  → check_policy_limit('POL-123') = {policy}")
print()
print("Step 3 — Agent thinks: I can calculate the payout for CLM-001")
payout = tools["calculate_payout"]["fn"](15000, policy["deductible"])
print(f"  → calculate_payout(15000, 1000) = ${payout}")
print()
print("Agent: The payout for CLM-001 (water damage) under POL-123 is $14,000 after the $1,000 deductible.")""",
                "expected_output": """Agent received: 'What is the payout for water damage claims under policy POL-123?'

Step 1 — Agent thinks: I need to search for water damage claims
  → search_claims('water damage') = [{'id': 'CLM-001', 'description': 'Water damage to basement', 'amount': 15000}, {'id': 'CLM-047', 'description': 'Flood damage from burst pipe', 'amount': 22000}]

Step 2 — Agent thinks: I need to check the policy limit
  → check_policy_limit('POL-123') = {'policy_id': 'POL-123', 'limit': 50000, 'deductible': 1000}

Step 3 — Agent thinks: I can calculate the payout for CLM-001
  → calculate_payout(15000, 1000) = $14000

Agent: The payout for CLM-001 (water damage) under POL-123 is $14,000 after the $1,000 deductible.""",
            },
            {
                "title": "Tool Error Handling & Agent Fallbacks",
                "type": "code",
                "content": """<p>Real-world tools fail: databases time out, APIs return errors, inputs are invalid. A robust agent needs to <strong>handle errors gracefully</strong> and have <strong>fallback strategies</strong>. This example shows how an agent recovers when a tool call fails.</p>""",
                "code": """# Tools with error handling
def search_claims_db(query):
    \"\"\"Search claims — may fail if database is down.\"\"\"
    if query == "":
        raise ValueError("Search query cannot be empty")
    return [{"id": "CLM-101", "description": "Roof damage from hail", "amount": 8500}]

def search_claims_cache(query):
    \"\"\"Fallback: search the local cache if DB is down.\"\"\"
    return [{"id": "CLM-101", "description": "Roof damage from hail (cached)", "amount": 8500}]

def validate_policy(policy_id):
    \"\"\"Validate that a policy ID exists and is active.\"\"\"
    valid_policies = {"POL-100", "POL-200", "POL-300"}
    if policy_id not in valid_policies:
        return {"error": f"Policy {policy_id} not found", "valid": False}
    return {"policy_id": policy_id, "status": "active", "valid": True}

# Simulate agent with error handling
print("=== Scenario 1: Tool succeeds ===")
try:
    results = search_claims_db("hail damage")
    print(f"  search_claims_db('hail damage') = {results}")
except Exception as e:
    print(f"  Error: {e}")
    print("  Falling back to cache...")
    results = search_claims_cache("hail damage")
    print(f"  search_claims_cache('hail damage') = {results}")
print()

print("=== Scenario 2: Tool fails, agent uses fallback ===")
try:
    results = search_claims_db("")  # Empty query triggers error
    print(f"  search_claims_db('') = {results}")
except Exception as e:
    print(f"  Error: {e}")
    print("  Agent thinks: The search failed. Let me try the cache instead.")
    results = search_claims_cache("hail damage")
    print(f"  search_claims_cache('hail damage') = {results}")
print()

print("=== Scenario 3: Invalid input, agent adjusts ===")
policy_check = validate_policy("POL-999")
if not policy_check.get("valid"):
    print(f"  validate_policy('POL-999') = {policy_check}")
    print("  Agent thinks: Policy not found. I should inform the user and ask for a valid policy ID.")
else:
    print(f"  Policy is valid: {policy_check}")
print()

print("Key takeaway: Agents should handle errors, use fallbacks, and communicate failures clearly.")""",
                "expected_output": """=== Scenario 1: Tool succeeds ===
  search_claims_db('hail damage') = [{'id': 'CLM-101', 'description': 'Roof damage from hail', 'amount': 8500}]

=== Scenario 2: Tool fails, agent uses fallback ===
  Error: Search query cannot be empty
  Agent thinks: The search failed. Let me try the cache instead.
  search_claims_cache('hail damage') = [{'id': 'CLM-101', 'description': 'Roof damage from hail (cached)', 'amount': 8500}]

=== Scenario 3: Invalid input, agent adjusts ===
  validate_policy('POL-999') = {'error': 'Policy POL-999 not found', 'valid': False}
  Agent thinks: Policy not found. I should inform the user and ask for a valid policy ID.

Key takeaway: Agents should handle errors, use fallbacks, and communicate failures clearly.""",
            },
            {
                "title": "Exercise: Claims Investigation Agent",
                "type": "exercise",
                "exercise_type": "code_exercise",
                "content": """<h3>Your Turn: Build an Investigation Agent</h3>
<p>Create a simple agent with <strong>2 custom tools</strong> for investigating a suspicious claim:</p>
<ul>
    <li><code>lookup_claim_history</code> — returns past claims for a customer</li>
    <li><code>check_fraud_indicators</code> — checks for fraud red flags</li>
</ul>
<p>Simulate the agent reasoning through a scenario where a customer has filed 3 claims in 6 months. The agent should use both tools and arrive at a conclusion.</p>""",
                "code": """# Define your investigation tools
tools = {
    "lookup_claim_history": {
        "description": "Look up past claims for a customer",
        "fn": lambda customer_id: "___"  # TODO: Return a list of past claims
    },
    "check_fraud_indicators": {
        "description": "Check for fraud red flags",
        "fn": lambda claim_history: "___"  # TODO: Return fraud analysis
    }
}

# Simulate agent investigation
print("=== Claims Investigation Agent ===")
print("agent received: 'Investigate customer CUST-456 for potential fraud'")
print()

# TODO: Step 1 — agent uses lookup_claim_history tool
print("Step 1 — agent thinks: I need to look up this customer's claim history")
history = tools["lookup_claim_history"]["fn"]("CUST-456")
print(f"  → tool: lookup_claim_history('CUST-456') = {history}")
print()

# TODO: Step 2 — agent uses check_fraud_indicators tool
print("Step 2 — agent thinks: Let me check for fraud indicators")
fraud_check = tools["check_fraud_indicators"]["fn"](history)
print(f"  → tool: check_fraud_indicators(history) = {fraud_check}")
print()

# TODO: agent produces final conclusion
print("agent conclusion: ___")""",
                "validation": {
                    "type": "output_contains",
                    "expected": ["tool", "agent"],
                },
                "hints": [
                    "For lookup_claim_history, return a list of 3 claims like: [{'id': 'CLM-201', 'date': '2024-01', 'amount': 5000}, ...]",
                    "For check_fraud_indicators, return something like: {'risk_level': 'High', 'flags': ['3 claims in 6 months', 'escalating amounts']}",
                ],
            },
        ],
    },
    {
        "id": 4,
        "title": "Memory & Conversation Chains",
        "subtitle": "Give your LLM applications persistent context",
        "estimated_time": "25 min",
        "objectives": [
            "Understand why LLMs need external memory management",
            "Compare memory types: Buffer, Summary, and Window",
            "Build a multi-turn conversation chain that maintains context",
        ],
        "steps": [
            {
                "title": "The Memory Problem",
                "type": "concept",
                "content": """<h3>LLMs Are Stateless</h3>
<p>Every LLM API call starts fresh. The model has <strong>no memory</strong> of previous calls. When a user says <em>"What about the second claim?"</em> in turn 3, the LLM has no idea what "the second claim" refers to — unless you <em>explicitly</em> pass the conversation history.</p>

<h3>LangChain Memory Types</h3>
<p>LangChain provides several memory strategies, each with different tradeoffs:</p>

<ul>
    <li><strong>ConversationBufferMemory</strong> — stores <em>every</em> message verbatim. Simple and accurate, but grows without bound. Good for short conversations (under ~20 turns).</li>
    <li><strong>ConversationSummaryMemory</strong> — periodically summarizes older messages into a compact summary. Uses an LLM call to summarize. Good for long conversations where you need the gist but not exact quotes.</li>
    <li><strong>ConversationWindowMemory (k=N)</strong> — keeps only the last <em>N</em> messages. Simple and bounded, but earlier context is lost completely. Good for task-focused interactions where only recent context matters.</li>
</ul>

<h3>When to Use Each</h3>
<table>
    <tr><th>Memory Type</th><th>Best For</th><th>Tradeoff</th></tr>
    <tr><td>Buffer</td><td>Short chats, debugging</td><td>Token cost grows linearly</td></tr>
    <tr><td>Summary</td><td>Long conversations</td><td>Extra LLM calls for summarization</td></tr>
    <tr><td>Window (k=5)</td><td>Task-focused assistants</td><td>Loses old context entirely</td></tr>
</table>

<p>In practice, many production applications use <strong>ConversationSummaryMemory</strong> or a hybrid approach: keep the last few messages verbatim and summarize everything older.</p>""",
            },
            {
                "title": "Claims Assistant with Conversation Memory",
                "type": "code",
                "content": """<p>Let's build a <strong>claims assistant</strong> that remembers the conversation context. We'll simulate a multi-turn dialogue where the assistant uses memory to understand references like <em>"that claim"</em> and <em>"the deductible"</em> without the user repeating details.</p>""",
                "code": """# Simulated conversation memory (ConversationBufferMemory pattern)
class SimpleMemory:
    def __init__(self):
        self.history = []

    def add_message(self, role, content):
        self.history.append({"role": role, "content": content})

    def get_context(self):
        return "\\n".join(
            f"{msg['role'].upper()}: {msg['content']}"
            for msg in self.history
        )

    def __len__(self):
        return len(self.history)

# Simulated claims assistant with memory
def claims_assistant(user_input, memory):
    \"\"\"Process user input with conversation memory.\"\"\"
    context = memory.get_context()

    # Simulate LLM responses based on conversation state
    if "file a claim" in user_input.lower() or "new claim" in user_input.lower():
        response = "I can help you file a claim. What type of damage occurred? (Auto, Property, Health, Liability)"
    elif "water" in user_input.lower() or "pipe" in user_input.lower():
        response = "I've recorded this as a Property claim for water damage. Your policy POL-555 has a $1,000 deductible and $50,000 coverage limit. Would you like to proceed?"
    elif "yes" in user_input.lower() or "proceed" in user_input.lower():
        # Memory lets us know what "proceed" refers to
        response = "Claim CLM-789 has been filed for water/pipe damage under policy POL-555. A claims adjuster will contact you within 24 hours. Is there anything else?"
    elif "deductible" in user_input.lower():
        # Memory lets us reference previous context
        response = "Based on our earlier discussion, your deductible for this Property claim (CLM-789) is $1,000. This will be subtracted from the approved payout amount."
    else:
        response = "I'm here to help with your insurance claims. What would you like to do?"

    memory.add_message("user", user_input)
    memory.add_message("assistant", response)
    return response

# Run multi-turn conversation
memory = SimpleMemory()
print("=== Claims Assistant with Memory ===")
print()

turns = [
    "I need to file a new claim",
    "A pipe burst and flooded my basement",
    "Yes, please proceed",
    "Wait, what was my deductible again?",
]

for i, user_msg in enumerate(turns, 1):
    print(f"--- Turn {i} ---")
    print(f"User: {user_msg}")
    response = claims_assistant(user_msg, memory)
    print(f"Assistant: {response}")
    print(f"[memory size: {len(memory)} messages]")
    print()

print("=== Full Conversation Memory ===")
print(memory.get_context())""",
                "expected_output": """=== Claims Assistant with Memory ===

--- Turn 1 ---
User: I need to file a new claim
Assistant: I can help you file a claim. What type of damage occurred? (Auto, Property, Health, Liability)
[memory size: 2 messages]

--- Turn 2 ---
User: A pipe burst and flooded my basement
Assistant: I've recorded this as a Property claim for water damage. Your policy POL-555 has a $1,000 deductible and $50,000 coverage limit. Would you like to proceed?
[memory size: 4 messages]

--- Turn 3 ---
User: Yes, please proceed
Assistant: Claim CLM-789 has been filed for water/pipe damage under policy POL-555. A claims adjuster will contact you within 24 hours. Is there anything else?
[memory size: 6 messages]

--- Turn 4 ---
User: Wait, what was my deductible again?
Assistant: Based on our earlier discussion, your deductible for this Property claim (CLM-789) is $1,000. This will be subtracted from the approved payout amount.
[memory size: 8 messages]

=== Full Conversation Memory ===
USER: I need to file a new claim
ASSISTANT: I can help you file a claim. What type of damage occurred? (Auto, Property, Health, Liability)
USER: A pipe burst and flooded my basement
ASSISTANT: I've recorded this as a Property claim for water damage. Your policy POL-555 has a $1,000 deductible and $50,000 coverage limit. Would you like to proceed?
USER: Yes, please proceed
ASSISTANT: Claim CLM-789 has been filed for water/pipe damage under policy POL-555. A claims adjuster will contact you within 24 hours. Is there anything else?
USER: Wait, what was my deductible again?
ASSISTANT: Based on our earlier discussion, your deductible for this Property claim (CLM-789) is $1,000. This will be subtracted from the approved payout amount.""",
            },
            {
                "title": "Exercise: Multi-Turn Conversation Chain",
                "type": "exercise",
                "exercise_type": "code_exercise",
                "content": """<h3>Your Turn: Build a Conversation Chain with Memory</h3>
<p>Build a conversation chain that maintains context across <strong>3 turns</strong> of a claims discussion:</p>
<ol>
    <li>Turn 1: Customer reports a car accident</li>
    <li>Turn 2: Customer provides additional details (other driver, location)</li>
    <li>Turn 3: Customer asks about next steps — assistant should reference details from turns 1 and 2</li>
</ol>
<p>Use the <code>SimpleMemory</code> class pattern from the previous example. The key test: does turn 3's response show awareness of information from turns 1 and 2?</p>""",
                "code": """# Conversation memory
class SimpleMemory:
    def __init__(self):
        self.history = []

    def add_message(self, role, content):
        self.history.append({"role": role, "content": content})

    def get_context(self):
        return "\\n".join(
            f"{msg['role'].upper()}: {msg['content']}"
            for msg in self.history
        )

def auto_claims_assistant(user_input, memory):
    \"\"\"TODO: Implement a claims assistant that uses memory for context.\"\"\"
    context = memory.get_context()

    # TODO: Add response logic for each turn
    # Turn 1: Customer reports an accident
    # Turn 2: Customer gives details (other driver, location)
    # Turn 3: Customer asks about next steps (reference earlier details)
    response = "___"  # Replace with your logic

    memory.add_message("user", user_input)
    memory.add_message("assistant", response)
    return response

# Run the conversation
memory = SimpleMemory()
print("=== Auto Claims Conversation Chain ===")
print()

# TODO: Define 3 conversation turns
turns = [
    "___",  # Turn 1: Report the accident
    "___",  # Turn 2: Provide details
    "___",  # Turn 3: Ask about next steps
]

for i, user_msg in enumerate(turns, 1):
    print(f"--- Turn {i} ---")
    print(f"User: {user_msg}")
    response = auto_claims_assistant(user_msg, memory)
    print(f"Assistant: {response}")
    print()

print("=== memory contents ===")
print(f"conversation history ({len(memory.history)} messages):")
print(memory.get_context())""",
                "validation": {
                    "type": "output_contains",
                    "expected": ["memory", "conversation"],
                },
                "hints": [
                    "For Turn 1, use something like: 'I was in a car accident on Highway 101'. For the response, ask for details.",
                    "For Turn 3, the assistant's response should mention details from Turn 1 (the accident) and Turn 2 (the other driver or location) to prove memory is working.",
                ],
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
            "step_count": len(m["steps"]),
            "estimated_time": m["estimated_time"],
            "objectives": m["objectives"],
        }
        for m in MODULES
    ]


def get_module(module_id: int):
    for m in MODULES:
        if m["id"] == module_id:
            return m
    return None
