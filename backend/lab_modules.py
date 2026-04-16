"""Lab module definitions — content, exercises, and validation for each module."""

MODULES = [
    {
        "id": 1,
        "title": "What Are Vector Databases?",
        "subtitle": "Why keyword search isn't enough for insurance claims",
        "icon": "brain",
        "estimated_time": "15 min",
        "objectives": [
            "Understand what embeddings are and why they matter",
            "Learn the difference between keyword and semantic search",
            "See why insurance companies need vector databases",
        ],
        "steps": [
            {
                "type": "interactive",
                "title": "See It First: Why Keywords Fail",
                "content": """You're a claims adjuster. A policyholder calls and says: *"My car got jacked from the parking lot."*

You search your database of 220 claims. **Click a scenario below** and watch what happens — keyword search finds the *wrong* claims, while semantic search finds the *right* ones.

Look at the highlighted words in each keyword result — that's the ONLY reason it was returned.""",
                "exercise_type": "search_comparison",
                "scenarios": [
                    {
                        "label": "🔥 Faulty wiring started a blaze",
                        "keyword_query": "tenant says our faulty wiring sparked a blaze in their unit",
                        "semantic_query": "tenant says our faulty wiring sparked a blaze in their unit",
                        "expected_types": ["Fire"],
                        "insight": "Keyword matched on generic words like 'wiring' and 'unit' — returning plumbing, slip-and-fall, and product claims that happen to contain those words. Semantic search understood this describes a fire caused by electrical problems and found actual fire claims.",
                    },
                    {
                        "label": "💧 Place is waterlogged",
                        "keyword_query": "the place is completely waterlogged and soggy",
                        "semantic_query": "the place is completely waterlogged and soggy",
                        "expected_types": ["Water Damage", "Flood"],
                        "insight": "'Waterlogged' and 'soggy' don't exist in any claim. Claims say 'burst pipe', 'flooding', 'water damage'. Keyword matched filler words like 'place' and 'completely', returning random claims. Semantic search knew this means water damage.",
                    },
                    {
                        "label": "🏗️ Hurt on dangerous machinery",
                        "keyword_query": "injured myself handling dangerous machinery",
                        "semantic_query": "injured myself handling dangerous machinery",
                        "expected_types": ["Workplace Injury", "Repetitive Strain", "Chemical Exposure"],
                        "insight": "'Injured' appears in many unrelated claims — slip-and-fall, car accidents, deck collapses. Keyword grabbed anything containing that common word. Semantic search understood this is about a workplace machinery accident and found actual occupational injury claims.",
                    },
                    {
                        "label": "🚛 Van stolen off our lot",
                        "keyword_query": "delivery van was stolen right off our lot",
                        "semantic_query": "delivery van was stolen right off our lot",
                        "expected_types": ["Theft"],
                        "insight": "Even though the word 'stolen' is in the query, keyword search was distracted by 'delivery' and 'van' — returning collision and slip-and-fall claims. Semantic search looked past the noise words and found the actual theft claims.",
                    },
                    {
                        "label": "⚖️ Stumbled, now suing",
                        "keyword_query": "patron stumbled on loose carpet and is suing",
                        "semantic_query": "patron stumbled on loose carpet and is suing",
                        "expected_types": ["Slip and Fall"],
                        "insight": "'Stumbled' isn't in any claim — they say 'slipped', 'tripped', 'fell'. Keyword found claims mentioning 'carpet' or 'suing' but from the wrong categories. Semantic search connected 'stumbled' to slip-and-fall liability.",
                    },
                    {
                        "label": "🔍 Keyword wins: Exact ID",
                        "keyword_query": "CLM-042",
                        "semantic_query": "CLM-042",
                        "expected_types": None,
                        "insight": "For exact identifiers like claim IDs — keyword search is the right tool. It finds the exact match instantly. 'CLM-042' has no semantic meaning. Use each search type where it excels!",
                    },
                ],
            },
            {
                "type": "concept",
                "title": "Why Did That Happen?",
                "content": """What you just saw is the **vocabulary gap problem** — the #1 challenge in insurance claims search.

A policyholder says **"my car got jacked."** An adjuster writes **"vehicle theft."** A police report says **"stolen automobile."** Same event, almost no words in common.

**Keyword search** splits your query into individual words and looks for exact matches. It found results — but the *wrong* results, because it matched on generic words like "parking" or "employee" instead of understanding the *meaning*.

**Semantic search** converts text into numbers (called **embeddings**) that capture meaning. "Jacked," "theft," and "stolen" all map to similar numbers — so the search finds what you actually meant.

**This is why insurance companies need vector databases.** They bridge the gap between how people *describe* incidents and how claims are *recorded*.""",
            },
            {
                "type": "concept",
                "title": "What Are Embeddings?",
                "content": """An **embedding** is a list of numbers (a vector) that captures the *meaning* of a piece of text.

Think of it like GPS coordinates for meaning:
- "water damage in basement" → `[0.23, -0.87, 0.45, ...]` (384 numbers)
- "flooding in lower level" → `[0.21, -0.85, 0.42, ...]` (similar numbers!)
- "car stolen from parking lot" → `[-0.56, 0.12, 0.78, ...]` (very different numbers)

Texts with similar meanings get similar vectors. We measure similarity using **distance** — closer vectors = more similar meaning.

A **vector database** like Weaviate stores these embeddings alongside your data and lets you search by meaning:
1. Your query text gets converted to a vector
2. The database finds the closest vectors (most similar meanings)
3. You get back the most relevant results — even without matching keywords""",
            },
            {
                "type": "interactive",
                "title": "Explore the Vector Space",
                "content": """Below is a 2D visualization of insurance claim embeddings. Each dot is a claim, positioned by its meaning. **Claims with similar meanings cluster together.**

- **Hover** over dots to see claim descriptions
- **Notice** how auto claims cluster separately from property claims
- **Look for** water damage claims grouping together, regardless of exact wording

This is what the vector database "sees" — a landscape of meaning where similar claims are neighbors.""",
                "exercise_type": "embedding_visualization",
            },
            {
                "type": "quiz",
                "title": "Check Your Understanding",
                "content": "Match each search approach to the query type it handles best.",
                "exercise_type": "drag_drop_match",
                "quiz_data": {
                    "pairs": [
                        {
                            "query": "Find claims with claim_id = CLM-042",
                            "answer": "keyword",
                            "explanation": "Exact ID lookup — keyword/structured search is perfect for this",
                        },
                        {
                            "query": "Find claims similar to 'flooding ruined the basement carpet'",
                            "answer": "semantic",
                            "explanation": "Meaning-based search — vector DB finds similar descriptions regardless of word choice",
                        },
                        {
                            "query": "All claims filed in 2024 in the Northeast region",
                            "answer": "keyword",
                            "explanation": "Structured filter on exact field values — SQL/keyword search handles this",
                        },
                        {
                            "query": "Find potential duplicate claims for a car theft report",
                            "answer": "semantic",
                            "explanation": "Need to match meaning — different people describe car theft differently",
                        },
                    ]
                },
            },
        ],
    },
    {
        "id": 2,
        "title": "Setting Up Weaviate & Your First Schema",
        "subtitle": "Connect to Weaviate and define your insurance claims structure",
        "icon": "database",
        "estimated_time": "20 min",
        "objectives": [
            "Connect to a Weaviate instance and verify it's running",
            "Understand how vector DB schemas work",
            "Create and modify a collection schema for insurance claims",
        ],
        "steps": [
            {
                "type": "concept",
                "title": "What is a Schema in Weaviate?",
                "content": """In a traditional database, you define tables with columns. In Weaviate, you define **collections** with **properties**.

The key difference: one or more text properties will be **vectorized** (converted to embeddings) automatically. Other properties can be stored as metadata for filtering.

For our insurance claims, we need:
- **`description`** → vectorized (this is what we'll search by meaning)
- **`claim_id`**, **`claim_type`**, **`amount`**, etc. → metadata (for filtering, not vectorized)

Weaviate can use built-in vectorizer modules, or you can bring your own embeddings. In our lab, we use the `all-MiniLM-L6-v2` model from `sentence-transformers` to compute embeddings locally and pass them to Weaviate. This is a common production pattern — it gives you full control over the embedding model.""",
            },
            {
                "type": "code",
                "title": "Step 1: Connect to Weaviate",
                "content": """First, let's connect to our local Weaviate instance and check that it's running.

Click **Run** to execute the code:""",
                "code": """import weaviate

# Connect to local Weaviate instance
client = weaviate.connect_to_local()

# Check if it's ready
meta = client.get_meta()
print(f"Weaviate version: {meta.get('version', 'unknown')}")
print(f"Modules: {list(meta.get('modules', {}).keys())}")
print("\\nConnection successful!")

client.close()""",
                "exercise_type": "run_code",
                "expected_output_contains": "Connection successful",
            },
            {
                "type": "code",
                "title": "Step 2: Create the InsuranceClaim Collection",
                "content": """Now let's define our schema. We'll create an `InsuranceClaim` collection with properties for each field.

We use `Configure.Vectorizer.none()` because we compute embeddings locally with `sentence-transformers` and pass them to Weaviate ourselves. This "bring your own vectors" pattern is common in production.""",
                "code": """import weaviate
import weaviate.classes as wvc
from weaviate.classes.config import Property, DataType, Configure

client = weaviate.connect_to_local()

# Delete if exists (clean start)
if client.collections.exists("InsuranceClaim"):
    client.collections.delete("InsuranceClaim")

# Create collection with schema
# We use Vectorizer.none() — we'll compute embeddings locally
client.collections.create(
    name="InsuranceClaim",
    vectorizer_config=Configure.Vectorizer.none(),
    properties=[
        Property(name="claim_id", data_type=DataType.TEXT),
        Property(name="description", data_type=DataType.TEXT),  # We'll embed this field
        Property(name="claim_type", data_type=DataType.TEXT),
        Property(name="sub_type", data_type=DataType.TEXT),
        Property(name="amount", data_type=DataType.NUMBER),
        Property(name="status", data_type=DataType.TEXT),
        Property(name="region", data_type=DataType.TEXT),
        Property(name="date_filed", data_type=DataType.TEXT),
        Property(name="policyholder_type", data_type=DataType.TEXT),
        Property(name="priority", data_type=DataType.TEXT),
    ],
)

print("InsuranceClaim collection created!")

# Verify
config = client.collections.get("InsuranceClaim").config.get()
print(f"\\nProperties: {[p.name for p in config.properties]}")
print(f"Vectorizer: {config.vectorizer}")

client.close()""",
                "exercise_type": "run_code",
                "expected_output_contains": "InsuranceClaim collection created",
            },
            {
                "type": "code",
                "title": "Exercise: Add a New Property",
                "content": """Your task: Add a `fraud_score` property (NUMBER type) to the existing schema. This could be used later to store ML-predicted fraud probability.

**Edit the code below**, then click **Run**:""",
                "code": """import weaviate
from weaviate.classes.config import Property, DataType

client = weaviate.connect_to_local()
collection = client.collections.get("InsuranceClaim")

# ──────────────────────────────────────────────────────
# TODO: Add a new property called "fraud_score" with DataType.NUMBER
# Hint: use collection.config.add_property(...)
# Your code below ▼
# ──────────────────────────────────────────────────────



# Verify it was added
config = collection.config.get()
prop_names = [p.name for p in config.properties]
print(f"Properties: {prop_names}")

if "fraud_score" in prop_names:
    print("\\n Exercise complete! fraud_score property added.")
else:
    print("\\n Not yet — add the fraud_score property above.")

client.close()""",
                "exercise_type": "code_exercise",
                "validation": {
                    "type": "output_contains",
                    "expected": "Exercise complete",
                    "hint": "Use: collection.config.add_property(Property(name='fraud_score', data_type=DataType.NUMBER))",
                },
            },
        ],
    },
    {
        "id": 3,
        "title": "Loading Insurance Data & Creating Embeddings",
        "subtitle": "Import claims and see how text becomes vectors",
        "icon": "upload",
        "estimated_time": "20 min",
        "objectives": [
            "Batch-import insurance claims into Weaviate",
            "Understand how embeddings are created automatically",
            "Verify data was loaded correctly",
        ],
        "steps": [
            {
                "type": "concept",
                "title": "How Data Ingestion Works",
                "content": """When you add data to Weaviate with bring-your-own vectors, here's the flow:

1. **You load your data** — claim_id, description, amount, etc.
2. **You compute embeddings locally** using `sentence-transformers` (all-MiniLM-L6-v2)
3. **You send objects + vectors** to Weaviate in a batch
4. **Weaviate stores both** the data and vector together for fast similarity search

This pattern gives you full control over the embedding model. Our 220 claims will embed and load in seconds.

**Important for insurance use cases:** The quality of your embeddings depends on the text you embed. Rich, detailed claim descriptions produce better embeddings than terse ones.""",
            },
            {
                "type": "code",
                "title": "Step 1: Load Claims Data",
                "content": """Let's load our 220 synthetic insurance claims into Weaviate using batch import.

Click **Run** to import the data:""",
                "code": """import weaviate
import json
from lab_helpers import embed_batch

client = weaviate.connect_to_local()
collection = client.collections.get("InsuranceClaim")

# Check current count
agg = collection.aggregate.over_all(total_count=True)
if agg.total_count > 0:
    print(f"Collection already has {agg.total_count} objects. Skipping import.")
else:
    # Load claims from file
    with open("insurance_data/claims.json") as f:
        claims = json.load(f)

    print(f"Loading {len(claims)} claims...")

    # Step 1: Compute embeddings for all descriptions
    descriptions = [c["description"] for c in claims]
    print("Computing embeddings locally with all-MiniLM-L6-v2...")
    vectors = embed_batch(descriptions)
    print(f"Generated {len(vectors)} vectors of dimension {len(vectors[0])}")

    # Step 2: Batch import with vectors
    with collection.batch.dynamic() as batch:
        for claim, vec in zip(claims, vectors):
            batch.add_object(properties=claim, vector=vec)

    # Verify
    agg = collection.aggregate.over_all(total_count=True)
    print(f"\\nSuccessfully loaded {agg.total_count} claims!")

    # Show a sample
    sample = collection.query.fetch_objects(limit=3)
    for obj in sample.objects:
        print(f"  {obj.properties['claim_id']}: {obj.properties['description'][:80]}...")

client.close()""",
                "exercise_type": "run_code",
                "expected_output_contains": "claims",
            },
            {
                "type": "code",
                "title": "Step 2: Inspect an Embedding",
                "content": """Let's look at what an actual embedding looks like. We'll fetch a claim and examine its vector.

Click **Run**:""",
                "code": """import weaviate

client = weaviate.connect_to_local()
collection = client.collections.get("InsuranceClaim")

# Fetch one object with its vector
result = collection.query.fetch_objects(limit=1, include_vector=True)
obj = result.objects[0]

vec = obj.vector.get("default") if isinstance(obj.vector, dict) else obj.vector

print(f"Claim: {obj.properties['claim_id']}")
print(f"Description: {obj.properties['description'][:100]}...")
print(f"\\nVector dimensions: {len(vec)}")
print(f"First 10 values: {[round(v, 4) for v in vec[:10]]}")
print(f"Min: {min(vec):.4f}, Max: {max(vec):.4f}")
print(f"\\nThis {len(vec)}-dimensional vector captures the MEANING of this claim description!")

client.close()""",
                "exercise_type": "run_code",
                "expected_output_contains": "Vector dimensions",
            },
            {
                "type": "code",
                "title": "Exercise: Count Claims by Type",
                "content": """Write code to count how many claims exist for each claim_type. This verifies our data was loaded correctly and gives you practice querying Weaviate.

**Edit the code below**, then click **Run**:""",
                "code": """import weaviate
from weaviate.classes.query import Filter

client = weaviate.connect_to_local()
collection = client.collections.get("InsuranceClaim")

claim_types = ["Auto", "Property", "Liability", "Health", "Workers Comp"]

print("Claims by type:")
print("-" * 30)

total = 0
for ct in claim_types:
    # ──────────────────────────────────────────────────────
    # TODO: Use collection.aggregate.over_all() with a filter to count claims of this type
    # Hint: collection.aggregate.over_all(total_count=True, filters=Filter.by_property("claim_type").equal(ct))
    # Your code below ▼
    # ──────────────────────────────────────────────────────
    count = 0  # Replace this with the actual count

    print(f"  {ct:15s}: {count}")
    total += count

print("-" * 30)
print(f"  {'Total':15s}: {total}")

if total == 220:
    print("\\n All 220 claims accounted for!")
elif total > 0:
    print(f"\\n Found {total} claims. Keep going!")
else:
    print("\\n Replace count = 0 with the aggregate query.")

client.close()""",
                "exercise_type": "code_exercise",
                "validation": {
                    "type": "output_contains",
                    "expected": "claims accounted for",
                    "hint": "Replace `count = 0` with: `result = collection.aggregate.over_all(total_count=True, filters=Filter.by_property('claim_type').equal(ct))` then `count = result.total_count`",
                },
            },
        ],
    },
    {
        "id": 4,
        "title": "Semantic Search for Claims",
        "subtitle": "Find claims by meaning, not just keywords",
        "icon": "search",
        "estimated_time": "25 min",
        "objectives": [
            "Perform semantic (nearText) searches on insurance claims",
            "Combine semantic search with structured filters",
            "Understand distance/certainty scores",
        ],
        "steps": [
            {
                "type": "concept",
                "title": "How Semantic Search Works in Weaviate",
                "content": """Weaviate offers several search methods:

**1. nearText** — You provide text, Weaviate embeds it and finds the closest vectors
```python
collection.query.near_text(query="water damage", limit=5)
```

**2. Filters** — Narrow results by metadata (like SQL WHERE clauses)
```python
collection.query.near_text(
    query="water damage",
    filters=Filter.by_property("region").equal("Northeast"),
    limit=5
)
```

**3. Hybrid** — Combines keyword (BM25) + vector search for best of both worlds
```python
collection.query.hybrid(query="water damage", alpha=0.5, limit=5)
```

**Understanding scores:**
- **Distance** (0 to 2): lower = more similar. 0 = identical meaning.
- **Certainty** (0 to 1): higher = more similar. 1 = identical meaning.
- These help you set thresholds: "only show claims with certainty > 0.7"

In insurance, this is powerful for:
- **Duplicate detection**: Find claims describing the same incident
- **Fraud investigation**: Surface suspiciously similar claims
- **Cost estimation**: Find past claims similar to a new one""",
            },
            {
                "type": "code",
                "title": "Step 1: Your First Semantic Search",
                "content": """Let's search for claims about water damage — but using different wording than what's in the database.

Click **Run**:""",
                "code": """import weaviate
from weaviate.classes.query import MetadataQuery

client = weaviate.connect_to_local()
collection = client.collections.get("InsuranceClaim")

# Search using natural language — no need for exact keywords!
result = collection.query.near_text(
    query="flooding in the basement ruined everything",
    limit=5,
    return_metadata=MetadataQuery(distance=True, certainty=True),
)

print("Query: 'flooding in the basement ruined everything'")
print("=" * 70)

for i, obj in enumerate(result.objects):
    props = obj.properties
    print(f"\\n#{i+1} [{props['claim_type']} / {props['sub_type']}]")
    print(f"   {props['description'][:120]}")
    print(f"   Distance: {obj.metadata.distance:.4f} | Certainty: {obj.metadata.certainty:.4f}")
    print(f"   Amount: ${props['amount']:,.0f} | Region: {props['region']}")

print("\\nNotice: Results match by MEANING, not exact words!")

client.close()""",
                "exercise_type": "run_code",
                "expected_output_contains": "Notice: Results match by MEANING",
            },
            {
                "type": "code",
                "title": "Step 2: Search with Filters",
                "content": """Now let's combine semantic search with structured filters. This is essential in insurance — you often need meaning-based search within constraints (region, amount range, status).

Click **Run**:""",
                "code": """import weaviate
from weaviate.classes.query import Filter, MetadataQuery

client = weaviate.connect_to_local()
collection = client.collections.get("InsuranceClaim")

# Semantic search + filter: find vehicle theft claims in a specific region
result = collection.query.near_text(
    query="car was stolen from the parking lot",
    limit=5,
    filters=Filter.by_property("region").equal("Northeast"),
    return_metadata=MetadataQuery(distance=True),
)

print("Query: 'car was stolen from the parking lot' (Northeast only)")
print("=" * 70)

for i, obj in enumerate(result.objects):
    props = obj.properties
    print(f"\\n#{i+1} [{props['claim_type']}] {props['region']}")
    print(f"   {props['description'][:120]}")
    print(f"   Distance: {obj.metadata.distance:.4f} | Amount: ${props['amount']:,.0f}")

# Now with amount filter
print("\\n\\n" + "=" * 70)
print("Same query, but only claims over $10,000:")
print("=" * 70)

result2 = collection.query.near_text(
    query="car was stolen from the parking lot",
    limit=5,
    filters=Filter.by_property("amount").greater_than(10000),
    return_metadata=MetadataQuery(distance=True),
)

for i, obj in enumerate(result2.objects):
    props = obj.properties
    print(f"\\n#{i+1} [{props['claim_type']}] ${props['amount']:,.0f}")
    print(f"   {props['description'][:100]}")

client.close()""",
                "exercise_type": "run_code",
                "expected_output_contains": "claims over",
            },
            {
                "type": "code",
                "title": "Exercise: Build 3 Insurance Search Queries",
                "content": """Build three semantic search queries for these insurance scenarios. Fill in the TODO sections:

1. **Workplace injury claims** — find claims about employees getting hurt on the job
2. **High-value property claims** — fire or storm damage claims over $50,000
3. **Suspicious slip-and-fall claims** — find liability claims that might be fraudulent

**Edit the code and click Run:**""",
                "code": """import weaviate
from weaviate.classes.query import Filter, MetadataQuery

client = weaviate.connect_to_local()
collection = client.collections.get("InsuranceClaim")

# --- Query 1: Workplace injuries ---
print("=== Query 1: Workplace Injuries ===")
# ──────────────────────────────────────────────────────
# TODO: Use collection.query.near_text() to search for workplace injury claims
# Hint: query="employee injured at work", limit=3
# Your code below ▼
# ──────────────────────────────────────────────────────
result1 = None  # Replace with your query

if result1:
    for obj in result1.objects:
        p = obj.properties
        print(f"  [{p['claim_type']}] {p['description'][:100]}")
else:
    print("  TODO: Write the near_text query above")

# --- Query 2: High-value property claims ---
print("\\n=== Query 2: High-Value Property Claims (>$50k) ===")
# ──────────────────────────────────────────────────────
# TODO: Semantic search for fire/storm damage WITH a filter for amount > 50000
# Your code below ▼
# ──────────────────────────────────────────────────────
result2 = None  # Replace with your query

if result2:
    for obj in result2.objects:
        p = obj.properties
        print(f"  [{p['claim_type']}] ${p['amount']:,.0f} — {p['description'][:80]}")
else:
    print("  TODO: Write the near_text query with amount filter")

# --- Query 3: Suspicious slip-and-fall ---
print("\\n=== Query 3: Suspicious Slip-and-Fall Claims ===")
# ──────────────────────────────────────────────────────
# TODO: Search for slip and fall / trip claims in liability
# Hint: Filter by claim_type = "Liability"
# Your code below ▼
# ──────────────────────────────────────────────────────
result3 = None  # Replace with your query

if result3:
    for obj in result3.objects:
        p = obj.properties
        print(f"  [{p['sub_type']}] {p['description'][:100]}")
else:
    print("  TODO: Write the near_text query with claim_type filter")

# Check completion
done = sum(1 for r in [result1, result2, result3] if r is not None)
if done == 3:
    print(f"\\n All {done}/3 queries working! Great job!")
elif done > 0:
    print(f"\\n {done}/3 complete — keep going!")

client.close()""",
                "exercise_type": "code_exercise",
                "validation": {
                    "type": "output_contains",
                    "expected": "3/3 queries working",
                    "hint": "For Query 1: result1 = collection.query.near_text(query='employee injured at work', limit=3, return_metadata=MetadataQuery(distance=True))",
                },
            },
        ],
    },
    {
        "id": 5,
        "title": "Capstone: Claims Similarity Engine",
        "subtitle": "Build a production-ready pipeline for duplicate detection & fraud flagging",
        "icon": "trophy",
        "estimated_time": "30 min",
        "objectives": [
            "Build an end-to-end claims similarity pipeline",
            "Use similarity scores to flag potential duplicates",
            "Combine vector search with business rules for fraud detection",
        ],
        "steps": [
            {
                "type": "concept",
                "title": "The Business Case: Claims Similarity",
                "content": """Insurance companies lose billions annually to duplicate and fraudulent claims. A claims similarity engine helps by:

1. **Duplicate Detection**: When a new claim is filed, automatically find the top-N most similar existing claims. If similarity is above a threshold, flag for review.

2. **Fraud Rings**: Fraudsters often file similar claims across different regions or time periods. Clustering similar claims can reveal patterns.

3. **Cost Estimation**: Similar past claims help adjusters estimate the likely payout for a new claim.

**Your capstone project**: Build a function that takes a new claim description and returns:
- Top 5 most similar past claims with similarity scores
- A risk assessment based on similarity patterns
- Recommended action (auto-approve, review, investigate)

This is exactly how production insurance AI systems work — vector similarity as the foundation, business rules on top.""",
            },
            {
                "type": "code",
                "title": "Step 1: Similarity Search with Scoring",
                "content": """Let's build the core similarity function. We'll use `near_text` with certainty scores to rank matches.

Click **Run** to test with a sample claim:""",
                "code": """import weaviate
from weaviate.classes.query import MetadataQuery

client = weaviate.connect_to_local()
collection = client.collections.get("InsuranceClaim")

def find_similar_claims(description, limit=5):
    \"\"\"Find the most similar claims to a given description.\"\"\"
    result = collection.query.near_text(
        query=description,
        limit=limit,
        return_metadata=MetadataQuery(distance=True, certainty=True),
    )
    matches = []
    for obj in result.objects:
        matches.append({
            "claim_id": obj.properties["claim_id"],
            "description": obj.properties["description"],
            "claim_type": obj.properties["claim_type"],
            "amount": obj.properties["amount"],
            "status": obj.properties["status"],
            "similarity": obj.metadata.certainty,  # 0-1, higher = more similar
            "distance": obj.metadata.distance,
        })
    return matches

# Test with a new claim
new_claim = "Customer's vehicle was rear-ended at a stoplight. The trunk is crushed and the rear bumper needs full replacement. No injuries reported but airbags deployed."

print("NEW CLAIM:")
print(f"  {new_claim}")
print("\\nMOST SIMILAR PAST CLAIMS:")
print("=" * 70)

matches = find_similar_claims(new_claim)
for i, m in enumerate(matches):
    print(f"\\n#{i+1} Similarity: {m['similarity']:.2%} | {m['claim_id']} [{m['claim_type']}]")
    print(f"   {m['description'][:120]}")
    print(f"   Amount: ${m['amount']:,.0f} | Status: {m['status']}")

client.close()""",
                "exercise_type": "run_code",
                "expected_output_contains": "MOST SIMILAR PAST CLAIMS",
            },
            {
                "type": "code",
                "title": "Step 2: Hybrid Search for Better Results",
                "content": """Hybrid search combines keyword matching (BM25) with vector similarity. The `alpha` parameter controls the balance:
- `alpha=0` → pure keyword search
- `alpha=0.5` → balanced
- `alpha=1` → pure vector search

This is especially useful when claims contain specific terms (policy numbers, locations) that should also match.

Click **Run**:""",
                "code": """import weaviate
from weaviate.classes.query import MetadataQuery

client = weaviate.connect_to_local()
collection = client.collections.get("InsuranceClaim")

query = "fire destroyed the kitchen and caused smoke damage throughout the house"

print(f"Query: '{query}'")
print()

# Compare pure vector vs hybrid
for alpha, label in [(1.0, "Pure Vector"), (0.5, "Hybrid (balanced)"), (0.0, "Pure Keyword")]:
    result = collection.query.hybrid(
        query=query,
        alpha=alpha,
        limit=3,
        return_metadata=MetadataQuery(score=True),
    )
    print(f"--- {label} (alpha={alpha}) ---")
    for obj in result.objects:
        p = obj.properties
        print(f"  [{p['claim_type']}] Score: {obj.metadata.score:.4f}")
        print(f"  {p['description'][:100]}")
    print()

print("Notice how hybrid search can surface results that pure vector or keyword alone might miss!")

client.close()""",
                "exercise_type": "run_code",
                "expected_output_contains": "hybrid search",
            },
            {
                "type": "code",
                "title": "Capstone Exercise: Build the Full Pipeline",
                "content": """Now build the complete claims similarity engine. Given a new claim, your pipeline should:

1. Find top 5 similar claims using semantic search
2. Calculate an average similarity score
3. Determine risk level based on similarity patterns
4. Return a structured assessment

**Fill in the TODOs and click Run:**""",
                "code": """import weaviate
from weaviate.classes.query import MetadataQuery, Filter

client = weaviate.connect_to_local()
collection = client.collections.get("InsuranceClaim")

def assess_claim(description, claim_type=None, amount=None):
    \"\"\"
    Full claims similarity pipeline.
    Returns similar claims + risk assessment.
    \"\"\"
    # Step 1: Find similar claims
    # ──────────────────────────────────────────────────────
    # TODO: Use collection.query.near_text() to find top 5 similar claims
    # If claim_type is provided, filter by it
    # Include distance and certainty in metadata
    # Your code below ▼
    # ──────────────────────────────────────────────────────
    filters = None
    if claim_type:
        filters = Filter.by_property("claim_type").equal(claim_type)

    result = None  # Replace with near_text query

    if not result:
        return None

    # Step 2: Extract matches with scores
    matches = []
    for obj in result.objects:
        matches.append({
            "claim_id": obj.properties["claim_id"],
            "description": obj.properties["description"][:100],
            "claim_type": obj.properties["claim_type"],
            "amount": obj.properties["amount"],
            "similarity": obj.metadata.certainty,
        })

    # Step 3: Calculate risk assessment
    avg_similarity = sum(m["similarity"] for m in matches) / len(matches) if matches else 0
    max_similarity = max(m["similarity"] for m in matches) if matches else 0

    # ──────────────────────────────────────────────────────
    # TODO: Determine risk level and recommendation
    # - If max_similarity > 0.95: "HIGH" risk, possible duplicate, recommend "INVESTIGATE"
    # - If max_similarity > 0.85: "MEDIUM" risk, recommend "REVIEW"
    # - If avg_similarity > 0.80: "MEDIUM" risk, many similar claims, recommend "REVIEW"
    # - Otherwise: "LOW" risk, recommend "AUTO_APPROVE"
    # Your code below ▼
    # ──────────────────────────────────────────────────────
    risk_level = "UNKNOWN"  # Replace with your logic
    recommendation = "UNKNOWN"  # Replace with your logic

    # Step 4: Estimate expected amount from similar claims
    amounts = [m["amount"] for m in matches if m["amount"]]
    estimated_amount = sum(amounts) / len(amounts) if amounts else 0

    return {
        "similar_claims": matches,
        "avg_similarity": avg_similarity,
        "max_similarity": max_similarity,
        "risk_level": risk_level,
        "recommendation": recommendation,
        "estimated_amount": estimated_amount,
    }


# --- Test the pipeline ---
test_claims = [
    {
        "description": "Policyholder reports their parked car was hit in a grocery store parking lot. Driver side door is dented and side mirror is broken. The other driver left a note with their insurance information.",
        "claim_type": "Auto",
        "amount": 3500,
    },
    {
        "description": "Major house fire started in the kitchen due to unattended cooking. Fire spread to living room and second floor. Family displaced, staying in hotel. Extensive structural damage to roof and walls.",
        "claim_type": "Property",
        "amount": 150000,
    },
    {
        "description": "Employee slipped on wet floor in warehouse and fractured their wrist. They were not wearing proper footwear. Medical treatment required including X-rays and a cast.",
        "claim_type": "Workers Comp",
        "amount": 8000,
    },
]

all_passed = True
for i, tc in enumerate(test_claims):
    print(f"\\n{'='*70}")
    print(f"TEST CLAIM {i+1}: {tc['description'][:80]}...")
    print(f"Type: {tc['claim_type']} | Claimed Amount: ${tc['amount']:,.0f}")

    result = assess_claim(tc["description"], tc["claim_type"], tc["amount"])

    if result is None:
        print("  Pipeline returned None — complete the TODO steps above!")
        all_passed = False
        continue

    print(f"\\n  RISK LEVEL: {result['risk_level']}")
    print(f"  RECOMMENDATION: {result['recommendation']}")
    print(f"  Avg Similarity: {result['avg_similarity']:.2%}")
    print(f"  Max Similarity: {result['max_similarity']:.2%}")
    print(f"  Estimated Amount: ${result['estimated_amount']:,.0f}")

    print(f"\\n  Top 3 Similar Claims:")
    for m in result['similar_claims'][:3]:
        print(f"    {m['claim_id']} ({m['similarity']:.2%}) — {m['description'][:70]}")

    if result['risk_level'] == "UNKNOWN":
        all_passed = False

if all_passed:
    print(f"\\n{'='*70}")
    print(" CAPSTONE COMPLETE! You built a working claims similarity engine!")
    print("\\nIn production, this pipeline would:")
    print("  - Run on every new claim submission")
    print("  - Flag high-risk claims for manual review")
    print("  - Provide adjusters with similar past claims for reference")
    print("  - Feed into a broader fraud detection system")
else:
    print(f"\\n{'='*70}")
    print("Complete the TODO sections to finish the capstone!")

client.close()""",
                "exercise_type": "code_exercise",
                "validation": {
                    "type": "output_contains",
                    "expected": "CAPSTONE COMPLETE",
                    "hint": "For the near_text query: result = collection.query.near_text(query=description, limit=5, filters=filters, return_metadata=MetadataQuery(distance=True, certainty=True)). For risk: use if/elif based on max_similarity and avg_similarity thresholds.",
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
            "objectives": m["objectives"],
            "step_count": len(m["steps"]),
        }
        for m in MODULES
    ]


def get_module(module_id: int):
    for m in MODULES:
        if m["id"] == module_id:
            return m
    return None
