"""Course: Intelligent Document Processing — LangChain chains + Claude API + Vector DBs for document automation."""

MODULES = [
    {
        "id": 1,
        "title": "The Document Processing Challenge",
        "subtitle": "Why insurance companies need AI-powered document pipelines",
        "icon": "file-text",
        "estimated_time": "30 min",
        "objectives": [
            "Understand the scale of document processing in insurance operations",
            "Map the end-to-end AI document pipeline: OCR → classify → extract → validate → route",
            "Build a working document classifier using LLM-based reasoning",
            "Route documents to the correct department based on classification",
        ],
        "steps": [
                        {
                "type": "interactive",
                "exercise_type": "document_sorting_demo",
                "title": "The Problem: Drowning in Documents",
                "content": """<h3>Insurance Document Processing at Scale</h3>

<p>A mid-size insurance company processes <strong>5,000–15,000 documents per day</strong>:</p>

<ul>
<li><strong>Claims forms</strong> — first notice of loss, supplemental claims, amendments</li>
<li><strong>Medical records</strong> — doctor's notes, hospital bills, diagnostic reports</li>
<li><strong>Police reports</strong> — accident reports, incident narratives, witness statements</li>
<li><strong>Invoices</strong> — repair estimates, contractor bills, rental receipts</li>
<li><strong>Correspondence</strong> — emails from claimants, attorney letters, agent notes</li>
</ul>

<p><strong>Try classifying the 5 documents below</strong> — read each snippet and pick the document type and department. Then see how AI handles the same task instantly.</p>

<h4>Manual Processing: The Status Quo</h4>

<table>
<tr><th>Metric</th><th>Manual</th><th>AI-Assisted</th></tr>
<tr><td>Docs processed per hour</td><td>8-12</td><td>200-500</td></tr>
<tr><td>Error rate</td><td>5-15%</td><td>&lt;2%</td></tr>
<tr><td>Cost per document</td><td>$3-8</td><td>$0.10-0.50</td></tr>
<tr><td>Turnaround time</td><td>2-5 days</td><td>Minutes</td></tr>
</table>""",
                "demo_data": {
                    "documents": [
                        {"id": 1, "snippet": "Patient presented to ER with acute lower back pain following workplace incident on 3/15. MRI reveals L4-L5 disc herniation. Recommended: 6 weeks physical therapy, surgical consult if no improvement.", "correct_type": "Medical Record", "correct_dept": "Health Claims", "difficulty": "easy"},
                        {"id": 2, "snippet": "Invoice #INV-8847\nABC Restoration Services\nWater extraction and drying: $4,200\nDrywall replacement (200 sq ft): $3,800\nCarpet removal and replacement: $5,500\nMold remediation: $2,100\nTotal: $15,600\nPayment terms: Net 30", "correct_type": "Invoice", "correct_dept": "Property Claims", "difficulty": "easy"},
                        {"id": 3, "snippet": "I am writing to dispute the denial of my claim #CLM-4421. The damage to my vehicle occurred while it was parked in my driveway, not while driving as stated in your letter. I have security camera footage proving the vehicle was stationary when the tree fell. Please reconsider.", "correct_type": "Correspondence", "correct_dept": "Auto Claims - Appeals", "difficulty": "medium"},
                        {"id": 4, "snippet": "Officer responded to two-vehicle accident at intersection of Elm St and 5th Ave at 14:32. Vehicle 1 (2019 Honda Civic) traveling eastbound. Vehicle 2 (2021 Ford F-150) traveling northbound. Vehicle 1 driver cited for failure to yield. Both drivers transported to Memorial Hospital. BAC test administered to V1 driver: 0.00.", "correct_type": "Police Report", "correct_dept": "Auto Claims - Liability", "difficulty": "medium"},
                        {"id": 5, "snippet": "RE: Subrogation \u2014 Claim #CLM-5592\nPer our investigation, the fire originated from a defective HVAC unit manufactured by ThermoTech Inc (Model HV-4400, serial #TT-882741). We recommend pursuing subrogation against ThermoTech under product liability. Estimated recovery: $45,000.", "correct_type": "Internal Memo", "correct_dept": "Subrogation - Product Liability", "difficulty": "hard"}
                    ],
                    "insight": "You just classified 5 documents. An adjuster does this 200+ times per day. AI classifies all 5 in under 2 seconds with 95%+ accuracy \u2014 and routes them automatically."
                },
            },
            {
                "type": "concept",
                "title": "The AI Document Pipeline",
                "content": """<h3>End-to-End Architecture</h3>

<p>A production document processing pipeline has five stages:</p>

<pre>
Raw Document
    │
    ▼
┌─────────────────┐
│ 1. TEXT EXTRACT  │  OCR / PDF parsing / email body extraction
└────────┬────────┘
         ▼
┌─────────────────┐
│ 2. CLASSIFY     │  LLM determines document type (claim, medical, invoice...)
└────────┬────────┘
         ▼
┌─────────────────┐
│ 3. EXTRACT      │  LLM pulls structured fields (names, dates, amounts)
└────────┬────────┘
         ▼
┌─────────────────┐
│ 4. VALIDATE     │  Rules engine checks completeness, flags anomalies
└────────┬────────┘
         ▼
┌─────────────────┐
│ 5. ROUTE        │  Send to correct handler / department / workflow
└─────────────────┘
</pre>

<h4>Where LLMs Excel vs. Traditional ML</h4>

<table>
<tr><th>Task</th><th>Best Approach</th><th>Why</th></tr>
<tr><td>Classification</td><td>LLM</td><td>Zero-shot, handles new doc types without retraining</td></tr>
<tr><td>Entity extraction</td><td>LLM</td><td>Understands context, handles varied phrasing</td></tr>
<tr><td>OCR</td><td>Traditional (Tesseract, AWS Textract)</td><td>Purpose-built, faster, cheaper</td></tr>
<tr><td>Validation rules</td><td>Rule engine</td><td>Deterministic, auditable, no hallucination risk</td></tr>
<tr><td>Semantic search</td><td>Embeddings + Vector DB</td><td>Find similar docs by meaning, not keywords</td></tr>
</table>

<p>In this course, we combine all three approaches into a single pipeline. Let's start building.</p>""",
            },
            {
                "type": "code",
                "title": "Build a Document Classifier",
                "content": """<p>Our first component: classify raw document text into one of five categories. In production you'd call Claude; here we simulate the LLM to keep things self-contained.</p>

<p>Run the code to see the classifier handle different document types.</p>""",
                "code": """import json
import re
from datetime import datetime

# === Simulated LLM for document classification ===

CLASSIFICATION_RULES = {
    "claim_form": ["claim", "loss", "damage", "incident", "policy number", "claimant",
                    "first notice", "occurrence", "deductible"],
    "medical_record": ["patient", "diagnosis", "treatment", "medical", "doctor", "hospital",
                       "prescription", "injury", "symptom", "clinical"],
    "police_report": ["officer", "badge", "arrest", "witness", "suspect", "patrol",
                      "dispatch", "accident report", "scene", "violation"],
    "invoice": ["invoice", "amount due", "bill", "payment", "total", "subtotal",
                "remit", "account number", "due date", "vendor"],
    "correspondence": ["dear", "sincerely", "regards", "writing to", "follow up",
                       "response to", "attached", "please find", "inquir"],
}

def classify_document(text):
    \"\"\"Classify a document using keyword scoring (simulates LLM classification).\"\"\"
    text_lower = text.lower()
    scores = {}
    for doc_type, keywords in CLASSIFICATION_RULES.items():
        score = sum(1 for kw in keywords if kw in text_lower)
        scores[doc_type] = score

    best_type = max(scores, key=scores.get)
    best_score = scores[best_type]
    total = sum(scores.values()) or 1
    confidence = round(best_score / total, 2) if best_score > 0 else 0.0

    return {
        "document_type": best_type,
        "confidence": confidence,
        "scores": scores,
    }

# === Test with sample documents ===

SAMPLE_DOCS = [
    {
        "id": "DOC-001",
        "text": "FIRST NOTICE OF LOSS - Policy Number: HO-2024-78432. "
                "Claimant: Sarah Mitchell. Date of Loss: 03/15/2024. "
                "Nature of damage: Water damage to basement from burst pipe. "
                "Estimated loss: $12,500. Deductible: $1,000."
    },
    {
        "id": "DOC-002",
        "text": "Patient: James Rivera. DOB: 05/22/1985. "
                "Diagnosis: Lumbar strain with radiculopathy. "
                "Treatment: Physical therapy 3x/week, prescribed Naproxen 500mg. "
                "Doctor: Dr. Anita Patel, MD. Hospital: Regional Medical Center."
    },
    {
        "id": "DOC-003",
        "text": "Invoice #INV-2024-0892. Vendor: AllState Roofing LLC. "
                "Bill To: Pinnacle Insurance Co. Amount Due: $8,750.00. "
                "Description: Emergency roof repair after storm damage. "
                "Payment terms: Net 30. Due date: 04/15/2024."
    },
]

print("=" * 60)
print("DOCUMENT CLASSIFICATION RESULTS")
print("=" * 60)

for doc in SAMPLE_DOCS:
    result = classify_document(doc["text"])
    print(f"\\nDocument {doc['id']}:")
    print(f"  Type:       {result['document_type']}")
    print(f"  Confidence: {result['confidence']}")
    print(f"  Scores:     {result['scores']}")
    print(f"  Status:     classified ✓")
""",
                "expected_output": "classified",
            },
            {
                "type": "exercise",
                "exercise_type": "code_exercise",
                "title": "Classify and Route Documents",
                "content": """<h3>Exercise: Build a Classification + Routing Pipeline</h3>

<p>You have 5 incoming documents. Your task:</p>
<ol>
<li>Classify each document using the classifier</li>
<li>Route it to the correct department based on its type</li>
<li>Print a routing summary</li>
</ol>

<p><strong>Routing rules:</strong></p>
<ul>
<li><code>claim_form</code> → Claims Department</li>
<li><code>medical_record</code> → Medical Review Unit</li>
<li><code>police_report</code> → Investigation Team</li>
<li><code>invoice</code> → Accounts Payable</li>
<li><code>correspondence</code> → Customer Service</li>
</ul>""",
                "code": """# Document routing exercise
# Complete the route_document function and process all 5 documents

ROUTING_TABLE = {
    "claim_form": "Claims Department",
    "medical_record": "Medical Review Unit",
    "police_report": "Investigation Team",
    "invoice": "Accounts Payable",
    "correspondence": "Customer Service",
}

CLASSIFICATION_RULES = {
    "claim_form": ["claim", "loss", "damage", "incident", "policy number", "claimant",
                    "first notice", "occurrence", "deductible"],
    "medical_record": ["patient", "diagnosis", "treatment", "medical", "doctor", "hospital",
                       "prescription", "injury", "symptom", "clinical"],
    "police_report": ["officer", "badge", "arrest", "witness", "suspect", "patrol",
                      "dispatch", "accident report", "scene", "violation"],
    "invoice": ["invoice", "amount due", "bill", "payment", "total", "subtotal",
                "remit", "account number", "due date", "vendor"],
    "correspondence": ["dear", "sincerely", "regards", "writing to", "follow up",
                       "response to", "attached", "please find", "inquir"],
}

def classify_document(text):
    text_lower = text.lower()
    scores = {}
    for doc_type, keywords in CLASSIFICATION_RULES.items():
        score = sum(1 for kw in keywords if kw in text_lower)
        scores[doc_type] = score
    best_type = max(scores, key=scores.get)
    best_score = scores[best_type]
    total = sum(scores.values()) or 1
    confidence = round(best_score / total, 2) if best_score > 0 else 0.0
    return {"document_type": best_type, "confidence": confidence}

DOCUMENTS = [
    {"id": "DOC-101", "text": "FIRST NOTICE OF LOSS - Policy Number HO-445123. Claimant: Robert Chen. Incident: Tree fell on garage during windstorm. Damage estimate $18,200."},
    {"id": "DOC-102", "text": "Patient: Maria Gonzalez. Diagnosis: Whiplash, cervical strain. Treatment plan: Chiropractic care 2x/week. Doctor: Dr. Lee, Regional Hospital."},
    {"id": "DOC-103", "text": "Officer Badge #4412. Accident report filed 03/20/2024. Two-vehicle collision at Elm St and 5th Ave. Witness statements attached. Scene photographed."},
    {"id": "DOC-104", "text": "Invoice #8834 from Metro Auto Body. Bill for collision repair: $6,340. Parts: $3,200, Labor: $3,140. Payment due within 30 days. Remit to account #77291."},
    {"id": "DOC-105", "text": "Dear Claims Adjuster, I am writing to follow up on my claim submitted last month. Please find attached the additional documentation you requested. Sincerely, Tom Baker."},
]

def route_document(doc):
    # TODO: Classify the document, look up the routing destination, and return results
    pass

# TODO: Process all documents and print routing summary
# Each document should show: classified, routed, and destination department
""",
                "validation": {
                    "type": "output_contains",
                    "expected": ["classified", "routed"],
                },
                "hints": [
                    "Call classify_document(doc['text']) to get the type, then look up the department in ROUTING_TABLE.",
                    "Your route_document function should return a dict with 'id', 'document_type', 'department', and 'confidence'.",
                    "Loop through DOCUMENTS, call route_document on each, and print results with 'classified' and 'routed' in the output.",
                ],
            },
        ],
    },
    {
        "id": 2,
        "title": "Entity Extraction Chains",
        "subtitle": "Pull structured data from unstructured insurance documents",
        "icon": "database",
        "estimated_time": "30 min",
        "objectives": [
            "Design prompt templates for structured entity extraction",
            "Extract policy numbers, names, dates, amounts, and injury types from narratives",
            "Handle edge cases: missing fields, ambiguous dates, multiple amounts",
            "Build a flexible extraction chain that works across document types",
        ],
        "steps": [
            {
                "type": "concept",
                "title": "Structured Extraction from Chaos",
                "content": """<h3>The Extraction Challenge</h3>

<p>Insurance documents contain critical structured data buried in free text. The same information appears in wildly different forms:</p>

<table>
<tr><th>Field</th><th>Variations</th></tr>
<tr><td>Policy Number</td><td><code>HO-2024-78432</code>, <code>Policy #78432</code>, <code>policy number: 78432</code>, <code>Pol. No. HO78432</code></td></tr>
<tr><td>Date</td><td><code>03/15/2024</code>, <code>March 15, 2024</code>, <code>15th of March</code>, <code>last Tuesday</code></td></tr>
<tr><td>Amount</td><td><code>$12,500</code>, <code>twelve thousand five hundred</code>, <code>approx 12.5K</code>, <code>12500.00 USD</code></td></tr>
<tr><td>Injury</td><td><code>broken arm</code>, <code>fracture of left radius</code>, <code>upper extremity injury</code></td></tr>
</table>

<h4>Key Entities for Insurance Documents</h4>
<ul>
<li><strong>Policy number</strong> — links to customer record</li>
<li><strong>Claimant name</strong> — who's making the claim</li>
<li><strong>Incident date</strong> — when it happened</li>
<li><strong>Damage type</strong> — what kind of loss (water, fire, collision, theft, injury)</li>
<li><strong>Estimated amount</strong> — dollar value of the claim</li>
<li><strong>Provider/vendor</strong> — doctor, repair shop, contractor</li>
</ul>

<p>An LLM-based extraction chain handles all these variations naturally — no regex engineering required.</p>""",
            },
            {
                "type": "code",
                "title": "Build an Extraction Chain",
                "content": """<p>Build a LangChain-style extraction chain using prompt templates. The chain takes raw document text and returns structured JSON with the extracted entities.</p>

<p>Run to see extraction from a claim narrative.</p>""",
                "code": """import json
import re

# === LangChain-style prompt template for extraction ===

EXTRACTION_TEMPLATE = \"\"\"You are an insurance document processor. Extract the following fields from the document text.
Return a JSON object with these keys:
- policy_number: string or null
- claimant_name: string or null
- incident_date: string (ISO format) or null
- damage_type: string or null
- estimated_amount: number or null
- provider: string or null

Document text:
{document_text}

Extracted JSON:\"\"\"

def format_prompt(template, **kwargs):
    \"\"\"LangChain-style prompt formatting.\"\"\"
    return template.format(**kwargs)

# === Simulated extraction (pattern-based, mimics LLM output) ===

def extract_entities(text):
    \"\"\"Extract structured entities from document text (simulates LLM extraction).\"\"\"
    entities = {
        "policy_number": None,
        "claimant_name": None,
        "incident_date": None,
        "damage_type": None,
        "estimated_amount": None,
        "provider": None,
    }

    # Policy number patterns
    policy_match = re.search(r'(?:policy\s*(?:number|#|no\.?)?:?\s*)([A-Z]{0,3}-?\d{4,}-?\d{0,6})', text, re.IGNORECASE)
    if policy_match:
        entities["policy_number"] = policy_match.group(1).strip()

    # Name extraction (after Claimant:, Patient:, etc.)
    name_match = re.search(r'(?:claimant|patient|insured|name)[\s:]+([A-Z][a-z]+ [A-Z][a-z]+)', text)
    if name_match:
        entities["claimant_name"] = name_match.group(1)

    # Date extraction
    date_match = re.search(r'(\d{1,2}/\d{1,2}/\d{4})', text)
    if date_match:
        parts = date_match.group(1).split('/')
        entities["incident_date"] = f"{parts[2]}-{parts[0].zfill(2)}-{parts[1].zfill(2)}"

    # Amount extraction
    amount_match = re.search(r'\$([0-9,]+(?:\.\d{2})?)', text)
    if amount_match:
        entities["estimated_amount"] = float(amount_match.group(1).replace(',', ''))

    # Damage type keywords
    damage_types = {
        "water": ["water", "flood", "pipe", "leak", "burst"],
        "fire": ["fire", "burn", "smoke", "electrical fire"],
        "collision": ["collision", "accident", "vehicle", "crash", "car"],
        "theft": ["theft", "stolen", "burglar", "break-in"],
        "wind": ["wind", "storm", "tornado", "hurricane", "tree fell"],
        "injury": ["injury", "hurt", "whiplash", "fracture", "strain"],
    }
    text_lower = text.lower()
    for dtype, keywords in damage_types.items():
        if any(kw in text_lower for kw in keywords):
            entities["damage_type"] = dtype
            break

    # Provider extraction
    provider_match = re.search(r'(?:doctor|dr\.|hospital|vendor|from)\s*:?\s*([A-Z][a-z]+(?:\s[A-Z][a-z]+){0,3}(?:\s(?:LLC|Inc|MD|Hospital|Center))?)', text)
    if provider_match:
        entities["provider"] = provider_match.group(1).strip()

    return entities

# === Test the extraction chain ===

CLAIM_NARRATIVE = \"\"\"FIRST NOTICE OF LOSS
Policy Number: HO-2024-78432
Claimant: Sarah Mitchell
Date of Loss: 03/15/2024

On the morning of March 15th, the insured discovered significant water damage
in the basement of their home at 142 Oak Lane, Springfield. A pipe had burst
overnight due to freezing temperatures. The damage includes flooring, drywall,
and personal property. Estimated loss: $12,500. A plumber from Reliable
Plumbing Services performed emergency repairs costing $850.\"\"\"

# Format the prompt (this is what we'd send to Claude)
prompt = format_prompt(EXTRACTION_TEMPLATE, document_text=CLAIM_NARRATIVE)
print("=== Formatted Prompt (first 200 chars) ===")
print(prompt[:200] + "...\\n")

# Run extraction
result = extract_entities(CLAIM_NARRATIVE)

print("=== Extracted Entities ===")
for key, value in result.items():
    status = "✓" if value else "✗ missing"
    print(f"  {key:20s}: {value}  ({status})")

print(f"\\nExtraction complete — extracted {sum(1 for v in result.values() if v)} of {len(result)} fields")
""",
                "expected_output": "Extraction complete",
            },
            {
                "type": "code",
                "title": "Handle Edge Cases and Confidence Scoring",
                "content": """<p>Real documents have missing fields, ambiguous values, and multiple possible matches. A robust extraction chain needs confidence scores and fallback handling.</p>

<p>Run to see how the chain handles messy, incomplete documents.</p>""",
                "code": """import json
import re

def extract_with_confidence(text):
    \"\"\"Extract entities with confidence scores for each field.\"\"\"
    results = {}

    # --- Policy number ---
    policy_patterns = [
        (r'policy\s*number\s*:?\s*([A-Z]{2}-\d{4}-\d{4,6})', 0.95),
        (r'policy\s*#\s*(\d{4,8})', 0.85),
        (r'pol\.?\s*no\.?\s*:?\s*([A-Z0-9-]+)', 0.70),
    ]
    results["policy_number"] = _extract_with_patterns(text, policy_patterns)

    # --- Claimant name ---
    name_patterns = [
        (r'(?:claimant|insured)\s*:?\s*([A-Z][a-z]+ [A-Z][a-z]+)', 0.95),
        (r'(?:patient|name)\s*:?\s*([A-Z][a-z]+ [A-Z][a-z]+)', 0.85),
        (r'(?:Mr\.|Mrs\.|Ms\.)\s+([A-Z][a-z]+ [A-Z][a-z]+)', 0.75),
    ]
    results["claimant_name"] = _extract_with_patterns(text, name_patterns)

    # --- Date ---
    date_patterns = [
        (r'(?:date of loss|incident date)\s*:?\s*(\d{1,2}/\d{1,2}/\d{4})', 0.95),
        (r'(?:on|dated?)\s+(\d{1,2}/\d{1,2}/\d{4})', 0.80),
        (r'(\d{1,2}/\d{1,2}/\d{4})', 0.60),  # bare date, could be anything
    ]
    results["incident_date"] = _extract_with_patterns(text, date_patterns)

    # --- Amount ---
    amounts = re.findall(r'\$([0-9,]+(?:\.\d{2})?)', text)
    if len(amounts) == 1:
        results["estimated_amount"] = {
            "value": float(amounts[0].replace(',', '')),
            "confidence": 0.85,
            "note": "single amount found"
        }
    elif len(amounts) > 1:
        parsed = [float(a.replace(',', '')) for a in amounts]
        results["estimated_amount"] = {
            "value": max(parsed),
            "confidence": 0.60,
            "note": f"multiple amounts found ({amounts}), using largest"
        }
    else:
        results["estimated_amount"] = {"value": None, "confidence": 0.0, "note": "no amount found"}

    return results

def _extract_with_patterns(text, patterns):
    \"\"\"Try patterns in order of confidence, return first match.\"\"\"
    for pattern, confidence in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            return {"value": match.group(1), "confidence": confidence}
    return {"value": None, "confidence": 0.0}

# === Test with edge cases ===

EDGE_CASE_DOCS = [
    {
        "id": "EDGE-1",
        "label": "Clean document (all fields present)",
        "text": "Policy Number: HO-2024-55123. Claimant: David Park. Date of Loss: 04/01/2024. Water damage from burst pipe. Estimated repair: $7,200."
    },
    {
        "id": "EDGE-2",
        "label": "Missing policy number, multiple amounts",
        "text": "Patient: Lisa Thompson presented on 03/28/2024 with knee injury. Treatment cost: $1,200. Follow-up MRI: $3,400. Total expected: $4,600."
    },
    {
        "id": "EDGE-3",
        "label": "Informal correspondence, minimal structure",
        "text": "Hi, this is about the accident on 02/14/2024. My car was hit in a parking lot. The repair shop quoted me $2,800 but I think it'll be more. My policy is #442918. Thanks, Mike."
    },
]

print("=" * 65)
print("EXTRACTION WITH CONFIDENCE SCORING")
print("=" * 65)

for doc in EDGE_CASE_DOCS:
    print(f"\\n--- {doc['id']}: {doc['label']} ---")
    result = extract_with_confidence(doc["text"])

    for field, data in result.items():
        conf = data["confidence"]
        val = data["value"]
        note = data.get("note", "")

        if conf >= 0.80:
            level = "HIGH"
        elif conf >= 0.50:
            level = "MED "
        else:
            level = "LOW "

        display_val = val if val else "(not found)"
        extra = f" — {note}" if note else ""
        print(f"  [{level} {conf:.2f}] {field:20s}: {display_val}{extra}")

print("\\nEdge case handling complete — confidence scoring helps flag uncertain extractions")
""",
                "expected_output": "Edge case handling complete",
            },
            {
                "type": "exercise",
                "exercise_type": "code_exercise",
                "title": "Multi-Type Extraction Chain",
                "content": """<h3>Exercise: Flexible Extraction Across Document Types</h3>

<p>Build a single extraction chain that handles three different document types — each has different fields to extract:</p>

<ul>
<li><strong>Claim form</strong> → policy_number, claimant_name, incident_date, damage_type, estimated_amount</li>
<li><strong>Medical record</strong> → patient_name, diagnosis, treatment, provider, treatment_cost</li>
<li><strong>Invoice</strong> → invoice_number, vendor, amount_due, due_date, description</li>
</ul>

<p>Use the document type to select the right extraction template, then extract and print results.</p>""",
                "code": """import re

# Extraction schemas per document type
EXTRACTION_SCHEMAS = {
    "claim_form": ["policy_number", "claimant_name", "incident_date", "damage_type", "estimated_amount"],
    "medical_record": ["patient_name", "diagnosis", "treatment", "provider", "treatment_cost"],
    "invoice": ["invoice_number", "vendor", "amount_due", "due_date", "description"],
}

DOCUMENTS = [
    {
        "id": "MX-001",
        "type": "claim_form",
        "text": "Policy Number: AU-2024-33210. Claimant: Angela Torres. Date of Loss: 03/22/2024. "
                "Rear-end collision on Highway 9. Vehicle damage estimated at $9,400."
    },
    {
        "id": "MX-002",
        "type": "medical_record",
        "text": "Patient: Angela Torres. DOB: 07/14/1990. Diagnosis: Cervical strain, mild concussion. "
                "Treatment: Neck brace, rest, follow-up in 2 weeks. Doctor: Dr. Rachel Kim at Valley Medical. Cost: $2,150."
    },
    {
        "id": "MX-003",
        "type": "invoice",
        "text": "Invoice #INV-90234. From: Highway Auto Repair LLC. Amount Due: $9,400.00. "
                "Description: Collision repair — rear bumper, trunk, tail lights. Due Date: 04/22/2024."
    },
]

def extract_for_type(doc_type, text):
    \"\"\"Extract entities based on document type. Returns dict of field: value.
    TODO: Implement extraction logic for each document type.
    \"\"\"
    pass

# TODO: Loop through DOCUMENTS, extract entities for each, and print results
# Output should contain "extracted" and "entities" for each document
""",
                "validation": {
                    "type": "output_contains",
                    "expected": ["extracted", "entities"],
                },
                "hints": [
                    "Use EXTRACTION_SCHEMAS[doc_type] to know which fields to extract for each type.",
                    "Use regex patterns similar to the previous steps — re.search for policy numbers, names, amounts, dates, etc.",
                    "For each document, print the type, then the extracted entities, using the words 'extracted' and 'entities'.",
                ],
            },
        ],
    },
    {
        "id": 3,
        "title": "Semantic Document Search",
        "subtitle": "Find relevant documents by meaning, not just keywords",
        "icon": "search",
        "estimated_time": "30 min",
        "objectives": [
            "Understand why keyword search fails for insurance documents",
            "Build a simulated embedding and vector search pipeline",
            "Search processed documents by semantic similarity",
            "Combine semantic search with metadata filtering",
        ],
        "steps": [
            {
                "type": "concept",
                "title": "Beyond Keyword Search",
                "content": """<h3>Why Keyword Search Fails for Insurance</h3>

<p>After processing thousands of documents, adjusters need to <strong>find relevant ones quickly</strong>. Traditional keyword search breaks down:</p>

<table>
<tr><th>Query</th><th>Keyword Search Finds</th><th>Should Also Find</th></tr>
<tr><td>"heart attack"</td><td>Docs with "heart attack"</td><td>"cardiac event", "myocardial infarction", "MI"</td></tr>
<tr><td>"car crash"</td><td>Docs with "car crash"</td><td>"vehicle collision", "auto accident", "fender bender"</td></tr>
<tr><td>"water damage"</td><td>Docs with "water damage"</td><td>"burst pipe", "flooding", "leak", "moisture intrusion"</td></tr>
<tr><td>"slip and fall"</td><td>Docs with "slip and fall"</td><td>"premises liability", "trip hazard", "fell on property"</td></tr>
</table>

<h4>How Vector Search Works</h4>

<ol>
<li><strong>Embed</strong> — Convert each document into a high-dimensional vector (array of numbers) that captures its meaning</li>
<li><strong>Store</strong> — Put vectors in a vector database (or in-memory index)</li>
<li><strong>Query</strong> — Convert the search query into a vector too</li>
<li><strong>Match</strong> — Find documents whose vectors are closest to the query vector</li>
</ol>

<p>Documents about "cardiac event" and "heart attack" end up near each other in vector space — even though they share no words.</p>

<p>In production, you'd use a real embedding model (like Claude's or OpenAI's) and a vector DB (Weaviate, Pinecone, pgvector). Here we simulate the pipeline to understand the mechanics.</p>""",
            },
            {
                "type": "code",
                "title": "Build a Document Search System",
                "content": """<p>Build a complete semantic search pipeline: embed documents, store them, and search by meaning. We use a simulated embedding that captures topic-level similarity.</p>

<p>Run to see how semantic search finds related documents that keyword search would miss.</p>""",
                "code": """import math
from collections import Counter

# === Simulated embedding model ===
# Maps concepts to topic dimensions (simulates what a real embedding captures)

TOPIC_DIMENSIONS = {
    "water": ["water", "pipe", "flood", "leak", "burst", "moisture", "plumbing", "basement"],
    "fire": ["fire", "smoke", "burn", "electrical", "arson", "flame", "heat", "soot"],
    "vehicle": ["car", "vehicle", "collision", "accident", "crash", "driver", "highway", "bumper", "auto"],
    "medical": ["injury", "patient", "doctor", "hospital", "treatment", "diagnosis", "pain", "therapy", "medical"],
    "theft": ["theft", "stolen", "burglar", "break-in", "security", "lock", "missing", "robbery"],
    "weather": ["storm", "wind", "hail", "tornado", "hurricane", "tree", "lightning", "weather"],
    "financial": ["amount", "cost", "dollar", "payment", "estimate", "total", "invoice", "bill", "expensive"],
    "legal": ["attorney", "lawsuit", "liability", "negligence", "court", "witness", "settlement", "dispute"],
}

def embed_text(text):
    \"\"\"Create a simple topic-based embedding vector.\"\"\"
    text_lower = text.lower()
    words = set(text_lower.split())
    vector = []
    for topic, keywords in TOPIC_DIMENSIONS.items():
        score = sum(1 for kw in keywords if kw in words or kw in text_lower)
        vector.append(score)
    # Normalize
    magnitude = math.sqrt(sum(v*v for v in vector)) or 1
    return [v / magnitude for v in vector]

def cosine_similarity(vec_a, vec_b):
    \"\"\"Compute cosine similarity between two vectors.\"\"\"
    dot = sum(a * b for a, b in zip(vec_a, vec_b))
    mag_a = math.sqrt(sum(a*a for a in vec_a)) or 1
    mag_b = math.sqrt(sum(b*b for b in vec_b)) or 1
    return dot / (mag_a * mag_b)

# === Document store ===

PROCESSED_DOCUMENTS = [
    {"id": "CLM-001", "type": "claim_form", "summary": "Water damage from burst pipe in basement, flooding ruined flooring and drywall", "amount": 12500},
    {"id": "CLM-002", "type": "claim_form", "summary": "Kitchen fire caused by electrical fault in dishwasher, smoke damage throughout first floor", "amount": 34000},
    {"id": "CLM-003", "type": "claim_form", "summary": "Vehicle collision on highway, rear-end crash caused bumper and trunk damage", "amount": 9400},
    {"id": "CLM-004", "type": "medical_record", "summary": "Patient treated for whiplash injury and cervical strain after auto accident", "amount": 2150},
    {"id": "CLM-005", "type": "claim_form", "summary": "Theft break-in, stolen electronics and jewelry, security camera footage available", "amount": 8200},
    {"id": "CLM-006", "type": "claim_form", "summary": "Storm damage, large tree fell on roof during hurricane winds, extensive structural damage", "amount": 22000},
    {"id": "CLM-007", "type": "claim_form", "summary": "Plumbing leak caused water damage to ceiling and walls of living room", "amount": 5600},
    {"id": "CLM-008", "type": "medical_record", "summary": "Patient diagnosis of lumbar strain with therapy treatment plan after slip and fall", "amount": 3800},
    {"id": "CLM-009", "type": "invoice", "summary": "Auto body repair invoice for collision damage, bumper replacement and paint", "amount": 9400},
    {"id": "CLM-010", "type": "claim_form", "summary": "Neighbor dispute over property damage, potential liability and legal action threatened", "amount": 15000},
]

# Embed all documents
doc_embeddings = []
for doc in PROCESSED_DOCUMENTS:
    vec = embed_text(doc["summary"])
    doc_embeddings.append({"doc": doc, "vector": vec})

def search_documents(query, top_k=5, type_filter=None):
    \"\"\"Search documents by semantic similarity.\"\"\"
    query_vec = embed_text(query)
    results = []
    for item in doc_embeddings:
        if type_filter and item["doc"]["type"] != type_filter:
            continue
        sim = cosine_similarity(query_vec, item["vector"])
        results.append({"doc": item["doc"], "similarity": round(sim, 4)})

    results.sort(key=lambda x: x["similarity"], reverse=True)
    return results[:top_k]

# === Test searches ===

QUERIES = [
    ("flooding in home from plumbing issue", None),
    ("cardiac event after car crash", "medical_record"),
    ("fire caused by faulty appliance", None),
]

print("=" * 65)
print("SEMANTIC DOCUMENT SEARCH")
print("=" * 65)

for query, type_filter in QUERIES:
    filter_label = f" (type={type_filter})" if type_filter else ""
    print(f"\\n--- search: \\"{query}\\"{filter_label} ---")
    results = search_documents(query, top_k=3, type_filter=type_filter)

    for i, r in enumerate(results, 1):
        doc = r["doc"]
        sim = r["similarity"]
        print(f"  {i}. [{sim:.4f}] {doc['id']} — {doc['summary'][:60]}...")

print(f"\\nSearch complete — found similar documents across {len(PROCESSED_DOCUMENTS)} indexed records")
""",
                "expected_output": "Search complete",
            },
            {
                "type": "exercise",
                "exercise_type": "code_exercise",
                "title": "Prior Claims Search Pipeline",
                "content": """<h3>Exercise: Find Relevant Prior Claims</h3>

<p>When a new claim comes in, adjusters need to find <strong>relevant prior claims</strong> — similar incidents, same claimant, potential duplicates. Build a search pipeline that:</p>

<ol>
<li>Takes a new claim description</li>
<li>Searches for semantically similar prior claims</li>
<li>Applies metadata filters (claim type, amount range)</li>
<li>Returns ranked results with similarity scores</li>
</ol>""",
                "code": """import math

TOPIC_DIMENSIONS = {
    "water": ["water", "pipe", "flood", "leak", "burst", "moisture", "plumbing", "basement"],
    "fire": ["fire", "smoke", "burn", "electrical", "arson", "flame", "heat", "soot"],
    "vehicle": ["car", "vehicle", "collision", "accident", "crash", "driver", "highway", "bumper", "auto"],
    "medical": ["injury", "patient", "doctor", "hospital", "treatment", "diagnosis", "pain", "therapy"],
    "theft": ["theft", "stolen", "burglar", "break-in", "security", "lock", "missing", "robbery"],
    "weather": ["storm", "wind", "hail", "tornado", "hurricane", "tree", "lightning"],
    "financial": ["amount", "cost", "dollar", "payment", "estimate", "total", "invoice", "bill"],
    "legal": ["attorney", "lawsuit", "liability", "negligence", "court", "witness", "settlement"],
}

def embed_text(text):
    text_lower = text.lower()
    vector = []
    for topic, keywords in TOPIC_DIMENSIONS.items():
        score = sum(1 for kw in keywords if kw in text_lower)
        vector.append(score)
    magnitude = math.sqrt(sum(v*v for v in vector)) or 1
    return [v / magnitude for v in vector]

def cosine_similarity(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    ma = math.sqrt(sum(x*x for x in a)) or 1
    mb = math.sqrt(sum(x*x for x in b)) or 1
    return dot / (ma * mb)

PRIOR_CLAIMS = [
    {"id": "PC-001", "type": "water", "amount": 12500, "text": "Burst pipe caused basement flooding, water damage to flooring"},
    {"id": "PC-002", "type": "fire", "amount": 34000, "text": "Electrical fire in kitchen from faulty wiring, smoke damage"},
    {"id": "PC-003", "type": "vehicle", "amount": 9400, "text": "Rear-end collision on highway, bumper and trunk damage"},
    {"id": "PC-004", "type": "water", "amount": 5600, "text": "Slow plumbing leak damaged ceiling and walls over several months"},
    {"id": "PC-005", "type": "weather", "amount": 22000, "text": "Hurricane winds knocked tree onto roof, structural damage"},
    {"id": "PC-006", "type": "theft", "amount": 8200, "text": "Home break-in, stolen electronics and jewelry"},
    {"id": "PC-007", "type": "vehicle", "amount": 4300, "text": "Parking lot fender bender, minor bumper dent and scratches"},
    {"id": "PC-008", "type": "fire", "amount": 18000, "text": "Grease fire in restaurant kitchen, extensive smoke and heat damage"},
]

# Embed all prior claims
embedded_claims = [{"claim": c, "vector": embed_text(c["text"])} for c in PRIOR_CLAIMS]

NEW_CLAIMS = [
    {"text": "Water leak from upstairs bathroom caused damage to ceiling below", "max_amount": 10000},
    {"text": "Vehicle accident at intersection, front-end damage from collision", "max_amount": 15000},
]

def search_prior_claims(query_text, max_amount=None, top_k=3):
    \"\"\"Search for similar prior claims with optional amount filter.
    TODO: Implement search with similarity scoring and filtering.
    Return list of dicts with 'claim', 'similarity' keys.
    \"\"\"
    pass

# TODO: For each new claim, search for similar prior claims and print results
# Output should contain "search" and "similar"
""",
                "validation": {
                    "type": "output_contains",
                    "expected": ["search", "similar"],
                },
                "hints": [
                    "Embed the query text, compute cosine_similarity against each embedded_claims entry, filter by max_amount if provided.",
                    "Sort by similarity descending and return top_k results.",
                    "Print results for each new claim using the words 'search' and 'similar' in your output.",
                ],
            },
        ],
    },
    {
        "id": 4,
        "title": "End-to-End Document Pipeline",
        "subtitle": "Chain all components into a production-ready processing system",
        "icon": "git-merge",
        "estimated_time": "35 min",
        "objectives": [
            "Design a complete document processing pipeline with error handling",
            "Chain classification, extraction, validation, and routing together",
            "Implement confidence thresholds and human-in-the-loop escalation",
            "Process document batches and generate processing reports",
        ],
        "steps": [
            {
                "type": "concept",
                "title": "Production Pipeline Architecture",
                "content": """<h3>Putting It All Together</h3>

<p>A production document pipeline isn't just "classify then extract." It needs <strong>error handling, logging, confidence thresholds, and human escalation</strong>.</p>

<pre>
                    ┌──────────────┐
  Raw Document ───▶ │  TEXT EXTRACT │
                    └──────┬───────┘
                           ▼
                    ┌──────────────┐     ┌─────────────────┐
                    │   CLASSIFY   │────▶│ confidence < 0.6 │──▶ HUMAN REVIEW
                    └──────┬───────┘     └─────────────────┘
                           ▼
                    ┌──────────────┐     ┌─────────────────┐
                    │   EXTRACT    │────▶│ missing fields?  │──▶ FLAG + CONTINUE
                    └──────┬───────┘     └─────────────────┘
                           ▼
                    ┌──────────────┐     ┌─────────────────┐
                    │   VALIDATE   │────▶│ rules violated?  │──▶ REJECT / ESCALATE
                    └──────┬───────┘     └─────────────────┘
                           ▼
                    ┌──────────────┐
                    │  STORE + EMBED│
                    └──────┬───────┘
                           ▼
                    ┌──────────────┐
                    │    ROUTE     │──▶ Claims / Medical / AP / Investigation
                    └──────────────┘
</pre>

<h4>Key Production Concerns</h4>

<table>
<tr><th>Concern</th><th>Solution</th></tr>
<tr><td>Low-confidence classification</td><td>Route to human review queue if confidence &lt; threshold</td></tr>
<tr><td>Missing required fields</td><td>Flag document, continue processing with available data</td></tr>
<tr><td>Duplicate detection</td><td>Compare embeddings against recent documents</td></tr>
<tr><td>Audit trail</td><td>Log every decision with timestamps and confidence scores</td></tr>
<tr><td>Error recovery</td><td>Catch exceptions per-document, don't fail the batch</td></tr>
<tr><td>Throughput</td><td>Async processing, batch API calls, queue management</td></tr>
</table>

<p>In the next step, we build the complete pipeline and process a batch of documents through it.</p>""",
            },
            {
                "type": "code",
                "title": "Build the Complete Pipeline",
                "content": """<p>Chain all components together: classify, extract, validate, store, and route. Process a batch of 5 documents through the full flow with logging and error handling.</p>

<p>Run to see the full pipeline in action.</p>""",
                "code": """import json
import re
import math
from datetime import datetime

# ============================================================
# COMPONENT 1: CLASSIFIER
# ============================================================

CLASSIFICATION_RULES = {
    "claim_form": ["claim", "loss", "damage", "incident", "policy number", "claimant",
                    "first notice", "occurrence", "deductible"],
    "medical_record": ["patient", "diagnosis", "treatment", "medical", "doctor", "hospital",
                       "prescription", "injury", "symptom", "clinical"],
    "police_report": ["officer", "badge", "arrest", "witness", "suspect", "patrol",
                      "dispatch", "accident report", "scene", "violation"],
    "invoice": ["invoice", "amount due", "bill", "payment", "total", "subtotal",
                "remit", "account number", "due date", "vendor"],
    "correspondence": ["dear", "sincerely", "regards", "writing to", "follow up",
                       "response to", "attached", "please find", "inquir"],
}

def classify(text):
    text_lower = text.lower()
    scores = {}
    for doc_type, keywords in CLASSIFICATION_RULES.items():
        scores[doc_type] = sum(1 for kw in keywords if kw in text_lower)
    best = max(scores, key=scores.get)
    total = sum(scores.values()) or 1
    return {"type": best, "confidence": round(scores[best] / total, 2)}

# ============================================================
# COMPONENT 2: EXTRACTOR
# ============================================================

def extract(text):
    entities = {}

    m = re.search(r'(?:policy\s*(?:number|#|no)?:?\s*)([A-Z]{0,3}-?\d{4,}-?\d{0,6})', text, re.I)
    entities["policy_number"] = m.group(1).strip() if m else None

    m = re.search(r'(?:claimant|patient|insured|name)[\s:]+([A-Z][a-z]+ [A-Z][a-z]+)', text)
    entities["name"] = m.group(1) if m else None

    m = re.search(r'(\d{1,2}/\d{1,2}/\d{4})', text)
    entities["date"] = m.group(1) if m else None

    amounts = re.findall(r'\$([0-9,]+(?:\.\d{2})?)', text)
    if amounts:
        entities["amount"] = max(float(a.replace(',', '')) for a in amounts)
    else:
        entities["amount"] = None

    return entities

# ============================================================
# COMPONENT 3: VALIDATOR
# ============================================================

REQUIRED_FIELDS = {
    "claim_form": ["policy_number", "name", "amount"],
    "medical_record": ["name", "date"],
    "police_report": ["date"],
    "invoice": ["amount"],
    "correspondence": [],
}

def validate(doc_type, entities):
    required = REQUIRED_FIELDS.get(doc_type, [])
    missing = [f for f in required if not entities.get(f)]
    return {
        "valid": len(missing) == 0,
        "missing_fields": missing,
        "completeness": round((len(required) - len(missing)) / max(len(required), 1), 2),
    }

# ============================================================
# COMPONENT 4: ROUTER
# ============================================================

ROUTING = {
    "claim_form": "Claims Department",
    "medical_record": "Medical Review Unit",
    "police_report": "Investigation Team",
    "invoice": "Accounts Payable",
    "correspondence": "Customer Service",
}

CONFIDENCE_THRESHOLD = 0.3

# ============================================================
# THE PIPELINE
# ============================================================

def process_document(doc_id, text):
    \"\"\"Process a single document through the full pipeline.\"\"\"
    log = {"id": doc_id, "steps": [], "timestamp": datetime.now().isoformat()}

    try:
        # Step 1: Classify
        classification = classify(text)
        log["classification"] = classification
        log["steps"].append("classified")

        if classification["confidence"] < CONFIDENCE_THRESHOLD:
            log["status"] = "escalated"
            log["route"] = "Human Review Queue"
            log["steps"].append("escalated — low confidence")
            return log

        # Step 2: Extract
        entities = extract(text)
        log["entities"] = entities
        log["steps"].append("extracted")

        # Step 3: Validate
        validation = validate(classification["type"], entities)
        log["validation"] = validation
        log["steps"].append("validated")

        if not validation["valid"]:
            log["steps"].append(f"warning: missing {validation['missing_fields']}")

        # Step 4: Route
        log["route"] = ROUTING.get(classification["type"], "Unassigned")
        log["steps"].append("routed")

        log["status"] = "processed"

    except Exception as e:
        log["status"] = "error"
        log["error"] = str(e)

    return log

# ============================================================
# BATCH PROCESSING
# ============================================================

DOCUMENT_BATCH = [
    {"id": "BATCH-001", "text": "FIRST NOTICE OF LOSS. Policy Number: HO-2024-91234. Claimant: Jennifer Walsh. Date of Loss: 04/02/2024. Hail storm caused significant damage to roof and siding. Estimated damage: $16,800."},
    {"id": "BATCH-002", "text": "Patient: Marco Reyes. DOB: 11/03/1978. Diagnosis: Rotator cuff tear. Treatment: Arthroscopic surgery scheduled 04/15/2024. Doctor: Dr. Susan Hayes, Orthopedic Specialist. Pre-surgical estimate: $12,400."},
    {"id": "BATCH-003", "text": "Invoice #INV-2024-1187. Vendor: Apex Water Restoration. Amount Due: $4,200.00. Services: Water extraction, drying, mold remediation. Due Date: 05/01/2024."},
    {"id": "BATCH-004", "text": "Officer Johnson, Badge #7823. Accident report #AR-2024-0456. Three-vehicle collision at Route 9 and Main St. 04/05/2024. Two witnesses on scene. Photos and measurements documented."},
    {"id": "BATCH-005", "text": "Dear Ms. Walsh, I am writing to follow up on claim HO-2024-91234. Please find attached the contractor's estimate and photos of the damage. Sincerely, Jennifer Walsh."},
]

print("=" * 65)
print("DOCUMENT PROCESSING PIPELINE — BATCH RUN")
print("=" * 65)

results = []
for doc in DOCUMENT_BATCH:
    result = process_document(doc["id"], doc["text"])
    results.append(result)

    print(f"\\n{'─' * 50}")
    print(f"Document: {result['id']}")
    print(f"  Status:  {result['status']}")
    print(f"  Steps:   {' → '.join(result['steps'])}")
    if 'classification' in result:
        c = result['classification']
        print(f"  Type:    {c['type']} (confidence: {c['confidence']})")
    if 'entities' in result:
        e = result['entities']
        present = {k: v for k, v in e.items() if v}
        print(f"  Fields:  {json.dumps(present, default=str)}")
    if 'validation' in result:
        v = result['validation']
        print(f"  Valid:   {v['valid']} (completeness: {v['completeness']})")
    print(f"  Route:   {result['route']}")

# Summary
print(f"\\n{'=' * 65}")
print("BATCH SUMMARY")
print(f"{'=' * 65}")
statuses = {}
for r in results:
    statuses[r["status"]] = statuses.get(r["status"], 0) + 1

print(f"  Total documents:  {len(results)}")
for status, count in statuses.items():
    print(f"  {status:18s}: {count}")

routes = {}
for r in results:
    dest = r.get("route", "Unknown")
    routes[dest] = routes.get(dest, 0) + 1
print(f"\\n  Routing distribution:")
for route, count in routes.items():
    print(f"    {route}: {count}")

print(f"\\nPipeline complete — all {len(results)} documents processed through full flow")
""",
                "expected_output": "Pipeline complete",
            },
            {
                "type": "exercise",
                "exercise_type": "code_exercise",
                "title": "Process Documents and Generate Report",
                "content": """<h3>Exercise: Full Pipeline with Processing Report</h3>

<p>Process 3 new documents through the complete pipeline and generate a detailed processing report that includes:</p>

<ul>
<li>Per-document status (processed, escalated, error)</li>
<li>Extraction completeness scores</li>
<li>Routing destinations</li>
<li>Overall batch statistics: total processed, average confidence, average completeness</li>
</ul>

<p>This simulates what a production system's monitoring dashboard would show.</p>""",
                "code": """import json
import re
from datetime import datetime

# --- Pipeline components (same as previous step) ---

CLASSIFICATION_RULES = {
    "claim_form": ["claim", "loss", "damage", "incident", "policy number", "claimant",
                    "first notice", "occurrence", "deductible"],
    "medical_record": ["patient", "diagnosis", "treatment", "medical", "doctor", "hospital",
                       "prescription", "injury", "symptom", "clinical"],
    "police_report": ["officer", "badge", "arrest", "witness", "suspect", "patrol",
                      "dispatch", "accident report", "scene", "violation"],
    "invoice": ["invoice", "amount due", "bill", "payment", "total", "subtotal",
                "remit", "account number", "due date", "vendor"],
    "correspondence": ["dear", "sincerely", "regards", "writing to", "follow up",
                       "response to", "attached", "please find", "inquir"],
}

ROUTING = {
    "claim_form": "Claims Department",
    "medical_record": "Medical Review Unit",
    "police_report": "Investigation Team",
    "invoice": "Accounts Payable",
    "correspondence": "Customer Service",
}

REQUIRED_FIELDS = {
    "claim_form": ["policy_number", "name", "amount"],
    "medical_record": ["name", "date"],
    "police_report": ["date"],
    "invoice": ["amount"],
    "correspondence": [],
}

def classify(text):
    text_lower = text.lower()
    scores = {}
    for doc_type, keywords in CLASSIFICATION_RULES.items():
        scores[doc_type] = sum(1 for kw in keywords if kw in text_lower)
    best = max(scores, key=scores.get)
    total = sum(scores.values()) or 1
    return {"type": best, "confidence": round(scores[best] / total, 2)}

def extract(text):
    entities = {}
    m = re.search(r'(?:policy\\s*(?:number|#|no)?:?\\s*)([A-Z]{0,3}-?\\d{4,}-?\\d{0,6})', text, re.I)
    entities["policy_number"] = m.group(1).strip() if m else None
    m = re.search(r'(?:claimant|patient|insured|name)[\\s:]+([A-Z][a-z]+ [A-Z][a-z]+)', text)
    entities["name"] = m.group(1) if m else None
    m = re.search(r'(\\d{1,2}/\\d{1,2}/\\d{4})', text)
    entities["date"] = m.group(1) if m else None
    amounts = re.findall(r'\\$([0-9,]+(?:\\.\\d{2})?)', text)
    entities["amount"] = max(float(a.replace(',', '')) for a in amounts) if amounts else None
    return entities

def validate(doc_type, entities):
    required = REQUIRED_FIELDS.get(doc_type, [])
    missing = [f for f in required if not entities.get(f)]
    return {"valid": len(missing) == 0, "missing_fields": missing,
            "completeness": round((len(required) - len(missing)) / max(len(required), 1), 2)}

# --- New documents to process ---

NEW_DOCUMENTS = [
    {"id": "RPT-001", "text": "FIRST NOTICE OF LOSS. Policy Number: AU-2024-66210. Claimant: Kevin Brooks. Date of Loss: 04/10/2024. Rear-end collision at traffic light. Other driver cited. Vehicle damage: $7,600. Rental car needed."},
    {"id": "RPT-002", "text": "Patient: Kevin Brooks. DOB: 02/28/1982. Date of visit: 04/10/2024. Diagnosis: Cervical strain, mild concussion. Treatment: Rest, neck brace, follow-up in 10 days. Doctor: Dr. Amy Chen, Urgent Care. Visit cost: $890."},
    {"id": "RPT-003", "text": "Invoice #INV-7745 from QuickFix Auto Body. Amount Due: $7,600.00. Description: Front bumper replacement, hood repair, headlight assembly. Payment terms: Net 45. Due Date: 05/25/2024."},
]

# TODO: Process each document through the pipeline (classify, extract, validate, route)
# TODO: Generate a processing report with:
#   - Per-document details (status, type, confidence, route)
#   - Batch statistics (total processed, avg confidence, avg completeness)
# Output must contain "pipeline" and "processed"
""",
                "validation": {
                    "type": "output_contains",
                    "expected": ["pipeline", "processed"],
                },
                "hints": [
                    "Build a process_document(doc_id, text) function that calls classify, extract, validate in sequence and returns a results dict.",
                    "Track confidence and completeness values in lists so you can compute averages for the report.",
                    "Print a final summary with 'pipeline' and 'processed' — e.g., 'Pipeline report: 3 documents processed'.",
                ],
            },
        ],
    },
]


def get_all_modules():
    return [{"id": m["id"], "title": m["title"], "subtitle": m["subtitle"],
             "step_count": len(m["steps"]), "estimated_time": m["estimated_time"],
             "objectives": m["objectives"]} for m in MODULES]


def get_module(module_id: int):
    for m in MODULES:
        if m["id"] == module_id:
            return m
    return None
