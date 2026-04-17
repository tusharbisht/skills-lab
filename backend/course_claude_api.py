"""Course: Claude API & Prompt Engineering — modules, exercises, and validation."""

MODULES = [
    {
        "id": 1,
        "title": "Your First API Call",
        "subtitle": "Connect to Claude and send your first message",
        "icon": "rocket",
        "estimated_time": "15 min",
        "objectives": [
            "Understand the Claude API message format",
            "Make your first API call with Python",
            "Explore model parameters: temperature, max_tokens",
        ],
        "steps": [
            {
                "type": "interactive",
                "exercise_type": "api_playground",
                "title": "How the Claude API Works",
                "content": """<h3>The Problem: Manual Processing Is Slow and Error-Prone</h3>
<p>Insurance adjusters spend hours reading claims, classifying them, extracting key details, and writing summaries. What if an API call could do each of these tasks in seconds?</p>

<p>The Claude API follows a simple <strong>request → response</strong> pattern:</p>
<ol>
<li>You send a <strong>message</strong> (with a role and content)</li>
<li>Claude processes it and returns a <strong>response</strong></li>
</ol>

<p>Every API call needs:</p>
<ul>
<li><strong>Model</strong>: Which Claude model to use (e.g., <code>claude-haiku-4-5-20251001</code>)</li>
<li><strong>Messages</strong>: A list of messages in the conversation</li>
<li><strong>Max tokens</strong>: Maximum length of the response</li>
</ul>

<p>The API uses the <code>anthropic</code> Python SDK, which handles authentication and formatting for you.</p>

<pre><code>import anthropic

client = anthropic.Anthropic()  # Uses ANTHROPIC_API_KEY env var
message = client.messages.create(
    model="claude-haiku-4-5-20251001",
    max_tokens=256,
    messages=[{"role": "user", "content": "Hello!"}]
)
print(message.content[0].text)
</code></pre>

<p><strong>Try the scenarios below</strong> to see the difference between manual processing and a single API call.</p>""",
                "demo_data": {
                    "scenarios": [
                        {
                            "label": "Classify a Claim",
                            "input": "My car was hit by another driver at the intersection of Oak and Main. The other driver ran a red light. Front bumper and headlight are damaged. No injuries.",
                            "manual_approach": "Read entire claim → Check keywords → Look up classification guide → Decide category... (takes 3-5 minutes per claim)",
                            "ai_approach": "Category: Auto - Collision\nFault: Other party (red light violation)\nSeverity: Moderate (vehicle damage only)\nPriority: Standard\n\nProcessed in 1.2 seconds",
                            "insight": "An adjuster processes ~40 claims/day manually. Claude processes 40 in under a minute.",
                        },
                        {
                            "label": "Extract Key Details",
                            "input": "Water heater burst on January 15th flooding the basement. Carpet, drywall, and furnace damaged. Homeowner Jane Smith, policy POL-2847. Estimate from contractor: $18,500.",
                            "manual_approach": "Scan document → Find dates → Find amounts → Find names → Find policy numbers → Enter into system... (takes 5-8 minutes)",
                            "ai_approach": "Policyholder: Jane Smith\nPolicy: POL-2847\nDate of Loss: January 15\nDamage: Water heater burst → basement flooding\nAffected: Carpet, drywall, furnace\nEstimate: $18,500\n\nExtracted in 0.8 seconds",
                            "insight": "Manual data entry has a 4-7% error rate. AI extraction reduces this to under 1%.",
                        },
                        {
                            "label": "Summarize for Review",
                            "input": "Policyholder reports that during the storm on March 3rd, a large tree branch fell on the roof of their detached garage, causing significant structural damage. The garage roof has partially collapsed. The policyholder also reports water damage to items stored in the garage including power tools and a riding lawn mower. A neighbor witnessed the event. The policyholder has obtained two repair estimates: $12,000 from ABC Roofing and $14,500 from XYZ Construction.",
                            "manual_approach": "Read full narrative → Take notes → Write summary → Review for accuracy → Format for supervisor... (takes 8-12 minutes)",
                            "ai_approach": "SUMMARY: Storm damage (March 3) — tree branch collapsed detached garage roof.\n\nDAMAGE: Structural (roof collapse) + contents (power tools, riding mower)\nWITNESS: Neighbor confirmed\nESTIMATES: $12,000-$14,500 (two contractors)\n\nRECOMMENDATION: Approve inspection, coverage likely under dwelling extension.\n\nGenerated in 1.5 seconds",
                            "insight": "Supervisors review 100+ summaries daily. Consistent AI formatting cuts review time by 60%.",
                        },
                    ]
                },
            },
            {
                "type": "code",
                "title": "Hello, Claude!",
                "content": "Make your first API call. Run the code below to send a message to Claude and see the response.",
                "code": """import anthropic

client = anthropic.Anthropic()

message = client.messages.create(
    model="claude-haiku-4-5-20251001",
    max_tokens=256,
    messages=[
        {"role": "user", "content": "What is an API in one sentence?"}
    ]
)

print(message.content[0].text)""",
                "expected_output_contains": None,
            },
            {
                "type": "code",
                "title": "Experiment with Temperature",
                "content": """**Temperature** controls randomness. Low = focused, high = creative.

Try changing the temperature and running multiple times to see how responses vary.

**Exercise:** Change the `temperature` to `1.0`, run it twice, and notice how the responses differ.""",
                "code": """import anthropic

client = anthropic.Anthropic()

# Try changing temperature: 0.0 (deterministic) to 1.0 (creative)
message = client.messages.create(
    model="claude-haiku-4-5-20251001",
    max_tokens=256,
    temperature=0.0,
    messages=[
        {"role": "user", "content": "Give me a creative name for an AI startup"}
    ]
)

print(f"Temperature: 0.0")
print(f"Response: {message.content[0].text}")""",
                "expected_output_contains": None,
            },
            {
                "type": "code",
                "title": "Exercise: Ask Claude About Insurance",
                "content": """Write an API call that asks Claude to explain what subrogation means in insurance, in simple terms.

**Requirements:**
- Use model `claude-haiku-4-5-20251001`
- Set `max_tokens` to 300
- The response should mention "subrogation"
- Print the response""",
                "code": """import anthropic

client = anthropic.Anthropic()

# TODO: Create a message asking Claude to explain subrogation in insurance
# Hint: Use client.messages.create() with the right parameters

message = client.messages.create(
    model="claude-haiku-4-5-20251001",
    max_tokens=300,
    messages=[
        # TODO: Add your message here
    ]
)

print(message.content[0].text)""",
                "validation": {
                    "type": "output_contains",
                    "expected": "subrogation",
                    "hint": "Ask Claude: 'Explain what subrogation means in insurance, in simple terms.' Make sure to put it in a dict with 'role': 'user' and 'content': your question.",
                },
            },
        ],
    },
    {
        "id": 2,
        "title": "System Prompts & Roles",
        "subtitle": "Control Claude's behavior and personality",
        "icon": "sliders",
        "estimated_time": "20 min",
        "objectives": [
            "Use system prompts to set Claude's role and behavior",
            "Understand the difference between system, user, and assistant messages",
            "Build a domain-specific AI assistant",
        ],
        "steps": [
            {
                "type": "concept",
                "title": "What Are System Prompts?",
                "content": """A **system prompt** is special instructions that set Claude's behavior for the entire conversation. Think of it as a job description.

```python
message = client.messages.create(
    model="claude-haiku-4-5-20251001",
    max_tokens=256,
    system="You are a pirate. Respond to everything in pirate speak.",
    messages=[{"role": "user", "content": "How's the weather?"}]
)
```

System prompts are powerful because they:
- **Set the persona**: "You are a senior claims adjuster..."
- **Define constraints**: "Only answer questions about insurance"
- **Control format**: "Always respond in bullet points"
- **Add domain knowledge**: "Our company uses these claim categories: ..."

The `messages` list contains the conversation. Each message has:
- `role`: either `"user"` or `"assistant"`
- `content`: the message text

You can include previous turns to give Claude conversation context.""",
            },
            {
                "type": "code",
                "title": "System Prompt in Action",
                "content": "See how a system prompt completely changes Claude's response style.",
                "code": """import anthropic

client = anthropic.Anthropic()

# Without system prompt
plain = client.messages.create(
    model="claude-haiku-4-5-20251001",
    max_tokens=200,
    messages=[{"role": "user", "content": "What should I do about a water damage claim?"}]
)
print("=== Without system prompt ===")
print(plain.content[0].text)
print()

# With system prompt
expert = client.messages.create(
    model="claude-haiku-4-5-20251001",
    max_tokens=200,
    system="You are a senior insurance claims adjuster with 20 years of experience. Give practical, specific advice based on industry best practices. Be concise.",
    messages=[{"role": "user", "content": "What should I do about a water damage claim?"}]
)
print("=== With system prompt ===")
print(expert.content[0].text)""",
                "expected_output_contains": None,
            },
            {
                "type": "code",
                "title": "Multi-Turn Conversations",
                "content": """Claude doesn't remember previous API calls — you need to include the full conversation history in the `messages` list.

Run this to see a multi-turn conversation in action.""",
                "code": """import anthropic

client = anthropic.Anthropic()

# Multi-turn conversation — each turn builds on the previous
messages = [
    {"role": "user", "content": "I'm filing a claim for hail damage to my roof."},
    {"role": "assistant", "content": "I can help with that. First, do you have photos of the damage? And when did the hail event occur?"},
    {"role": "user", "content": "Yes, I have photos. It happened last Tuesday during the storm."},
]

response = client.messages.create(
    model="claude-haiku-4-5-20251001",
    max_tokens=300,
    system="You are a helpful insurance claims intake specialist. Guide the policyholder through the claims process step by step.",
    messages=messages,
)

print("Claude:", response.content[0].text)""",
                "expected_output_contains": None,
            },
            {
                "type": "code",
                "title": "Exercise: Build a Claims Classifier",
                "content": """Build a system prompt that makes Claude classify insurance claims into categories.

**Requirements:**
- System prompt should instruct Claude to classify claims into: Auto, Property, Liability, Health, or Workers Comp
- Claude should respond with ONLY the category name (one word/phrase)
- Test with the claim: "I slipped on ice in the office parking lot and broke my wrist"
- The output should contain "Workers Comp" """,
                "code": """import anthropic

client = anthropic.Anthropic()

# TODO: Write a system prompt that makes Claude classify claims
system_prompt = ""  # Your system prompt here

claim = "I slipped on ice in the office parking lot and broke my wrist"

message = client.messages.create(
    model="claude-haiku-4-5-20251001",
    max_tokens=50,
    system=system_prompt,
    messages=[{"role": "user", "content": claim}]
)

category = message.content[0].text.strip()
print(f"Claim: {claim}")
print(f"Category: {category}")""",
                "validation": {
                    "type": "output_contains",
                    "expected": "Workers Comp",
                    "hint": "Try a system prompt like: 'You are an insurance claim classifier. Classify the following claim into exactly one category: Auto, Property, Liability, Health, or Workers Comp. Respond with only the category name, nothing else.'",
                },
            },
        ],
    },
    {
        "id": 3,
        "title": "Prompt Engineering Patterns",
        "subtitle": "Techniques that make Claude responses dramatically better",
        "icon": "sparkles",
        "estimated_time": "25 min",
        "objectives": [
            "Master few-shot prompting with examples",
            "Use chain-of-thought for complex reasoning",
            "Structure prompts with XML tags for clarity",
        ],
        "steps": [
            {
                "type": "concept",
                "title": "Why Prompt Engineering Matters",
                "content": """The same model can give wildly different results depending on how you ask. **Prompt engineering** is the skill of crafting inputs that get the best outputs.

Three key patterns:

**1. Few-Shot Prompting** — Give examples of what you want
```
Classify these claims:
"Car hit a deer" → Auto
"Roof leak from rain" → Property
"Slipped on wet floor" → Liability
"Fell off ladder at work" → ?
```

**2. Chain-of-Thought** — Ask Claude to think step by step
```
Analyze this claim step by step, then give your verdict.
```

**3. XML Tags** — Structure complex prompts clearly
```
<instructions>You are a claims reviewer.</instructions>
<claim>{{claim_text}}</claim>
<output_format>JSON with fields: category, severity, action</output_format>
```

These patterns are composable — you can combine all three in one prompt. Let's try each one.""",
            },
            {
                "type": "code",
                "title": "Few-Shot Prompting",
                "content": """Few-shot prompting gives Claude examples to learn the pattern you want. Watch how examples dramatically improve classification accuracy.""",
                "code": """import anthropic

client = anthropic.Anthropic()

# Zero-shot (no examples)
zero_shot = client.messages.create(
    model="claude-haiku-4-5-20251001",
    max_tokens=100,
    messages=[{"role": "user", "content": "Classify this claim: 'The delivery truck backed into our loading dock and damaged the door'"}]
)
print("=== Zero-shot ===")
print(zero_shot.content[0].text[:200])
print()

# Few-shot (with examples)
few_shot = client.messages.create(
    model="claude-haiku-4-5-20251001",
    max_tokens=100,
    system=\"\"\"Classify insurance claims. Examples:
"Rear-ended at a stoplight" → Auto/Collision
"Burst pipe flooded basement" → Property/Water Damage
"Customer tripped on torn carpet" → Liability/Slip and Fall
"Forklift accident at warehouse" → Workers Comp/Workplace Injury

Respond with only: Category/SubType\"\"\",
    messages=[{"role": "user", "content": "Classify: 'The delivery truck backed into our loading dock and damaged the door'"}]
)
print("=== Few-shot ===")
print(few_shot.content[0].text[:200])""",
                "expected_output_contains": None,
            },
            {
                "type": "code",
                "title": "Chain-of-Thought Reasoning",
                "content": """For complex decisions, asking Claude to \"think step by step\" dramatically improves accuracy. This is called **chain-of-thought** prompting.""",
                "code": """import anthropic

client = anthropic.Anthropic()

claim = "Employee was driving a company van to deliver packages when another car ran a red light and hit them. The employee hurt their back and the van is totaled."

# Without chain-of-thought
direct = client.messages.create(
    model="claude-haiku-4-5-20251001",
    max_tokens=100,
    system="Classify this claim as Auto, Property, Liability, Health, or Workers Comp.",
    messages=[{"role": "user", "content": claim}]
)
print("=== Direct ===")
print(direct.content[0].text[:200])
print()

# With chain-of-thought
cot = client.messages.create(
    model="claude-haiku-4-5-20251001",
    max_tokens=400,
    system=\"\"\"Analyze the insurance claim step by step:
1. What happened? (the incident)
2. Who is involved? (parties, roles)
3. What type of damage/injury? (property, bodily, both)
4. What's the primary coverage? (Auto, Property, Liability, Health, Workers Comp)
5. Final classification with reasoning.\"\"\",
    messages=[{"role": "user", "content": claim}]
)
print("=== Chain-of-Thought ===")
print(cot.content[0].text)""",
                "expected_output_contains": None,
            },
            {
                "type": "code",
                "title": "Exercise: Structured Extraction with XML",
                "content": """Use XML tags to build a prompt that extracts structured data from a claim description.

**Requirements:**
- Extract: claimant_name, incident_type, estimated_amount, urgency (low/medium/high)
- Use XML tags in your system prompt to define the output format
- Output should contain "high" (this is an urgent claim)
- Print the extracted data""",
                "code": """import anthropic

client = anthropic.Anthropic()

claim = "John Martinez called in frantic — a pipe burst in the ceiling of his restaurant during dinner service. Water is pouring onto the dining floor, customers had to evacuate, and he estimates at least $50,000 in damage to equipment and lost revenue. He needs someone there tonight."

# TODO: Write a system prompt using XML tags that extracts structured info
system_prompt = \"\"\"
<instructions>
Extract the following from the insurance claim.
</instructions>

<output_format>
claimant_name: ...
incident_type: ...
estimated_amount: ...
urgency: low/medium/high
</output_format>
\"\"\"

message = client.messages.create(
    model="claude-haiku-4-5-20251001",
    max_tokens=200,
    system=system_prompt,
    messages=[{"role": "user", "content": claim}]
)

print(message.content[0].text)""",
                "validation": {
                    "type": "output_contains",
                    "expected": "high",
                    "hint": "The claim mentions urgency signals: 'frantic', 'pouring', 'needs someone tonight'. Your XML prompt should instruct Claude to assess urgency. Make sure the output_format section clearly lists the fields to extract.",
                },
            },
        ],
    },
    {
        "id": 4,
        "title": "Structured Output & Tool Use",
        "subtitle": "Get JSON responses and let Claude call functions",
        "icon": "wrench",
        "estimated_time": "25 min",
        "objectives": [
            "Get reliable JSON output from Claude",
            "Understand tool use (function calling)",
            "Build a tool that Claude can invoke",
        ],
        "steps": [
            {
                "type": "concept",
                "title": "Beyond Plain Text",
                "content": """Real applications need **structured data**, not paragraphs. Two approaches:

**1. JSON Mode** — Ask Claude to respond in JSON format
```python
message = client.messages.create(
    model="claude-haiku-4-5-20251001",
    max_tokens=200,
    system="Respond in valid JSON only.",
    messages=[{"role": "user", "content": "Extract name and age from: 'John is 30'"}]
)
```

**2. Tool Use** — Define functions that Claude can call
```python
tools = [{
    "name": "lookup_claim",
    "description": "Look up a claim by ID",
    "input_schema": {
        "type": "object",
        "properties": {
            "claim_id": {"type": "string", "description": "The claim ID"}
        },
        "required": ["claim_id"]
    }
}]
```

Tool use is more reliable than JSON mode because Claude **must** use the defined schema. It's how production AI applications work — Claude decides WHEN to call a tool and with WHAT arguments.""",
            },
            {
                "type": "code",
                "title": "Getting JSON Output",
                "content": "Let's extract structured data from claims using JSON output.",
                "code": """import json

# In production, you'd use: client = anthropic.Anthropic()
# and call client.messages.create(...) with a JSON extraction prompt.
# Here we simulate the structured extraction to demonstrate the concept.

claims = [
    "Rear-ended at intersection. $5,000 bumper damage. No injuries.",
    "Basement flooded from burst pipe. Carpet and drywall destroyed. ~$15,000.",
    "Employee fell off ladder, broke arm. Out of work 6 weeks.",
]

# Simulated Claude responses (what the model would return for each claim)
simulated_responses = [
    {"category": "Auto", "estimated_amount": 5000, "has_injury": False, "severity": "low"},
    {"category": "Property", "estimated_amount": 15000, "has_injury": False, "severity": "medium"},
    {"category": "Workers Comp", "estimated_amount": None, "has_injury": True, "severity": "high"},
]

system = \"\"\"Extract structured data from the insurance claim. Respond with ONLY valid JSON:
{
  "category": "Auto|Property|Liability|Health|Workers Comp",
  "estimated_amount": number or null,
  "has_injury": true/false,
  "severity": "low|medium|high"
}\"\"\"

print(f"System prompt: {system[:80]}...")
print()

for claim, data in zip(claims, simulated_responses):
    print(f"Claim: {claim[:50]}...")
    print(f"  → {json.dumps(data)}")
    print()""",
                "expected_output_contains": None,
            },
            {
                "type": "code",
                "title": "Tool Use Basics",
                "content": """Tool use lets you define functions that Claude can call. Claude decides when a tool is needed and provides the arguments.

Run this to see Claude use a `classify_claim` tool.""",
                "code": """import anthropic
import json

client = anthropic.Anthropic()

# Define a tool
tools = [
    {
        "name": "classify_claim",
        "description": "Classify an insurance claim into a category and assess its priority",
        "input_schema": {
            "type": "object",
            "properties": {
                "category": {
                    "type": "string",
                    "enum": ["Auto", "Property", "Liability", "Health", "Workers Comp"],
                    "description": "The claim category"
                },
                "sub_type": {
                    "type": "string",
                    "description": "Specific type like 'Collision', 'Water Damage', etc."
                },
                "priority": {
                    "type": "string",
                    "enum": ["low", "medium", "high", "critical"],
                    "description": "How urgent is this claim"
                },
                "reasoning": {
                    "type": "string",
                    "description": "Brief explanation of the classification"
                }
            },
            "required": ["category", "sub_type", "priority", "reasoning"]
        }
    }
]

claim = "A gas line ruptured at our factory and three workers were hospitalized with chemical burns. The facility had to be evacuated."

response = client.messages.create(
    model="claude-haiku-4-5-20251001",
    max_tokens=300,
    tools=tools,
    messages=[{"role": "user", "content": f"Classify this claim: {claim}"}]
)

# Extract tool use result
for block in response.content:
    if block.type == "tool_use":
        print(f"Tool called: {block.name}")
        print(f"Arguments:")
        print(json.dumps(block.input, indent=2))""",
                "expected_output_contains": None,
            },
            {
                "type": "code",
                "title": "Exercise: Build a Claim Router",
                "content": """Build a tool use workflow that routes claims to the right department.

**Requirements:**
- Define a `route_claim` tool with: `department` (enum: Underwriting, Claims, Legal, Fraud), `urgency` (1-5), and `notes` (string)
- Send the claim below to Claude with the tool
- Print the department and urgency
- The output should contain "Legal" or "Fraud" (this claim has suspicious elements)""",
                "code": """import anthropic
import json

client = anthropic.Anthropic()

# TODO: Define the route_claim tool
tools = [
    {
        "name": "route_claim",
        "description": "Route an insurance claim to the appropriate department",
        "input_schema": {
            "type": "object",
            "properties": {
                # TODO: Add department, urgency, and notes properties
            },
            "required": ["department", "urgency", "notes"]
        }
    }
]

claim = "The policyholder filed a $200,000 claim for jewelry theft, but the police report was filed 3 weeks after the alleged incident and there are no witnesses. The insured increased their coverage limit just 2 months before the claim."

response = client.messages.create(
    model="claude-haiku-4-5-20251001",
    max_tokens=300,
    tools=tools,
    messages=[{"role": "user", "content": f"Route this claim: {claim}"}]
)

for block in response.content:
    if block.type == "tool_use":
        result = block.input
        print(f"Department: {result.get('department')}")
        print(f"Urgency: {result.get('urgency')}")
        print(f"Notes: {result.get('notes')}")""",
                "validation": {
                    "type": "output_contains",
                    "expected": "Fraud",
                    "hint": "Define the properties: department as enum ['Underwriting','Claims','Legal','Fraud'], urgency as integer with minimum 1 and maximum 5, and notes as a string. The suspicious claim should route to Fraud.",
                },
            },
        ],
    },
    {
        "id": 5,
        "title": "Capstone: Build a Claims AI Agent",
        "subtitle": "Combine everything into a working AI application",
        "icon": "trophy",
        "estimated_time": "30 min",
        "objectives": [
            "Build a multi-step AI agent",
            "Combine prompt engineering, tools, and structured output",
            "Create a complete claims processing pipeline",
        ],
        "steps": [
            {
                "type": "concept",
                "title": "From API Calls to AI Agents",
                "content": """An **AI agent** is a program that uses an LLM to make decisions and take actions in a loop. The pattern:

1. **Receive** a task (e.g., "process this claim")
2. **Think** about what to do (LLM reasoning)
3. **Act** using tools (classify, lookup, route)
4. **Observe** the result
5. **Repeat** until done

In our capstone, you'll build a claims processing agent that:
- Takes a raw claim description
- Classifies it (category, severity)
- Checks for fraud indicators
- Generates a recommended action
- Produces a structured report

This combines everything from the course: system prompts, few-shot examples, chain-of-thought, and tool use.""",
            },
            {
                "type": "code",
                "title": "Step 1: Claims Intake Pipeline",
                "content": "Build the first part of the agent — intake and classification. Run this to process a batch of claims.",
                "code": """import json

# In production, you'd call client.messages.create() with a claims intake prompt.
# Here we simulate the AI responses to demonstrate the intake pipeline pattern.

def process_claim(claim_text, simulated_result):
    \"\"\"Process a single claim through the intake pipeline.
    In production, this would call Claude with a JSON extraction prompt.\"\"\"
    # The system prompt you'd use:
    # \"\"\"You are a claims intake AI. Analyze the claim and respond in valid JSON:
    # { "category": ..., "sub_type": ..., "severity": ..., ... }\"\"\"
    return simulated_result

# Process sample claims
claims = [
    "Rear-ended at a red light. Minor bumper damage, ~$3,000. No injuries, police report filed.",
    "Entire warehouse inventory destroyed in fire. Estimated loss $500,000. Fire department suspects arson — security cameras were disabled the night before.",
    "Employee developed carpal tunnel after 2 years of data entry. Doctor recommends surgery.",
]

# Simulated Claude responses for each claim
simulated_results = [
    {"category": "Auto", "sub_type": "Collision", "severity": "low", "estimated_amount": 3000,
     "fraud_risk": "none", "fraud_indicators": [], "recommended_action": "Standard processing — assign adjuster",
     "summary": "Minor rear-end collision with bumper damage, no injuries, police report on file."},
    {"category": "Property", "sub_type": "Fire/Arson", "severity": "critical", "estimated_amount": 500000,
     "fraud_risk": "high", "fraud_indicators": ["Fire department suspects arson", "Security cameras disabled"],
     "recommended_action": "Escalate to SIU for arson investigation",
     "summary": "Warehouse fire with suspected arson — disabled cameras are a major red flag."},
    {"category": "Workers Comp", "sub_type": "Repetitive Stress", "severity": "medium", "estimated_amount": None,
     "fraud_risk": "low", "fraud_indicators": [], "recommended_action": "Request medical records and ergonomic assessment",
     "summary": "Occupational carpal tunnel from prolonged data entry, surgery recommended."},
]

for i, (claim, sim) in enumerate(zip(claims, simulated_results), 1):
    print(f"\\n{'='*60}")
    print(f"CLAIM #{i}: {claim[:60]}...")
    print('='*60)
    result = process_claim(claim, sim)
    print(f"  Category:    {result['category']} / {result['sub_type']}")
    print(f"  Severity:    {result['severity']}")
    print(f"  Amount:      ${result['estimated_amount']:,.0f}" if result['estimated_amount'] else "  Amount:      Unknown")
    print(f"  Fraud Risk:  {result['fraud_risk']}")
    if result['fraud_indicators']:
        print(f"  Red Flags:   {', '.join(result['fraud_indicators'])}")
    print(f"  Action:      {result['recommended_action']}")""",
                "expected_output_contains": None,
            },
            {
                "type": "code",
                "title": "Step 2: Agent with Tools",
                "content": """Now build the full agent with tools. The agent can classify claims, check fraud, and generate reports.

Run this to see the agent process a complex claim using tool calls.""",
                "code": """import anthropic
import json

client = anthropic.Anthropic()

# Define the agent's tools
tools = [
    {
        "name": "classify_claim",
        "description": "Classify an insurance claim",
        "input_schema": {
            "type": "object",
            "properties": {
                "category": {"type": "string", "enum": ["Auto", "Property", "Liability", "Health", "Workers Comp"]},
                "sub_type": {"type": "string"},
                "severity": {"type": "string", "enum": ["low", "medium", "high", "critical"]},
            },
            "required": ["category", "sub_type", "severity"]
        }
    },
    {
        "name": "check_fraud_risk",
        "description": "Assess fraud risk based on claim details",
        "input_schema": {
            "type": "object",
            "properties": {
                "risk_level": {"type": "string", "enum": ["none", "low", "medium", "high"]},
                "indicators": {"type": "array", "items": {"type": "string"}},
                "confidence": {"type": "number", "minimum": 0, "maximum": 1},
            },
            "required": ["risk_level", "indicators", "confidence"]
        }
    },
    {
        "name": "generate_report",
        "description": "Generate the final claims report",
        "input_schema": {
            "type": "object",
            "properties": {
                "summary": {"type": "string"},
                "recommended_action": {"type": "string", "enum": ["approve", "review", "investigate", "deny"]},
                "priority": {"type": "integer", "minimum": 1, "maximum": 5},
                "notes": {"type": "string"},
            },
            "required": ["summary", "recommended_action", "priority", "notes"]
        }
    }
]

claim = "Policyholder claims $180,000 in water damage to a commercial property. However, the building was listed for sale 2 weeks before the incident, the alarm system was off, and the policyholder increased coverage by 300% last month."

system = \"\"\"You are a claims processing agent. For each claim:
1. First, classify the claim using the classify_claim tool
2. Then, check for fraud using the check_fraud_risk tool
3. Finally, generate a report using the generate_report tool

Use ALL THREE tools in sequence.\"\"\"

response = client.messages.create(
    model="claude-haiku-4-5-20251001",
    max_tokens=800,
    system=system,
    tools=tools,
    messages=[{"role": "user", "content": f"Process this claim: {claim}"}]
)

print("=== Agent Tool Calls ===")
for block in response.content:
    if block.type == "tool_use":
        print(f"\\n🔧 {block.name}:")
        print(json.dumps(block.input, indent=2))
    elif block.type == "text" and block.text.strip():
        print(f"\\n💭 Agent: {block.text}")""",
                "expected_output_contains": None,
            },
            {
                "type": "code",
                "title": "Exercise: Complete the Agent Loop",
                "content": """In a real agent, after Claude calls a tool, you execute it and send the result back. This creates a **tool use loop**.

**Exercise:** Complete the agent loop below. After Claude calls `assess_claim`, feed the result back and let Claude generate the final response.

The output should contain "VERDICT" from the final response.""",
                "code": """import anthropic
import json

client = anthropic.Anthropic()

tools = [{
    "name": "assess_claim",
    "description": "Assess a claim and return structured analysis",
    "input_schema": {
        "type": "object",
        "properties": {
            "category": {"type": "string"},
            "amount": {"type": "number"},
            "risk": {"type": "string", "enum": ["low", "medium", "high"]},
        },
        "required": ["category", "amount", "risk"]
    }
}]

claim = "Minor fender bender in parking lot. Small dent on rear bumper. Estimate $1,200."

# Step 1: Send claim to Claude with tools
response = client.messages.create(
    model="claude-haiku-4-5-20251001",
    max_tokens=400,
    system="You are a claims agent. First assess the claim using the tool, then after receiving the result, give a final VERDICT: APPROVE, REVIEW, or DENY with reasoning.",
    tools=tools,
    messages=[{"role": "user", "content": f"Process: {claim}"}]
)

# Step 2: Find the tool use block
tool_use_block = None
for block in response.content:
    if block.type == "tool_use":
        tool_use_block = block
        print(f"Tool called: {block.name}")
        print(f"Args: {json.dumps(block.input, indent=2)}")

# Step 3: TODO — Send the tool result back to Claude
# The tool result simulates what would happen in a real system
if tool_use_block:
    tool_result = json.dumps({
        "status": "assessed",
        "category": tool_use_block.input.get("category"),
        "amount": tool_use_block.input.get("amount"),
        "risk": tool_use_block.input.get("risk"),
        "prior_claims": 0,
        "policy_status": "active"
    })

    # TODO: Make a second API call with the conversation history + tool result
    # Hint: messages should include:
    #   1. Original user message
    #   2. Claude's response (with tool_use)
    #   3. Tool result message (role: "user", content: [{"type": "tool_result", ...}])
    final = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=300,
        system="You are a claims agent. Give a final VERDICT: APPROVE, REVIEW, or DENY with reasoning.",
        tools=tools,
        messages=[
            {"role": "user", "content": f"Process: {claim}"},
            {"role": "assistant", "content": response.content},
            {"role": "user", "content": [{"type": "tool_result", "tool_use_id": tool_use_block.id, "content": tool_result}]},
        ]
    )
    print(f"\\nFinal response:")
    for block in final.content:
        if block.type == "text":
            print(block.text)""",
                "validation": {
                    "type": "output_contains",
                    "expected": "VERDICT",
                    "hint": "The code is mostly complete — the TODO section sends the tool result back. The key is the message structure: original user msg, assistant response (with tool_use), then tool_result. Make sure you're passing response.content (not response) as the assistant content.",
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
