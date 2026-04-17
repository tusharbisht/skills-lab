"""Course: AI Evaluation & Quality — LLM-as-Judge, evaluation datasets, regression testing, and production monitoring."""

MODULES = [
    # ── Module 1: LLM-as-Judge Evaluation ────────────────────────────────
    {
        "id": 1,
        "title": "LLM-as-Judge Evaluation",
        "subtitle": "Use one LLM to systematically evaluate another LLM's output",
        "icon": "gavel",
        "estimated_time": "30 min",
        "objectives": [
            "Understand why human evaluation doesn't scale and how LLM-as-judge solves it",
            "Build an automated evaluator that scores LLM outputs on accuracy and completeness",
            "Implement multi-criteria evaluation with aggregated scoring and failure detection",
        ],
        "steps": [
            # Step 1 — interactive
            {
                "type": "interactive",
                "exercise_type": "eval_blind_demo",
                "title": "Why LLM-as-Judge?",
                "content": """<h3>Human Evaluation Doesn't Scale</h3>
<p>You've built an AI system that summarizes insurance claims. It works well on the 20 examples you tested. But now it's processing <strong>500 claims per day</strong>. How do you know the quality is holding up?</p>

<ul>
    <li><strong>Human review</strong> — accurate but expensive. A skilled adjuster can review maybe 30 summaries/hour. At $50/hr, reviewing 500 claims costs $830/day.</li>
    <li><strong>Rule-based checks</strong> — fast but brittle. Regex can catch missing fields but can't judge whether a summary <em>captures the key facts</em>.</li>
    <li><strong>LLM-as-Judge</strong> — use a language model to evaluate another model's output. Fast, consistent, and surprisingly accurate when done right.</li>
</ul>

<p><strong>Read the two prompt outputs below</strong> and rate which is better. Then reveal the automated evaluation scores to see how LLM-as-Judge quantifies the difference.</p>""",
                "demo_data": {
                    "claim": "Customer reports water damage to basement after heavy rainfall. Sump pump failed. Carpet, drywall, and stored items damaged. Contractor estimate: $22,000. Policy has $1,000 deductible and $100K dwelling coverage.",
                    "outputs": [
                        {
                            "label": "Prompt A",
                            "response": "This is a property damage claim for water damage. The amount is $22,000 with a $1,000 deductible, so the payout would be $21,000. Recommend approval.",
                            "scores": {"accuracy": 4, "completeness": 2, "actionability": 2},
                            "issues": ["Missing: cause analysis (sump pump failure)", "Missing: coverage verification", "Missing: next steps for adjuster"],
                        },
                        {
                            "label": "Prompt B",
                            "response": "CLAIM ANALYSIS:\n\u2022 Type: Property \u2014 Water Damage (internal, sump pump failure)\n\u2022 Cause: Sump pump malfunction during heavy rainfall\n\u2022 Damage: Basement \u2014 carpet, drywall, stored personal items\n\u2022 Estimate: $22,000 | Deductible: $1,000 | Net: $21,000\n\u2022 Coverage: Within $100K dwelling limit \u2713\n\nRISK FLAGS:\n\u2022 Check if sump pump maintenance was current (possible negligence exclusion)\n\u2022 Verify 'stored items' are covered under personal property, not dwelling\n\nRECOMMENDED ACTIONS:\n1. Schedule in-person inspection\n2. Request sump pump maintenance records\n3. Separate dwelling vs personal property damage amounts\n4. Process dwelling portion ($21K minus personal items) pending inspection",
                            "scores": {"accuracy": 5, "completeness": 5, "actionability": 5},
                            "issues": [],
                        },
                    ],
                    "insight": "Your gut says Prompt B is better \u2014 but by how much? On what dimensions? LLM-as-judge gives you scores you can track over time. When someone 'improves' Prompt B next month, you'll know instantly if quality dropped.",
                },
            },
            # Step 2 — code: basic evaluator
            {
                "type": "code",
                "title": "Build an LLM-as-Judge Evaluator",
                "content": """<h3>Scoring a Claims Summary</h3>
<p>We'll build an evaluator that takes an original claim and a generated summary, then scores the summary on <strong>accuracy</strong> (1-5) and <strong>completeness</strong> (1-5). We use simulated judge responses here so the code is fully self-contained.</p>""",
                "code": """import json

# --- Simulated LLM judge (replace with real Claude API call in production) ---
def llm_judge(claim: dict, summary: str) -> dict:
    \"\"\"Simulate an LLM judge scoring a claims summary.\"\"\"
    # In production, you'd send this prompt to Claude:
    # \"Given the original claim and summary, score accuracy (1-5) and completeness (1-5).\"
    prompt = f\"\"\"You are an expert insurance claims evaluator.

Original Claim:
- Claimant: {claim['claimant']}
- Date: {claim['date']}
- Amount: ${claim['amount']}
- Description: {claim['description']}

Generated Summary: {summary}

Score this summary on:
1. Accuracy (1-5): Are all facts correct?
2. Completeness (1-5): Are all key details included?

Return JSON: {{"accuracy": <int>, "completeness": <int>, "reasoning": "<str>"}}\"\"\"

    # Simulated response — checking for key facts
    accuracy = 5
    completeness = 5
    issues = []

    if str(claim['amount']) not in summary:
        accuracy -= 2
        issues.append("Amount is wrong or missing")
    if claim['claimant'] not in summary:
        completeness -= 2
        issues.append("Claimant name missing")
    if claim['date'] not in summary:
        completeness -= 1
        issues.append("Date missing")

    reasoning = "; ".join(issues) if issues else "Summary is accurate and complete"
    return {"accuracy": accuracy, "completeness": completeness, "reasoning": reasoning}


# --- Test data ---
claim = {
    "id": "CLM-1042",
    "claimant": "Maria Santos",
    "date": "2024-03-15",
    "amount": 12500,
    "description": "Water damage to basement from burst pipe. Affected drywall, flooring, and electrical panel."
}

# A good summary
good_summary = "Claim CLM-1042: Maria Santos reported water damage on 2024-03-15 from a burst pipe. Damage to basement drywall, flooring, and electrical panel. Claimed amount: $12500."

# A poor summary (missing key facts)
poor_summary = "Water damage claim filed. Some basement damage reported. Estimated cost is significant."

print("=== Evaluating Good Summary ===")
result_good = llm_judge(claim, good_summary)
print(f"Accuracy:     {result_good['accuracy']}/5")
print(f"Completeness: {result_good['completeness']}/5")
print(f"Reasoning:    {result_good['reasoning']}")

print("\\n=== Evaluating Poor Summary ===")
result_poor = llm_judge(claim, poor_summary)
print(f"Accuracy:     {result_poor['accuracy']}/5")
print(f"Completeness: {result_poor['completeness']}/5")
print(f"Reasoning:    {result_poor['reasoning']}")

print("\\n=== Verdict ===")
for label, result in [("Good", result_good), ("Poor", result_poor)]:
    avg = (result['accuracy'] + result['completeness']) / 2
    status = "PASS" if avg >= 3.5 else "FAIL"
    print(f"{label} summary: avg={avg:.1f} -> {status}")""",
                "expected_output": "Evaluating Good Summary\nAccuracy:     5/5\nCompleteness: 5/5\nEvaluating Poor Summary\nAccuracy:     3/5\nCompleteness: 2/5\nGood summary: avg=5.0 -> PASS\nPoor summary: avg=2.5 -> FAIL",
            },
            # Step 3 — code: multi-criteria
            {
                "type": "code",
                "title": "Multi-Criteria Evaluation",
                "content": """<h3>Evaluating on Four Dimensions</h3>
<p>Real evaluation needs more than two criteria. We'll score on <strong>accuracy</strong>, <strong>completeness</strong>, <strong>clarity</strong>, and <strong>compliance</strong> (did it follow formatting rules?). Each dimension gets a 1-5 score. We aggregate them and flag any dimension that falls below the threshold.</p>""",
                "code": """import json
from datetime import datetime

# --- Multi-criteria evaluator ---
CRITERIA = {
    "accuracy":    {"weight": 0.35, "threshold": 3, "description": "Facts match the original claim"},
    "completeness":{"weight": 0.30, "threshold": 3, "description": "All key details included"},
    "clarity":     {"weight": 0.20, "threshold": 3, "description": "Summary is clear and well-structured"},
    "compliance":  {"weight": 0.15, "threshold": 3, "description": "Follows required format and guidelines"},
}

def multi_criteria_judge(claim: dict, summary: str) -> dict:
    \"\"\"Evaluate a summary across four dimensions (simulated).\"\"\"
    scores = {}

    # Accuracy — check key facts
    acc = 5
    if str(claim['amount']) not in summary:
        acc -= 2
    if claim['claimant'] not in summary:
        acc -= 1
    scores['accuracy'] = max(1, acc)

    # Completeness — check coverage
    comp = 5
    required_fields = [claim['claimant'], claim['date'], str(claim['amount']), claim['type']]
    missing = sum(1 for f in required_fields if f not in summary)
    scores['completeness'] = max(1, 5 - missing)

    # Clarity — simple heuristic: length and structure
    if len(summary) < 50:
        scores['clarity'] = 2
    elif len(summary) > 500:
        scores['clarity'] = 3
    else:
        scores['clarity'] = 5 if '.' in summary else 3

    # Compliance — check for claim ID format
    scores['compliance'] = 5 if claim['id'] in summary else 2

    return scores


def evaluate_and_report(claim: dict, summary: str) -> dict:
    \"\"\"Run multi-criteria evaluation and produce a report.\"\"\"
    scores = multi_criteria_judge(claim, summary)

    # Compute weighted aggregate
    weighted_total = sum(scores[c] * CRITERIA[c]['weight'] for c in CRITERIA)

    # Flag failures
    failures = []
    for criterion, score in scores.items():
        if score < CRITERIA[criterion]['threshold']:
            failures.append(f"{criterion} ({score}/5 — below threshold {CRITERIA[criterion]['threshold']})")

    return {
        "scores": scores,
        "weighted_score": round(weighted_total, 2),
        "pass": len(failures) == 0,
        "failures": failures,
        "evaluated_at": datetime.now().isoformat(),
    }


# --- Test ---
claim = {
    "id": "CLM-2087",
    "claimant": "James Chen",
    "date": "2024-06-10",
    "amount": 8750,
    "type": "auto_collision",
    "description": "Rear-end collision at intersection. Damage to bumper, trunk, and tail lights."
}

good_summary = "CLM-2087: James Chen filed an auto_collision claim on 2024-06-10 for $8750. Rear-end collision at intersection caused damage to bumper, trunk, and tail lights."
bad_summary = "Car accident. Some damage."

for label, summary in [("Complete", good_summary), ("Incomplete", bad_summary)]:
    print(f"=== {label} Summary ===")
    report = evaluate_and_report(claim, summary)
    for c in CRITERIA:
        print(f"  {c:15s}: {report['scores'][c]}/5 (weight: {CRITERIA[c]['weight']})")
    print(f"  {'Weighted Score':15s}: {report['weighted_score']}/5.0")
    print(f"  {'Result':15s}: {'PASS' if report['pass'] else 'FAIL'}")
    if report['failures']:
        print(f"  Failures: {', '.join(report['failures'])}")
    print()""",
                "expected_output": "Complete Summary\nWeighted Score\nPASS\nIncomplete Summary\nFAIL\nFailures:",
            },
            # Step 4 — exercise
            {
                "type": "exercise",
                "exercise_type": "code_exercise",
                "title": "Build a Classification Evaluator",
                "content": """<h3>Your Turn: Evaluate a Claims Classifier</h3>
<p>Build an evaluator that checks whether an AI's <strong>claim classification</strong> is correct. Given a claim description and the AI's predicted classification, your evaluator should:</p>
<ul>
    <li>Compare the predicted class against the expected class</li>
    <li>Assign a <strong>score</strong> (1 = wrong, 3 = partially correct, 5 = exactly right)</li>
    <li>Provide an <strong>evaluation</strong> string explaining the reasoning</li>
</ul>
<p>Use the test cases provided below. Your output must include a JSON-like result with "score" and "evaluation" keys for each test case.</p>""",
                "code": """import json

# Test cases: claim description, predicted class, expected class
test_cases = [
    {
        "claim": "Roof damaged by hailstorm, several shingles missing",
        "predicted": "weather_damage",
        "expected": "weather_damage"
    },
    {
        "claim": "Slip and fall in insured's store, broken wrist",
        "predicted": "property_damage",
        "expected": "liability_injury"
    },
    {
        "claim": "Fender bender in parking lot, minor scratches",
        "predicted": "auto_collision",
        "expected": "auto_collision"
    },
]

# TODO: Build an evaluate_classification function that returns
# {"score": <int 1-5>, "evaluation": "<reasoning string>"}
# for each test case.

def evaluate_classification(predicted: str, expected: str, claim: str) -> dict:
    # Your code here — compare predicted vs expected,
    # assign a score, and provide evaluation reasoning.
    if predicted == expected:
        return {"score": 5, "evaluation": f"Correct — predicted '{predicted}' matches expected '{expected}'."}
    # Check for partial credit (same broad category)
    broad = lambda c: c.split("_")[0] if "_" in c else c
    if broad(predicted) == broad(expected):
        return {"score": 3, "evaluation": f"Partial — predicted '{predicted}' is in the same category as '{expected}', but not exact."}
    return {"score": 1, "evaluation": f"Wrong — predicted '{predicted}' but expected '{expected}'."}

# Run evaluation
for i, tc in enumerate(test_cases):
    result = evaluate_classification(tc['predicted'], tc['expected'], tc['claim'])
    print(f"Case {i+1}: score={result['score']}, evaluation={result['evaluation']}")""",
                "validation": {
                    "type": "output_contains",
                    "expected": ["score", "evaluation"],
                },
                "hints": [
                    "If predicted == expected, score should be 5 with a positive evaluation message.",
                    "If predicted != expected, score should be 1 and the evaluation should mention what the correct class was.",
                    "You can add partial credit (score=3) if the classes are in the same broad category.",
                ],
            },
        ],
    },

    # ── Module 2: Building Evaluation Datasets ───────────────────────────
    {
        "id": 2,
        "title": "Building Evaluation Datasets",
        "subtitle": "Create golden datasets that define what 'correct' looks like for your AI",
        "icon": "database",
        "estimated_time": "30 min",
        "objectives": [
            "Understand what golden datasets are and why they're essential for reliable evaluation",
            "Build an evaluation dataset of insurance claims with expected classifications",
            "Extend datasets with edge cases to stress-test your AI's weak points",
        ],
        "steps": [
            # Step 1 — concept
            {
                "type": "concept",
                "title": "Golden Datasets",
                "content": """<h3>What Is a Golden Dataset?</h3>
<p>A <strong>golden dataset</strong> (or evaluation dataset) is a curated set of input/output pairs where the "correct" answer is known. It's the ground truth you measure your AI against.</p>

<p>Think of it like a test suite for your code — except instead of testing functions, you're testing <em>AI behavior</em>.</p>

<h3>How to Build One</h3>
<ul>
    <li><strong>Start with production data</strong> — sample real inputs your system has processed. Have domain experts label the correct outputs.</li>
    <li><strong>Add edge cases</strong> — ambiguous inputs, unusual formats, boundary conditions. These are where AI systems fail most often.</li>
    <li><strong>Version them</strong> — as your system evolves, so should your dataset. Track changes with timestamps and version numbers.</li>
    <li><strong>Keep them balanced</strong> — ensure all categories/classes are represented, not just the common ones.</li>
</ul>

<h3>Insurance Example</h3>
<p>For a claims classifier, your golden dataset would include:</p>
<ul>
    <li><strong>Clear cases</strong> — "Car hit a deer on I-95" → <code>auto_collision</code></li>
    <li><strong>Ambiguous cases</strong> — "Water damage from neighbor's overflowing bathtub" → could be <code>water_damage</code> or <code>liability</code></li>
    <li><strong>Rare categories</strong> — fraud cases, acts of God, multi-peril claims</li>
    <li><strong>Format variations</strong> — formal reports, casual descriptions, multilingual inputs</li>
</ul>

<h3>Dataset Size Guidelines</h3>
<p>You don't need thousands of examples to start:</p>
<ul>
    <li><strong>Minimum viable</strong>: 20-50 examples (enough to catch obvious problems)</li>
    <li><strong>Solid coverage</strong>: 100-200 examples (good for regression testing)</li>
    <li><strong>Production-grade</strong>: 500+ examples (statistical significance across categories)</li>
</ul>
<p>The key is <em>quality over quantity</em>. 50 well-chosen examples beat 500 randomly sampled ones.</p>""",
            },
            # Step 2 — code: dataset + classifier
            {
                "type": "code",
                "title": "Create and Run an Evaluation Dataset",
                "content": """<h3>Building a Claims Classification Dataset</h3>
<p>We'll create a dataset of 5 insurance claims with known correct classifications, then run a simulated classifier against them and track accuracy.</p>""",
                "code": """import json
from datetime import datetime

# --- Golden Dataset: 5 insurance claims with expected classifications ---
EVAL_DATASET = [
    {
        "id": "EVAL-001",
        "description": "Tree fell on roof during thunderstorm, punctured through shingles into attic",
        "expected_class": "weather_damage",
        "difficulty": "easy",
    },
    {
        "id": "EVAL-002",
        "description": "Rear-ended at stop light, airbags deployed, driver transported to hospital",
        "expected_class": "auto_collision",
        "difficulty": "easy",
    },
    {
        "id": "EVAL-003",
        "description": "Customer slipped on wet floor in insured's restaurant, fractured hip",
        "expected_class": "liability_injury",
        "difficulty": "medium",
    },
    {
        "id": "EVAL-004",
        "description": "Burst pipe flooded finished basement, damaged furniture and electronics",
        "expected_class": "water_damage",
        "difficulty": "easy",
    },
    {
        "id": "EVAL-005",
        "description": "Employee injured operating forklift, crushed foot requires surgery",
        "expected_class": "workers_comp",
        "difficulty": "medium",
    },
]

# --- Simulated classifier (mimics an LLM classifier) ---
CLASSIFIER_RESPONSES = {
    "EVAL-001": "weather_damage",
    "EVAL-002": "auto_collision",
    "EVAL-003": "liability_injury",
    "EVAL-004": "water_damage",
    "EVAL-005": "liability_injury",  # Intentional misclassification
}

def classify_claim(claim_id: str, description: str) -> str:
    \"\"\"Simulated LLM classifier.\"\"\"
    return CLASSIFIER_RESPONSES.get(claim_id, "unknown")


# --- Run evaluation ---
results = []
correct = 0

print("=== Running Evaluation Dataset ===\\n")
for case in EVAL_DATASET:
    predicted = classify_claim(case['id'], case['description'])
    is_correct = predicted == case['expected_class']
    if is_correct:
        correct += 1

    result = {
        "id": case['id'],
        "expected": case['expected_class'],
        "predicted": predicted,
        "correct": is_correct,
        "difficulty": case['difficulty'],
    }
    results.append(result)

    status = "PASS" if is_correct else "FAIL"
    print(f"  [{status}] {case['id']}: expected={case['expected_class']}, predicted={predicted}")

accuracy = correct / len(EVAL_DATASET)
print(f"\\n=== Results ===")
print(f"  Total:    {len(EVAL_DATASET)}")
print(f"  Correct:  {correct}")
print(f"  Failed:   {len(EVAL_DATASET) - correct}")
print(f"  Accuracy: {accuracy:.0%}")

# Identify failure patterns
failures = [r for r in results if not r['correct']]
if failures:
    print(f"\\n=== Failure Analysis ===")
    for f in failures:
        print(f"  {f['id']}: predicted '{f['predicted']}' instead of '{f['expected']}' (difficulty: {f['difficulty']})")""",
                "expected_output": "Running Evaluation Dataset\nPASS\nPASS\nPASS\nPASS\nFAIL\nAccuracy: 80%\nFailure Analysis",
            },
            # Step 3 — exercise: extend with edge cases
            {
                "type": "exercise",
                "exercise_type": "code_exercise",
                "title": "Extend the Dataset with Edge Cases",
                "content": """<h3>Your Turn: Add Ambiguous Claims</h3>
<p>Edge cases are where classifiers struggle most. Add <strong>2 ambiguous claims</strong> to the dataset and run the full evaluation. Your edge cases should be genuinely hard to classify — claims that could plausibly belong to multiple categories.</p>
<ul>
    <li>Mark your new cases with <code>"difficulty": "edge_case"</code></li>
    <li>Run the classifier against the full dataset (original 5 + your 2)</li>
    <li>Report overall accuracy and accuracy specifically on edge cases</li>
</ul>""",
                "code": """import json

# Original dataset
eval_dataset = [
    {"id": "EVAL-001", "description": "Tree fell on roof during thunderstorm", "expected_class": "weather_damage", "difficulty": "easy"},
    {"id": "EVAL-002", "description": "Rear-ended at stop light, airbags deployed", "expected_class": "auto_collision", "difficulty": "easy"},
    {"id": "EVAL-003", "description": "Customer slipped on wet floor in restaurant", "expected_class": "liability_injury", "difficulty": "medium"},
    {"id": "EVAL-004", "description": "Burst pipe flooded finished basement", "expected_class": "water_damage", "difficulty": "easy"},
    {"id": "EVAL-005", "description": "Employee injured operating forklift", "expected_class": "workers_comp", "difficulty": "medium"},
]

# TODO: Add 2 edge_case entries to eval_dataset
# Example: a claim that could be water_damage OR weather_damage
# Each must have: id, description, expected_class, difficulty="edge_case"

# TODO: Build a simple classifier function
def classify_claim(description: str) -> str:
    # Simple keyword-based classifier
    pass

# TODO: Run evaluation on full dataset, compute:
# - Overall accuracy
# - edge_case accuracy specifically
# Print results including "accuracy" and "edge_case" in output""",
                "validation": {
                    "type": "output_contains",
                    "expected": ["accuracy", "edge_case"],
                },
                "hints": [
                    "Good edge cases: 'Flooding from storm surge entered ground floor' (weather_damage vs water_damage), 'Delivery driver injured on client premises' (workers_comp vs liability_injury).",
                    "Use keyword matching for the classifier: check for words like 'storm', 'collision', 'slip', 'pipe', 'employee'.",
                    "Filter results by difficulty=='edge_case' to compute edge-case accuracy separately.",
                ],
            },
        ],
    },

    # ── Module 3: Regression Testing for Prompts ─────────────────────────
    {
        "id": 3,
        "title": "Regression Testing for Prompts",
        "subtitle": "Catch quality drops before they reach production — A/B test your prompts",
        "icon": "flask",
        "estimated_time": "30 min",
        "objectives": [
            "Understand how prompt changes can silently degrade AI output quality",
            "Compare two prompts against the same dataset and quantify differences",
            "Build regression reports that flag when a new prompt is worse than the baseline",
        ],
        "steps": [
            # Step 1 — concept
            {
                "type": "concept",
                "title": "Why Prompts Need Regression Testing",
                "content": """<h3>Prompt Changes Break Things Silently</h3>
<p>You tweak a prompt to fix one edge case. It works! But now three other cases that used to work are broken. You don't find out until a customer complains — because <strong>prompts don't have type systems or compilers</strong>.</p>

<p>This is the AI equivalent of "it works on my machine." A prompt change that improves one scenario can degrade another, and there's no syntax error to catch it.</p>

<h3>The Regression Testing Pattern</h3>
<ol>
    <li><strong>Baseline</strong> — Run your evaluation dataset against the current (known-good) prompt. Record scores.</li>
    <li><strong>Change</strong> — Modify the prompt (new instructions, examples, formatting).</li>
    <li><strong>Compare</strong> — Run the same dataset against the new prompt. Compare scores dimension by dimension.</li>
    <li><strong>Decide</strong> — If the new prompt is better overall <em>without significant regressions</em>, ship it. Otherwise, iterate.</li>
</ol>

<h3>Key Metrics</h3>
<ul>
    <li><strong>Average score delta</strong> — Is the new prompt better on average?</li>
    <li><strong>Regression count</strong> — How many test cases got <em>worse</em>?</li>
    <li><strong>Max regression</strong> — What's the worst single-case degradation?</li>
    <li><strong>Category breakdown</strong> — Does it help on easy cases but hurt on hard ones?</li>
</ul>

<h3>A/B Testing in Production</h3>
<p>Once regression testing passes offline, you can A/B test in production:</p>
<ul>
    <li>Route 10% of traffic to the new prompt</li>
    <li>Collect Langfuse scores on both variants</li>
    <li>Compare quality metrics with statistical significance</li>
    <li>Gradually increase traffic to the winner</li>
</ul>

<p><strong>Insurance context:</strong> Imagine you're improving a prompt that generates claims denial letters. A regression could mean the letter omits a required legal disclosure — a compliance violation. Testing catches this before it reaches a policyholder.</p>""",
            },
            # Step 2 — code: A vs B comparison
            {
                "type": "code",
                "title": "Prompt A vs Prompt B Comparison",
                "content": """<h3>Comparing Two Prompts on the Same Dataset</h3>
<p>We'll simulate running two different classification prompts against the same evaluation dataset and compare their performance side by side.</p>""",
                "code": """import json

# --- Evaluation dataset ---
eval_dataset = [
    {"id": "TC-01", "description": "Hail shattered windshield while parked", "expected": "weather_damage"},
    {"id": "TC-02", "description": "T-boned at intersection, total loss", "expected": "auto_collision"},
    {"id": "TC-03", "description": "Visitor tripped on broken sidewalk", "expected": "liability_injury"},
    {"id": "TC-04", "description": "Frozen pipe burst, flooded kitchen", "expected": "water_damage"},
    {"id": "TC-05", "description": "Warehouse worker fell from ladder", "expected": "workers_comp"},
    {"id": "TC-06", "description": "Lightning struck garage, started fire", "expected": "weather_damage"},
    {"id": "TC-07", "description": "Sideswipe on highway merge", "expected": "auto_collision"},
    {"id": "TC-08", "description": "Dog bit mail carrier on property", "expected": "liability_injury"},
]

# --- Simulated prompt results ---
# Prompt A (baseline): a simple classification prompt
prompt_a_results = {
    "TC-01": "weather_damage",
    "TC-02": "auto_collision",
    "TC-03": "liability_injury",
    "TC-04": "water_damage",
    "TC-05": "workers_comp",
    "TC-06": "weather_damage",
    "TC-07": "auto_collision",
    "TC-08": "liability_injury",
}

# Prompt B (candidate): attempted improvement — but introduced a regression
prompt_b_results = {
    "TC-01": "weather_damage",
    "TC-02": "auto_collision",
    "TC-03": "liability_injury",
    "TC-04": "water_damage",
    "TC-05": "liability_injury",   # REGRESSION: was correct, now wrong
    "TC-06": "property_damage",    # REGRESSION: was correct, now wrong
    "TC-07": "auto_collision",
    "TC-08": "liability_injury",
}


def score_results(dataset, predictions):
    \"\"\"Score predictions: 1 for correct, 0 for incorrect.\"\"\"
    scores = {}
    for case in dataset:
        predicted = predictions.get(case['id'], 'unknown')
        scores[case['id']] = 1 if predicted == case['expected'] else 0
    return scores


# --- Compare ---
scores_a = score_results(eval_dataset, prompt_a_results)
scores_b = score_results(eval_dataset, prompt_b_results)

print("=== Prompt A vs Prompt B ===\\n")
print(f"{'Test Case':<10} {'Expected':<20} {'Prompt A':<12} {'Prompt B':<12} {'Delta':<8}")
print("-" * 62)

regressions = 0
improvements = 0

for case in eval_dataset:
    cid = case['id']
    sa = scores_a[cid]
    sb = scores_b[cid]
    delta = sb - sa

    if delta < 0:
        regressions += 1
        marker = " <-- REGRESSION"
    elif delta > 0:
        improvements += 1
        marker = " <-- IMPROVED"
    else:
        marker = ""

    print(f"{cid:<10} {case['expected']:<20} {'PASS' if sa else 'FAIL':<12} {'PASS' if sb else 'FAIL':<12} {delta:>+d}{marker}")

acc_a = sum(scores_a.values()) / len(scores_a)
acc_b = sum(scores_b.values()) / len(scores_b)

print(f"\\n=== Summary ===")
print(f"Prompt A accuracy: {acc_a:.0%}")
print(f"Prompt B accuracy: {acc_b:.0%}")
print(f"Improvements:      {improvements}")
print(f"Regressions:       {regressions}")
print(f"Verdict:           {'SHIP IT' if acc_b > acc_a and regressions == 0 else 'DO NOT SHIP — regressions detected'}")""",
                "expected_output": "Prompt A vs Prompt B\nREGRESSION\nPrompt A accuracy: 100%\nPrompt B accuracy: 75%\nRegressions:\nDO NOT SHIP",
            },
            # Step 3 — code: regression report
            {
                "type": "code",
                "title": "Build a Regression Report",
                "content": """<h3>Detailed Regression Report</h3>
<p>A good regression report doesn't just say "worse" — it shows <em>exactly what broke</em>, computes deltas, and helps you decide whether the change is safe to ship.</p>""",
                "code": """import json
from datetime import datetime

# --- Evaluation data with multi-dimension scores ---
eval_cases = [
    {"id": "TC-01", "input": "Hail shattered windshield", "category": "weather"},
    {"id": "TC-02", "input": "Rear-ended at stop light", "category": "auto"},
    {"id": "TC-03", "input": "Visitor tripped on sidewalk", "category": "liability"},
    {"id": "TC-04", "input": "Burst pipe in basement", "category": "water"},
    {"id": "TC-05", "input": "Worker fell from scaffold", "category": "workers_comp"},
    {"id": "TC-06", "input": "Lightning hit the barn", "category": "weather"},
]

# Simulated scores (accuracy 1-5) from each prompt version
baseline_scores = {"TC-01": 5, "TC-02": 5, "TC-03": 4, "TC-04": 5, "TC-05": 4, "TC-06": 5}
candidate_scores = {"TC-01": 5, "TC-02": 5, "TC-03": 5, "TC-04": 3, "TC-05": 2, "TC-06": 5}


def build_regression_report(cases, baseline, candidate):
    \"\"\"Build a detailed regression report comparing two prompt versions.\"\"\"
    report = {
        "generated_at": datetime.now().isoformat(),
        "total_cases": len(cases),
        "details": [],
        "regressions": [],
        "improvements": [],
        "unchanged": [],
    }

    for case in cases:
        cid = case['id']
        b_score = baseline[cid]
        c_score = candidate[cid]
        delta = c_score - b_score

        detail = {
            "id": cid,
            "input": case['input'],
            "category": case['category'],
            "baseline_score": b_score,
            "candidate_score": c_score,
            "delta": delta,
        }
        report['details'].append(detail)

        if delta < 0:
            report['regressions'].append(detail)
        elif delta > 0:
            report['improvements'].append(detail)
        else:
            report['unchanged'].append(detail)

    # Aggregate metrics
    b_avg = sum(baseline.values()) / len(baseline)
    c_avg = sum(candidate.values()) / len(candidate)

    report['summary'] = {
        "baseline_avg": round(b_avg, 2),
        "candidate_avg": round(c_avg, 2),
        "avg_delta": round(c_avg - b_avg, 2),
        "regression_count": len(report['regressions']),
        "improvement_count": len(report['improvements']),
        "max_regression": min((d['delta'] for d in report['details']), default=0),
        "verdict": "PASS" if len(report['regressions']) == 0 and c_avg >= b_avg else "FAIL",
    }

    return report


# --- Generate and display the report ---
report = build_regression_report(eval_cases, baseline_scores, candidate_scores)

print("=" * 60)
print("       PROMPT REGRESSION REPORT")
print("=" * 60)

print(f"\\nBaseline avg score:  {report['summary']['baseline_avg']}/5")
print(f"Candidate avg score: {report['summary']['candidate_avg']}/5")
print(f"Delta:               {report['summary']['avg_delta']:+.2f}")

print(f"\\n--- Test Case Results ---")
for d in report['details']:
    status = "regression" if d['delta'] < 0 else ("improved" if d['delta'] > 0 else "unchanged")
    print(f"  {d['id']} [{d['category']:12s}]: {d['baseline_score']}→{d['candidate_score']} (delta: {d['delta']:+d}) {status.upper()}")

if report['regressions']:
    print(f"\\n--- Regressions ({len(report['regressions'])}) ---")
    for r in report['regressions']:
        print(f"  {r['id']}: {r['input']}")
        print(f"    Score dropped {r['baseline_score']} → {r['candidate_score']} (delta: {r['delta']:+d})")

if report['improvements']:
    print(f"\\n--- Improvements ({len(report['improvements'])}) ---")
    for imp in report['improvements']:
        print(f"  {imp['id']}: score {imp['baseline_score']} → {imp['candidate_score']} (+{imp['delta']})")

print(f"\\n--- Verdict ---")
print(f"  Regressions: {report['summary']['regression_count']}")
print(f"  Max regression: {report['summary']['max_regression']:+d}")
print(f"  Result: {report['summary']['verdict']}")""",
                "expected_output": "PROMPT REGRESSION REPORT\nBaseline avg score\nCandidate avg score\nregression\nRegressions\nVerdict\nFAIL",
            },
            # Step 4 — exercise
            {
                "type": "exercise",
                "exercise_type": "code_exercise",
                "title": "Compare Baseline vs 'Improved' Prompt",
                "content": """<h3>Your Turn: Is the New Prompt Actually Better?</h3>
<p>You've been given a baseline prompt and an "improved" prompt. Run both against a test set and determine if the new prompt is actually better or if it introduced regressions.</p>
<ul>
    <li>Score each test case for both prompts</li>
    <li>Compute the <strong>baseline</strong> average and candidate average</li>
    <li>Count <strong>regression</strong>s (cases where the candidate is worse)</li>
    <li>Print a clear verdict</li>
</ul>""",
                "code": """# Test set with expected outputs
test_set = [
    {"id": "R-01", "input": "Flood from storm surge", "expected": "weather_damage"},
    {"id": "R-02", "input": "Multi-car pileup on I-95", "expected": "auto_collision"},
    {"id": "R-03", "input": "Child fell in pool at insured hotel", "expected": "liability_injury"},
    {"id": "R-04", "input": "Sprinkler malfunction soaked server room", "expected": "water_damage"},
    {"id": "R-05", "input": "Electrician shocked while on job", "expected": "workers_comp"},
]

# Simulated baseline prompt predictions
baseline_predictions = {
    "R-01": "weather_damage",
    "R-02": "auto_collision",
    "R-03": "liability_injury",
    "R-04": "water_damage",
    "R-05": "workers_comp",
}

# Simulated "improved" prompt predictions
improved_predictions = {
    "R-01": "water_damage",       # Changed — is this a regression?
    "R-02": "auto_collision",
    "R-03": "liability_injury",
    "R-04": "property_damage",    # Changed — is this a regression?
    "R-05": "workers_comp",
}

# TODO: Score both prompts against the test set
# TODO: Compute baseline and improved accuracy
# TODO: Identify regressions
# TODO: Print a report with "regression" and "baseline" in the output""",
                "validation": {
                    "type": "output_contains",
                    "expected": ["regression", "baseline"],
                },
                "hints": [
                    "Score each prediction: 1 if it matches expected, 0 otherwise.",
                    "A regression is any case where the improved prompt scores lower than the baseline.",
                    "Print something like 'baseline accuracy: 100%' and 'regressions found: 2'.",
                ],
            },
        ],
    },

    # ── Module 4: Production Monitoring Pipeline ─────────────────────────
    {
        "id": 4,
        "title": "Production Monitoring Pipeline",
        "subtitle": "Trace, evaluate, and alert on AI quality in real time",
        "icon": "activity",
        "estimated_time": "35 min",
        "objectives": [
            "Understand how to monitor LLM quality in production with traces and sampling",
            "Build an automated monitoring pipeline with quality checks and alerting",
            "Combine tracing, evaluation, and feedback loops into a complete monitoring system",
        ],
        "steps": [
            # Step 1 — concept
            {
                "type": "concept",
                "title": "Production Monitoring for AI Systems",
                "content": """<h3>Why Production Monitoring Is Different for AI</h3>
<p>Traditional monitoring asks: <em>"Is it up? Is it fast?"</em> AI monitoring asks: <em>"Is it correct? Is it getting worse?"</em></p>

<p>A claims processing system can return 200 OK with sub-second latency while producing completely wrong classifications. Standard health checks won't catch this.</p>

<h3>The Monitoring Stack</h3>
<ul>
    <li><strong>Trace every LLM call</strong> — log input, output, model, latency, tokens, and cost. Langfuse does this natively.</li>
    <li><strong>Sample for evaluation</strong> — you can't evaluate every call (too expensive). Sample 5-10% and run LLM-as-judge on them.</li>
    <li><strong>Alert on quality drops</strong> — set thresholds on your quality metrics. If the 1-hour rolling average drops below 4.0/5, page someone.</li>
    <li><strong>Feedback loops</strong> — user corrections and complaints feed back into your evaluation dataset, improving your golden set over time.</li>
</ul>

<h3>Combining Langfuse Traces with Automated Evaluation</h3>
<p>The full pipeline looks like this:</p>
<ol>
    <li>User submits a claim → your app classifies it</li>
    <li>Langfuse records the trace (input, output, latency, tokens)</li>
    <li>A background job samples recent traces</li>
    <li>LLM-as-judge evaluates the sampled outputs</li>
    <li>Scores are attached to traces in Langfuse</li>
    <li>Dashboard shows quality trends; alerts fire on drops</li>
    <li>User feedback (corrections) gets added to the golden dataset</li>
</ol>

<h3>Alert Strategies</h3>
<ul>
    <li><strong>Threshold alerts</strong> — average quality below X in the last N minutes</li>
    <li><strong>Trend alerts</strong> — quality dropping even if still above threshold</li>
    <li><strong>Anomaly alerts</strong> — sudden spike in a specific error pattern</li>
    <li><strong>Category alerts</strong> — one claim type's accuracy diverges from others</li>
</ul>

<p><strong>The goal:</strong> catch quality problems in minutes, not weeks. Every hour of undetected degradation means more misrouted claims, incorrect payouts, or compliance violations.</p>""",
            },
            # Step 2 — code: monitoring pipeline
            {
                "type": "code",
                "title": "Build a Monitoring Pipeline",
                "content": """<h3>Simulating Production Monitoring</h3>
<p>We'll simulate a stream of production traces, run automated quality checks on sampled traces, and generate alerts when quality drops.</p>""",
                "code": """import json
import random
from datetime import datetime, timedelta

random.seed(42)

# --- Simulate production traces ---
CLAIM_TYPES = ["auto_collision", "weather_damage", "water_damage", "liability_injury", "workers_comp"]

def generate_traces(n=20):
    \"\"\"Simulate n production LLM traces.\"\"\"
    traces = []
    base_time = datetime(2024, 7, 15, 9, 0, 0)

    for i in range(n):
        expected = random.choice(CLAIM_TYPES)

        # Simulate some errors — 20% chance of misclassification
        if random.random() < 0.20:
            predicted = random.choice([c for c in CLAIM_TYPES if c != expected])
            quality_score = random.uniform(1.5, 3.0)
        else:
            predicted = expected
            quality_score = random.uniform(3.8, 5.0)

        trace = {
            "trace_id": f"trace-{i+1:04d}",
            "timestamp": (base_time + timedelta(minutes=i * 3)).isoformat(),
            "input": f"Claim description for {expected} case #{i+1}",
            "output": predicted,
            "expected": expected,
            "latency_ms": random.randint(150, 800),
            "tokens_used": random.randint(200, 600),
            "quality_score": round(quality_score, 2),
        }
        traces.append(trace)
    return traces


def run_quality_checks(traces, threshold=3.5):
    \"\"\"Analyze traces and generate alerts.\"\"\"
    alerts = []
    scores = [t['quality_score'] for t in traces]
    avg_score = sum(scores) / len(scores)
    low_quality = [t for t in traces if t['quality_score'] < threshold]
    misclassified = [t for t in traces if t['output'] != t['expected']]

    # Check 1: Average quality
    if avg_score < 4.0:
        alerts.append({
            "type": "quality_drop",
            "severity": "warning",
            "message": f"Average quality score {avg_score:.2f} is below 4.0 threshold",
        })

    # Check 2: Too many low-quality traces
    low_pct = len(low_quality) / len(traces) * 100
    if low_pct > 15:
        alerts.append({
            "type": "high_failure_rate",
            "severity": "critical",
            "message": f"{low_pct:.0f}% of traces below quality threshold ({len(low_quality)}/{len(traces)})",
        })

    # Check 3: Misclassification rate
    misc_rate = len(misclassified) / len(traces) * 100
    if misc_rate > 10:
        alerts.append({
            "type": "classification_accuracy",
            "severity": "warning",
            "message": f"Misclassification rate at {misc_rate:.0f}% ({len(misclassified)}/{len(traces)})",
        })

    # Check 4: Latency spike
    avg_latency = sum(t['latency_ms'] for t in traces) / len(traces)
    if avg_latency > 500:
        alerts.append({
            "type": "latency_spike",
            "severity": "info",
            "message": f"Average latency {avg_latency:.0f}ms exceeds 500ms threshold",
        })

    return {
        "total_traces": len(traces),
        "avg_quality_score": round(avg_score, 2),
        "low_quality_count": len(low_quality),
        "misclassification_count": len(misclassified),
        "misclassification_rate": f"{misc_rate:.0f}%",
        "avg_latency_ms": round(avg_latency),
        "total_tokens": sum(t['tokens_used'] for t in traces),
        "alerts": alerts,
    }


# --- Run the pipeline ---
print("=== Production Monitoring Pipeline ===\\n")
traces = generate_traces(20)

print(f"Generated {len(traces)} production traces")
print(f"Time range: {traces[0]['timestamp']} to {traces[-1]['timestamp']}\\n")

# Run quality checks
report = run_quality_checks(traces)

print(f"--- Quality Metrics ---")
print(f"  Average quality score: {report['avg_quality_score']}/5.0")
print(f"  Low-quality traces:    {report['low_quality_count']}/{report['total_traces']}")
print(f"  Misclassifications:    {report['misclassification_count']} ({report['misclassification_rate']})")
print(f"  Average latency:       {report['avg_latency_ms']}ms")
print(f"  Total tokens used:     {report['total_tokens']}")

print(f"\\n--- Alerts ({len(report['alerts'])}) ---")
if report['alerts']:
    for alert in report['alerts']:
        icon = {"critical": "CRITICAL", "warning": "WARNING", "info": "INFO"}[alert['severity']]
        print(f"  [{icon}] {alert['type']}: {alert['message']}")
else:
    print("  No alerts — all metrics within normal range.")

print(f"\\n--- Monitoring Summary ---")
status = "HEALTHY" if len(report['alerts']) == 0 else ("DEGRADED" if any(a['severity'] == 'critical' for a in report['alerts']) else "WARNING")
print(f"  System status: {status}")
print(f"  Action required: {'Yes — investigate alerts' if report['alerts'] else 'No'}")""",
                "expected_output": "Production Monitoring Pipeline\nQuality Metrics\nAverage quality score\nAlerts\nWARNING\nMonitoring Summary",
            },
            # Step 3 — exercise
            {
                "type": "exercise",
                "exercise_type": "code_exercise",
                "title": "Build a Complete Monitoring System",
                "content": """<h3>Your Turn: End-to-End Monitoring</h3>
<p>Build a complete monitoring system that:</p>
<ol>
    <li><strong>Traces</strong> — simulate 15 production LLM calls with trace data (input, output, quality score)</li>
    <li><strong>Evaluates</strong> — run automated quality checks on all traces</li>
    <li><strong>Alerts</strong> — generate an alert if average quality is below 4.0 or more than 20% of traces are low-quality</li>
    <li><strong>Reports</strong> — print a summary with the monitoring status and any alerts</li>
</ol>
<p>Your output must include "monitoring" and "alert" somewhere in the printed output.</p>""",
                "code": """import random
from datetime import datetime, timedelta

random.seed(99)

CLAIM_TYPES = ["auto_collision", "weather_damage", "water_damage", "liability_injury", "workers_comp"]

# TODO: Generate 15 simulated traces
# Each trace should have: trace_id, timestamp, input, output, expected, quality_score

# TODO: Run quality evaluation — check average score and low-quality percentage

# TODO: Generate alerts if thresholds are breached

# TODO: Print a monitoring summary report
# Must include the words "monitoring" and "alert" in the output""",
                "validation": {
                    "type": "output_contains",
                    "expected": ["monitoring", "alert"],
                },
                "hints": [
                    "Generate traces in a loop: for i in range(15), create a dict with a random expected class, simulate 25% errors.",
                    "Quality check: compute average score, count traces below 3.5, check if > 20%.",
                    "Print 'monitoring report' as a header and list any 'alert' messages.",
                ],
            },
        ],
    },
]


# ── Public API ────────────────────────────────────────────────────────────

def get_all_modules():
    """Return summary info for all modules (no step content)."""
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
    """Return full module data by ID, or None if not found."""
    for m in MODULES:
        if m["id"] == module_id:
            return m
    return None
