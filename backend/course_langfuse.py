"""Course: Langfuse — AI Observability & Evaluation Platform."""

MODULES = [
    {
        "id": 1,
        "title": "What Is AI Observability?",
        "subtitle": "You can't improve what you can't measure — instrument your AI apps",
        "icon": "eye",
        "estimated_time": "25 min",
        "objectives": [
            "Understand why observability is critical for production AI systems",
            "Learn Langfuse's core concepts: traces, spans, generations, scores",
            "Initialize the Langfuse client and create your first trace",
        ],
        "steps": [
            {
                "type": "interactive",
                "exercise_type": "blind_spot_demo",
                "title": "Why Observability Matters for AI Apps",
                "content": """<h3>The Blind Spots in Production AI</h3>
<p>Traditional software is predictable — the same input produces the same output. AI apps are <strong>probabilistic</strong>: the same prompt can yield different results, quality drifts over time, and failures are often <em>silent</em>.</p>

<p>Without observability, you're flying blind on:</p>
<ul>
    <li><strong>Latency</strong> — Is your LLM call taking 2 seconds or 20? Users won't wait.</li>
    <li><strong>Cost</strong> — Token usage adds up fast. A verbose prompt can 10x your bill overnight.</li>
    <li><strong>Quality drift</strong> — Model updates, prompt changes, or new data can degrade outputs without anyone noticing.</li>
    <li><strong>Hallucination rates</strong> — Your AI might confidently state wrong facts. How often? You don't know.</li>
</ul>

<p><strong>Click "Process Claims" below</strong> to run 6 claims through an AI classifier. The system won't crash — but can you spot which results are wrong without observability data?</p>""",
                "demo_data": {
                    "claims": [
                        {"id": "CLM-101", "text": "Car rear-ended at stoplight", "correct": "Auto", "model_says": "Auto", "confidence": 0.95, "latency_ms": 120, "cost": 0.002},
                        {"id": "CLM-102", "text": "Kitchen fire from faulty wiring", "correct": "Property", "model_says": "Property", "confidence": 0.91, "latency_ms": 145, "cost": 0.002},
                        {"id": "CLM-103", "text": "Slip and fall at client's office", "correct": "Liability", "model_says": "Liability", "confidence": 0.88, "latency_ms": 130, "cost": 0.002},
                        {"id": "CLM-104", "text": "Roof damage from hail storm", "correct": "Property", "model_says": "Auto", "confidence": 0.52, "latency_ms": 890, "cost": 0.003},
                        {"id": "CLM-105", "text": "Employee injured by falling inventory", "correct": "Workers Comp", "model_says": "Liability", "confidence": 0.41, "latency_ms": 1200, "cost": 0.004},
                        {"id": "CLM-106", "text": "Cardiac event during business trip", "correct": "Health", "model_says": "Health", "confidence": 0.87, "latency_ms": 150, "cost": 0.002},
                    ],
                    "insight": "2 of 6 claims were misclassified. Without tracing, you'd never know until a customer complains weeks later. Langfuse shows you confidence scores, latency spikes, and accuracy — in real time.",
                },
            },
            {
                "type": "concept",
                "title": "Langfuse Overview",
                "content": """<h3>What Is Langfuse?</h3>
<p><strong>Langfuse</strong> is an open-source observability and evaluation platform built specifically for LLM applications. Think of it as "Datadog for AI" — but designed around the unique challenges of language models.</p>

<h3>Core Concepts</h3>
<ul>
    <li><strong>Trace</strong> — A complete end-to-end operation (e.g., a user asks a question, your app retrieves context, calls an LLM, and returns an answer). One trace per user interaction.</li>
    <li><strong>Span</strong> — A logical step within a trace (e.g., "retrieve documents", "format prompt"). Spans can be nested.</li>
    <li><strong>Generation</strong> — A specific LLM API call within a trace. Captures model, input, output, token usage, and latency.</li>
    <li><strong>Score</strong> — A quality metric attached to a trace or generation (e.g., accuracy = 1.0, relevance = 0.8). Can be human or automated.</li>
</ul>

<h3>How It Differs from Traditional APM</h3>
<p>Traditional Application Performance Monitoring (APM) tools like Datadog or New Relic track HTTP requests, database queries, and error rates. They're great for conventional software but miss what matters for AI:</p>
<ul>
    <li><strong>Token economics</strong> — APM doesn't track input/output tokens or cost per call</li>
    <li><strong>Prompt versioning</strong> — APM can't tell you which prompt version produced better results</li>
    <li><strong>Output quality</strong> — APM knows if a request succeeded (200 OK) but not if the AI's answer was <em>correct</em></li>
    <li><strong>Evaluation datasets</strong> — APM has no concept of running test suites against your LLM pipeline</li>
</ul>

<p>Langfuse fills these gaps with LLM-native instrumentation.</p>""",
            },
            {
                "type": "code",
                "title": "Install and Initialize Langfuse",
                "content": """<h3>Your First Trace</h3>
<p>Let's initialize the Langfuse client and create a simple trace. In production, you'd use real API keys from <code>cloud.langfuse.com</code>. Here we use demo keys to show the pattern.</p>
<p>A <strong>trace</strong> represents one complete operation — think of it as a log entry with superpowers.</p>""",
                "code": """from langfuse import Langfuse

# Initialize (uses LANGFUSE_PUBLIC_KEY, LANGFUSE_SECRET_KEY env vars)
langfuse = Langfuse(
    public_key="demo-public-key",
    secret_key="demo-secret-key",
    host="https://cloud.langfuse.com"
)

# Create a simple trace
trace = langfuse.trace(
    name="claims-classifier",
    user_id="adjuster-42",
    metadata={"department": "auto-claims"}
)

print(f"Trace created: {trace.id}")
print(f"Trace name: claims-classifier")
print(f"View in Langfuse dashboard to see the trace")

# Flush to ensure data is sent
langfuse.flush()
print("Trace flushed successfully")""",
                "expected_output_contains": "Trace created",
            },
            {
                "type": "code",
                "title": "Exercise: Trace a Policy Lookup",
                "content": """<h3>Your Turn: Create a Custom Trace</h3>
<p>Create a trace for a <strong>policy lookup</strong> scenario. An adjuster is looking up a policyholder's coverage details. Your trace should include:</p>
<ul>
    <li>A descriptive <code>name</code> that includes "policy"</li>
    <li>A <code>user_id</code> for the adjuster</li>
    <li><code>metadata</code> with at least a <code>policy_number</code> field</li>
</ul>
<p>Print the trace ID and name so the validation can verify your work.</p>""",
                "code": """from langfuse import Langfuse

langfuse = Langfuse(
    public_key="demo-public-key",
    secret_key="demo-secret-key",
    host="https://cloud.langfuse.com"
)

# TODO: Create a trace for a policy lookup scenario
# Requirements:
#   - name should contain "policy"
#   - include a user_id
#   - metadata should include a policy_number
trace = langfuse.trace(
    name="TODO",       # Change this
    user_id="TODO",    # Change this
    metadata={}        # Add policy_number here
)

print(f"trace id: {trace.id}")
print(f"trace name: {trace.name}")
print(f"policy lookup complete")

langfuse.flush()""",
                "validation": {
                    "type": "output_contains",
                    "expected": "policy",
                    "hint": "Set the trace name to something like 'policy-lookup' or 'policy-coverage-check'. Add metadata={'policy_number': 'POL-2024-1234'} and a user_id like 'adjuster-15'. Make sure to print the trace name so it shows 'policy' in the output.",
                },
            },
        ],
    },
    {
        "id": 2,
        "title": "Tracing LLM Calls",
        "subtitle": "Capture every generation with model, tokens, latency, and quality scores",
        "icon": "activity",
        "estimated_time": "25 min",
        "objectives": [
            "Understand the anatomy of an LLM trace: generations, spans, and events",
            "Trace an LLM call with full metadata including token usage",
            "Build a multi-step pipeline trace with quality scoring",
        ],
        "steps": [
            {
                "type": "concept",
                "title": "Anatomy of an LLM Trace",
                "content": """<h3>Traces, Spans, and Generations</h3>
<p>A real AI application rarely makes a single LLM call. Consider a claims analysis pipeline:</p>
<ol>
    <li><strong>Retrieve</strong> — fetch relevant policy documents (a <em>span</em>)</li>
    <li><strong>Classify</strong> — call Claude to categorize the claim (a <em>generation</em>)</li>
    <li><strong>Summarize</strong> — call Claude again to create a summary (another <em>generation</em>)</li>
    <li><strong>Route</strong> — determine which department handles it (a <em>span</em>)</li>
</ol>

<p>In Langfuse, these nest inside a single <strong>trace</strong>:</p>
<ul>
    <li><strong>Trace</strong> — the top-level container for the entire operation</li>
    <li><strong>Span</strong> — a logical grouping or non-LLM step (database lookup, retrieval, formatting)</li>
    <li><strong>Generation</strong> — a specific LLM API call. Captures: model name, input messages, output, token counts (input/output/total), latency, and cost</li>
    <li><strong>Event</strong> — a point-in-time log entry within a trace (e.g., "cache hit", "fallback triggered")</li>
</ul>

<h3>Why Parent-Child Relationships Matter</h3>
<p>When a chain of 5 LLM calls produces bad output, you need to know <em>which</em> call went wrong. Langfuse's tree structure lets you drill down:</p>
<ul>
    <li>Trace: "analyze-claim-CLM-5892"
        <ul>
            <li>Span: "retrieve-policy" (200ms) — OK</li>
            <li>Generation: "classify" (1.2s, 150 tokens) — OK</li>
            <li>Generation: "extract-damages" (800ms, 90 tokens) — <strong>hallucinated a damage amount</strong></li>
            <li>Generation: "summarize" (1.5s, 200 tokens) — propagated the bad data</li>
        </ul>
    </li>
</ul>
<p>Without tracing, you'd only see the final bad summary. With tracing, you pinpoint the exact generation that failed.</p>""",
            },
            {
                "type": "code",
                "title": "Trace an LLM Call with Full Metadata",
                "content": """<h3>Capturing a Generation</h3>
<p>Let's trace an LLM call that classifies an insurance claim. We'll capture the model, prompt, completion, token usage, and then add a quality score.</p>
<p>In production, you'd wrap your actual Claude API call. Here we simulate to show the tracing pattern.</p>""",
                "code": """import time
from langfuse import Langfuse

langfuse = Langfuse(
    public_key="demo-public-key",
    secret_key="demo-secret-key",
    host="https://cloud.langfuse.com"
)

trace = langfuse.trace(name="claim-analysis")

# Simulate an LLM call with tracing
generation = trace.generation(
    name="classify-claim",
    model="claude-3-haiku-20240307",
    input=[{"role": "user", "content": "Classify this claim: Water damage to basement after heavy rainfall"}],
    output={"role": "assistant", "content": "Category: Property - Water Damage\\nSeverity: Medium\\nPriority: Standard"},
    usage={"input": 45, "output": 28, "unit": "TOKENS"},
    metadata={"temperature": 0.0}
)

print(f"Generation traced: {generation.id}")
print(f"Model: claude-3-haiku-20240307")
print(f"Input tokens: 45, Output tokens: 28")
print(f"Total tokens: 73")

# Add a score to evaluate quality
trace.score(
    name="classification-accuracy",
    value=1.0,
    comment="Correct category and severity"
)
print(f"Score added: classification-accuracy = 1.0")

langfuse.flush()""",
                "expected_output_contains": "Generation traced",
            },
            {
                "type": "code",
                "title": "Exercise: Trace a Multi-Step Pipeline",
                "content": """<h3>Your Turn: Build a Two-Step Traced Pipeline</h3>
<p>Create a trace for a pipeline with two steps:</p>
<ol>
    <li><strong>Retrieval step</strong> — a <code>span</code> representing a document lookup (not an LLM call)</li>
    <li><strong>LLM step</strong> — a <code>generation</code> that uses the retrieved context to answer a question</li>
</ol>
<p>Requirements:</p>
<ul>
    <li>The span should have a descriptive name and include an <code>input</code>/<code>output</code></li>
    <li>The generation should log token counts via <code>usage</code></li>
    <li>Add a <code>score</code> to the trace rating the answer quality</li>
</ul>""",
                "code": """from langfuse import Langfuse

langfuse = Langfuse(
    public_key="demo-public-key",
    secret_key="demo-secret-key",
    host="https://cloud.langfuse.com"
)

trace = langfuse.trace(name="rag-claim-lookup")

# Step 1: Retrieval span
# TODO: Create a span for document retrieval
span = trace.span(
    name="TODO",  # e.g., "retrieve-policy-docs"
    input={"query": "What is the deductible for policy POL-2024-001?"},
    output={"documents": ["Policy POL-2024-001: $500 deductible for property damage"]}
)
print(f"span created: {span.id}")

# Step 2: LLM Generation
# TODO: Create a generation that uses the retrieved context
generation = trace.generation(
    name="TODO",  # e.g., "answer-question"
    model="claude-3-haiku-20240307",
    input=[{"role": "user", "content": "Based on the policy, what is the deductible?"}],
    output={"role": "assistant", "content": "The deductible for policy POL-2024-001 is $500 for property damage."},
    usage={"input": 0, "output": 0, "unit": "TOKENS"}  # TODO: fill in realistic token counts
)
print(f"generation created: {generation.id}")

# Step 3: Score the result
# TODO: Add a score to the trace
# trace.score(name="...", value=..., comment="...")
print("score added")

langfuse.flush()
print("Pipeline trace complete")""",
                "validation": {
                    "type": "output_contains",
                    "expected": "score added",
                    "hint": "Give the span a name like 'retrieve-policy-docs', the generation a name like 'answer-question', fill in token counts (e.g., input: 35, output: 22), and add trace.score(name='answer-relevance', value=0.9, comment='Accurate deductible amount'). Make sure all three print statements execute.",
                },
            },
        ],
    },
    {
        "id": 3,
        "title": "Prompt Management & Versioning",
        "subtitle": "Version, deploy, and A/B test your prompts like code",
        "icon": "file-text",
        "estimated_time": "25 min",
        "objectives": [
            "Understand why prompt versioning is essential for production AI",
            "Create and manage prompt templates with Langfuse",
            "Compare prompt versions and track which version produced which output",
        ],
        "steps": [
            {
                "type": "concept",
                "title": "The Prompt Versioning Problem",
                "content": """<h3>Prompts Are Code — But Nobody Treats Them That Way</h3>
<p>In most AI projects, prompts live as strings buried in application code. Someone tweaks a prompt on Friday afternoon, deploys, and goes home. Monday morning: customer complaints are up 40%.</p>

<p><strong>What went wrong?</strong> Nobody knows, because:</p>
<ul>
    <li>The old prompt wasn't saved anywhere</li>
    <li>There's no record of which prompt version was used for which outputs</li>
    <li>Rolling back means digging through git history and hoping the commit message was descriptive</li>
</ul>

<h3>Langfuse Prompt Management</h3>
<p>Langfuse treats prompts as <strong>first-class versioned artifacts</strong>:</p>
<ul>
    <li><strong>Version tracking</strong> — Every prompt change creates a new version. Version 1, 2, 3... all preserved.</li>
    <li><strong>Labels</strong> — Mark versions as "production", "staging", or "experiment-A". Your app fetches by label, not version number.</li>
    <li><strong>Template variables</strong> — Use <code>{{variable_name}}</code> placeholders that get filled at runtime. The template stays clean, the data is injected.</li>
    <li><strong>Linked traces</strong> — Every generation records which prompt version it used. You can see exactly which version produced which outputs.</li>
    <li><strong>A/B testing</strong> — Run two prompt versions side by side, score the outputs, and let the data tell you which is better.</li>
</ul>

<h3>Insurance Example</h3>
<p>Your claims summarizer prompt has been through 5 iterations. Version 3 works best for auto claims but version 5 is better for property claims. With Langfuse, you can run both and compare — no guessing.</p>""",
            },
            {
                "type": "code",
                "title": "Create and Manage Prompt Templates",
                "content": """<h3>Versioned Prompts in Practice</h3>
<p>Let's create a prompt template for a claims summarizer, compile it with real data, and trace which version was used. In production, prompts are managed via the Langfuse UI or API — here we simulate the pattern.</p>""",
                "code": """from langfuse import Langfuse

langfuse = Langfuse(
    public_key="demo-public-key",
    secret_key="demo-secret-key",
    host="https://cloud.langfuse.com"
)

# Create a prompt template (in practice, done via UI or CI/CD)
# Here we simulate fetching a managed prompt
prompt_template = {
    "name": "claims-summarizer",
    "version": 2,
    "prompt": \"\"\"You are an insurance claims analyst. Summarize the following claim in exactly 3 bullet points:
- What happened
- Estimated damage
- Recommended action

Claim: {{claim_text}}\"\"\",
    "config": {"model": "claude-3-haiku-20240307", "temperature": 0.0}
}

print(f"Prompt: {prompt_template['name']}")
print(f"Version: {prompt_template['version']}")
print(f"Model config: {prompt_template['config']['model']}")

# Compile prompt with variables
compiled = prompt_template["prompt"].replace(
    "{{claim_text}}",
    "Kitchen fire caused by faulty wiring. Damage to cabinets and appliances. Estimated $15,000."
)
print(f"\\nCompiled prompt:\\n{compiled}")

# Track which prompt version was used in a trace
trace = langfuse.trace(name="summarize-claim")
trace.generation(
    name="summarize",
    model=prompt_template["config"]["model"],
    input=[{"role": "user", "content": compiled}],
    output={"role": "assistant", "content": "- Kitchen fire from faulty wiring\\n- $15,000 estimated damage to cabinets/appliances\\n- Recommend immediate inspection and contractor estimate"},
    metadata={"prompt_name": prompt_template["name"], "prompt_version": prompt_template["version"]}
)
print(f"\\nGeneration traced with prompt version {prompt_template['version']}")
langfuse.flush()""",
                "expected_output_contains": "prompt version",
            },
            {
                "type": "code",
                "title": "Compare Prompt Versions",
                "content": """<h3>A/B Testing Prompts</h3>
<p>The real power of prompt versioning is <strong>comparison</strong>. Let's simulate running the same claim through two prompt versions and scoring each output to determine which performs better.</p>""",
                "code": """from langfuse import Langfuse

langfuse = Langfuse(
    public_key="demo-public-key",
    secret_key="demo-secret-key",
    host="https://cloud.langfuse.com"
)

# Two versions of a claims severity prompt
prompt_v1 = {
    "name": "severity-classifier",
    "version": 1,
    "prompt": "Rate the severity of this insurance claim as Low, Medium, or High: {{claim_text}}"
}

prompt_v2 = {
    "name": "severity-classifier",
    "version": 2,
    "prompt": \"\"\"You are a senior insurance adjuster. Analyze the following claim and classify its severity.

Severity levels:
- Low: Minor damage, < $5,000, no injuries
- Medium: Moderate damage, $5,000-$50,000, minor injuries possible
- High: Major damage, > $50,000, serious injuries or total loss

Respond with: Severity: [level] | Reasoning: [one sentence]

Claim: {{claim_text}}\"\"\"
}

claim = "Multi-car pileup on highway. Three vehicles totaled. Two passengers hospitalized with serious injuries. Estimated damages exceed $120,000."

# Run both versions
results = []
for prompt in [prompt_v1, prompt_v2]:
    compiled = prompt["prompt"].replace("{{claim_text}}", claim)

    trace = langfuse.trace(
        name="severity-ab-test",
        metadata={"prompt_version": prompt["version"]}
    )

    # Simulated outputs (in production, these come from actual LLM calls)
    if prompt["version"] == 1:
        output = "High"
        quality_score = 0.6  # Correct but no reasoning
    else:
        output = "Severity: High | Reasoning: Multiple totaled vehicles, hospitalized passengers, and damages over $120K clearly indicate a high-severity claim."
        quality_score = 0.95  # Correct with clear reasoning

    gen = trace.generation(
        name="classify-severity",
        model="claude-3-haiku-20240307",
        input=[{"role": "user", "content": compiled}],
        output={"role": "assistant", "content": output},
        metadata={"prompt_name": prompt["name"], "prompt_version": prompt["version"]}
    )

    trace.score(name="quality", value=quality_score)
    results.append({"version": prompt["version"], "output": output, "score": quality_score})
    print(f"Version {prompt['version']}: score={quality_score}")
    print(f"  Output: {output}")
    print()

# Compare
winner = max(results, key=lambda r: r["score"])
print(f"Winner: Version {winner['version']} (score: {winner['score']})")
print(f"Version 2's structured prompt produced better, more actionable output")

langfuse.flush()""",
                "expected_output_contains": "Winner",
            },
            {
                "type": "code",
                "title": "Exercise: Fraud Detection Prompt Template",
                "content": """<h3>Your Turn: Build a Versioned Fraud Detection Prompt</h3>
<p>Create a prompt template for a <strong>fraud detection classifier</strong>. Requirements:</p>
<ul>
    <li>The prompt name should contain "fraud"</li>
    <li>Include a <code>version</code> number</li>
    <li>Use at least one template variable with <code>{{variable}}</code> syntax</li>
    <li>Compile the prompt with a sample claim</li>
    <li>Trace the generation with the prompt version in metadata</li>
</ul>""",
                "code": """from langfuse import Langfuse

langfuse = Langfuse(
    public_key="demo-public-key",
    secret_key="demo-secret-key",
    host="https://cloud.langfuse.com"
)

# TODO: Create a fraud detection prompt template
prompt_template = {
    "name": "TODO",       # Should contain "fraud"
    "version": 0,         # Set a version number
    "prompt": "TODO",     # Include {{claim_text}} or similar variable
    "config": {"model": "claude-3-haiku-20240307", "temperature": 0.0}
}

print(f"prompt: {prompt_template['name']}")
print(f"version: {prompt_template['version']}")

# TODO: Compile the prompt with a suspicious claim
claim_data = "Claimant reports theft of $50,000 in jewelry. No police report filed. Third claim this year from same address."
compiled = prompt_template["prompt"]  # Replace the template variable

print(f"\\nCompiled prompt:\\n{compiled}")

# TODO: Trace the generation with prompt version metadata
trace = langfuse.trace(name="fraud-screening")
# Add a generation with the compiled prompt and simulated output

print(f"\\nfraud detection prompt version {prompt_template['version']} traced")
langfuse.flush()""",
                "validation": {
                    "type": "output_contains",
                    "expected": "fraud",
                    "hint": "Set the prompt name to something like 'fraud-detector' or 'fraud-risk-classifier'. Set version to 1. The prompt text should include {{claim_text}} and instructions for fraud analysis. Use .replace('{{claim_text}}', claim_data) to compile it. Add trace.generation() with metadata={'prompt_name': ..., 'prompt_version': ...}.",
                },
            },
        ],
    },
    {
        "id": 4,
        "title": "Evaluation & Datasets",
        "subtitle": "Move beyond vibes — systematic LLM evaluation with test datasets",
        "icon": "check-square",
        "estimated_time": "30 min",
        "objectives": [
            "Build curated evaluation datasets with expected outputs",
            "Run LLM pipelines against datasets and score each result",
            "Compute aggregate metrics to detect regressions",
        ],
        "steps": [
            {
                "type": "concept",
                "title": "Moving Beyond Vibes",
                "content": """<h3>The Problem with "It Looks Good to Me"</h3>
<p>Most teams evaluate their LLM apps by... trying a few prompts and eyeballing the results. This is <strong>vibes-based evaluation</strong>, and it fails because:</p>
<ul>
    <li>You test 5 examples, but production sees 5,000 variations</li>
    <li>You remember the successes and forget the failures</li>
    <li>You can't tell if a prompt change helped or hurt overall — maybe it fixed 3 cases but broke 10</li>
</ul>

<h3>Systematic Evaluation with Langfuse Datasets</h3>
<p>Langfuse lets you create <strong>datasets</strong> — curated collections of input/expected-output pairs. Think of them as unit tests for your AI:</p>
<ul>
    <li><strong>Dataset</strong> — A collection of test cases (e.g., "claims-classification-eval-v1")</li>
    <li><strong>Dataset item</strong> — One test case: an input (the claim text) and an expected output (the correct classification)</li>
    <li><strong>Dataset run</strong> — Execute your pipeline against every item in the dataset, score each result</li>
</ul>

<h3>Key Metrics</h3>
<ul>
    <li><strong>Accuracy</strong> — What percentage of outputs match the expected answer?</li>
    <li><strong>Latency</strong> — How long does each call take? Are some inputs much slower?</li>
    <li><strong>Cost per query</strong> — Token usage across the dataset. Is your new prompt 3x more expensive?</li>
    <li><strong>Regression detection</strong> — Compare run A (old prompt) vs run B (new prompt). Did scores go up or down?</li>
</ul>

<p><strong>Insurance use case:</strong> Before deploying a new claims classifier prompt, run it against your 50-item eval dataset. If accuracy drops below 90%, block the deployment.</p>""",
            },
            {
                "type": "code",
                "title": "Create a Dataset and Run Evaluations",
                "content": """<h3>Building and Running an Eval Dataset</h3>
<p>Let's create a dataset of claims, run each through a simulated classifier, and score the results. This is the foundation of systematic LLM evaluation.</p>""",
                "code": """from langfuse import Langfuse

langfuse = Langfuse(
    public_key="demo-public-key",
    secret_key="demo-secret-key",
    host="https://cloud.langfuse.com"
)

# Define an evaluation dataset
dataset = {
    "name": "claims-classifier-eval-v1",
    "items": [
        {
            "input": "Rear-ended at a stoplight. Bumper damage and minor whiplash.",
            "expected_output": "Auto"
        },
        {
            "input": "Pipe burst in the kitchen, flooding the first floor.",
            "expected_output": "Property"
        },
        {
            "input": "Employee slipped on wet floor in the warehouse, fractured wrist.",
            "expected_output": "Workers Comp"
        },
        {
            "input": "Customer alleges our product caused an allergic reaction.",
            "expected_output": "Liability"
        },
        {
            "input": "Hail storm damaged the roof. Multiple shingles missing.",
            "expected_output": "Property"
        },
    ]
}

print(f"Dataset: {dataset['name']}")
print(f"Items: {len(dataset['items'])}")
print()

# Simulated classifier (in production, this calls your LLM pipeline)
def classify_claim(claim_text):
    \"\"\"Simulate an LLM classifier with known behavior.\"\"\"
    text = claim_text.lower()
    if any(w in text for w in ["car", "rear-ended", "bumper", "collision", "vehicle"]):
        return "Auto"
    elif any(w in text for w in ["pipe", "roof", "hail", "flood", "fire", "storm"]):
        return "Property"
    elif any(w in text for w in ["employee", "workplace", "worker", "slipped"]):
        return "Workers Comp"
    elif any(w in text for w in ["customer", "product", "alleges", "liability"]):
        return "Liability"
    return "Unknown"

# Run evaluation
results = []
for i, item in enumerate(dataset["items"]):
    trace = langfuse.trace(
        name="eval-run",
        metadata={"dataset": dataset["name"], "item_index": i}
    )

    # Run classifier
    predicted = classify_claim(item["input"])
    expected = item["expected_output"]
    is_correct = predicted == expected

    # Log the generation
    trace.generation(
        name="classify",
        model="claude-3-haiku-20240307",
        input=[{"role": "user", "content": item["input"]}],
        output={"role": "assistant", "content": predicted},
        usage={"input": 30, "output": 5, "unit": "TOKENS"}
    )

    # Score it
    score_value = 1.0 if is_correct else 0.0
    trace.score(name="accuracy", value=score_value)

    results.append({"input": item["input"][:50], "expected": expected, "predicted": predicted, "correct": is_correct})
    print(f"Item {i+1}: expected={expected}, predicted={predicted}, correct={is_correct}")

print(f"\\nDataset evaluation complete")
print(f"Results: {sum(r['correct'] for r in results)}/{len(results)} correct")
langfuse.flush()""",
                "expected_output_contains": "evaluation complete",
            },
            {
                "type": "code",
                "title": "Aggregate Scores and Detect Regressions",
                "content": """<h3>Computing Metrics Across Runs</h3>
<p>Individual scores are useful, but the real power comes from <strong>aggregating across runs</strong>. Compare two prompt versions, detect regressions, and make data-driven decisions about deployments.</p>""",
                "code": """from langfuse import Langfuse

langfuse = Langfuse(
    public_key="demo-public-key",
    secret_key="demo-secret-key",
    host="https://cloud.langfuse.com"
)

# Simulate results from two prompt versions
run_v1 = {
    "prompt_version": 1,
    "scores": [1.0, 1.0, 0.0, 1.0, 1.0],  # 4/5 correct
    "latencies_ms": [450, 380, 520, 410, 390],
    "token_costs": [35, 32, 38, 33, 31]
}

run_v2 = {
    "prompt_version": 2,
    "scores": [1.0, 1.0, 1.0, 1.0, 0.0],  # 4/5 correct but different failures
    "latencies_ms": [680, 710, 650, 690, 720],
    "token_costs": [55, 52, 58, 54, 51]
}

def compute_metrics(run):
    \"\"\"Compute aggregate metrics for an evaluation run.\"\"\"
    accuracy = sum(run["scores"]) / len(run["scores"])
    avg_latency = sum(run["latencies_ms"]) / len(run["latencies_ms"])
    total_tokens = sum(run["token_costs"])
    avg_tokens = total_tokens / len(run["token_costs"])
    return {
        "accuracy": accuracy,
        "avg_latency_ms": avg_latency,
        "avg_tokens": avg_tokens,
        "total_tokens": total_tokens
    }

# Compute and compare
for run in [run_v1, run_v2]:
    metrics = compute_metrics(run)
    version = run["prompt_version"]

    trace = langfuse.trace(
        name="eval-metrics",
        metadata={"prompt_version": version, "metrics": metrics}
    )

    print(f"=== Prompt Version {version} ===")
    print(f"  Accuracy:     {metrics['accuracy']:.0%}")
    print(f"  Avg latency:  {metrics['avg_latency_ms']:.0f}ms")
    print(f"  Avg tokens:   {metrics['avg_tokens']:.0f}")
    print(f"  Total tokens: {metrics['total_tokens']}")
    print()

# Regression analysis
m1 = compute_metrics(run_v1)
m2 = compute_metrics(run_v2)

print("=== Regression Analysis ===")
acc_diff = m2["accuracy"] - m1["accuracy"]
lat_diff = m2["avg_latency_ms"] - m1["avg_latency_ms"]
cost_diff = m2["total_tokens"] - m1["total_tokens"]

print(f"Accuracy change:  {acc_diff:+.0%} {'(improved)' if acc_diff > 0 else '(regression)' if acc_diff < 0 else '(unchanged)'}")
print(f"Latency change:   {lat_diff:+.0f}ms {'(slower)' if lat_diff > 0 else '(faster)'}")
print(f"Cost change:      {cost_diff:+d} tokens {'(more expensive)' if cost_diff > 0 else '(cheaper)'}")
print()

if acc_diff >= 0 and lat_diff <= 100:
    print("Recommendation: SAFE TO DEPLOY - accuracy maintained, latency acceptable")
elif acc_diff < 0:
    print("Recommendation: BLOCK DEPLOYMENT - accuracy regression detected")
else:
    print("Recommendation: REVIEW - accuracy ok but latency increased significantly")

langfuse.flush()""",
                "expected_output_contains": "Regression Analysis",
            },
            {
                "type": "code",
                "title": "Exercise: Mini Evaluation Harness",
                "content": """<h3>Your Turn: Build a Complete Eval Pipeline</h3>
<p>Build a mini evaluation harness from scratch:</p>
<ol>
    <li>Create a <strong>dataset</strong> of 3 insurance claims with expected classifications</li>
    <li>Run each through a classifier (simulated is fine)</li>
    <li>Score each result</li>
    <li>Compute and print overall <strong>accuracy</strong></li>
</ol>
<p>Your output must include the words "accuracy", "dataset", and "score".</p>""",
                "code": """from langfuse import Langfuse

langfuse = Langfuse(
    public_key="demo-public-key",
    secret_key="demo-secret-key",
    host="https://cloud.langfuse.com"
)

# TODO: Define a dataset with 3 claims and expected outputs
dataset = {
    "name": "TODO",
    "items": [
        # Add 3 items, each with "input" and "expected_output"
    ]
}
print(f"dataset: {dataset['name']} ({len(dataset['items'])} items)")

# TODO: Define a simple classifier function
def classify(text):
    # Return a classification based on keywords
    return "Unknown"

# TODO: Run each item through the classifier and score it
correct = 0
total = len(dataset["items"])

for item in dataset["items"]:
    predicted = classify(item["input"])
    expected = item["expected_output"]
    is_correct = predicted == expected

    if is_correct:
        correct += 1

    # TODO: Create a trace and add a score for each item
    # trace = langfuse.trace(...)
    # trace.score(...)

    print(f"  score: {'1.0' if is_correct else '0.0'} | expected={expected}, got={predicted}")

# TODO: Compute and print accuracy
# accuracy = correct / total
print(f"\\naccuracy: {correct}/{total} = TODO")
print("Evaluation complete")

langfuse.flush()""",
                "validation": {
                    "type": "output_contains",
                    "expected": "accuracy",
                    "hint": "Fill in the dataset with 3 claims (e.g., an auto claim, a property claim, a liability claim) and their expected categories. The classify function should use keyword matching. Compute accuracy as correct/total and print it as a decimal or percentage. Make sure to create traces with langfuse.trace() and add scores with trace.score(name='accuracy', value=1.0 or 0.0).",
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
