"""Course registry — catalog metadata and dynamic module loading."""

import importlib

COURSES = [
    {
        "id": "vector-databases",
        "title": "Vector Databases",
        "subtitle": "Semantic search, embeddings & similarity pipelines",
        "icon": "🔮",
        "module_count": 5,
        "estimated_time": "~2 hours",
        "level": "Beginner",
        "tags": ["Weaviate", "Embeddings", "Python"],
        "description": "Build semantic search systems that understand meaning, not just keywords. Hands-on with Weaviate, embeddings, and real insurance claims data.",
        "requires_weaviate": True,
        "module_file": "lab_modules",
    },
    {
        "id": "claude-api",
        "title": "Claude API & Prompt Engineering",
        "subtitle": "Build AI-powered applications with Claude",
        "icon": "🤖",
        "module_count": 5,
        "estimated_time": "~2 hours",
        "level": "Beginner",
        "tags": ["Claude", "Anthropic", "Python"],
        "description": "Master the Claude API from first API call to building an AI agent. Learn prompt engineering, structured output, and tool use through hands-on exercises.",
        "requires_weaviate": False,
        "module_file": "course_claude_api",
    },
    {
        "id": "mcp-protocol",
        "title": "Model Context Protocol (MCP)",
        "subtitle": "Connect AI models to real-world tools & data",
        "icon": "🔌",
        "module_count": 4,
        "estimated_time": "~1.5 hours",
        "level": "Intermediate",
        "tags": ["MCP", "Tools", "Python"],
        "description": "Learn the open protocol that lets AI assistants connect to any data source or tool. Build MCP servers and clients from scratch.",
        "requires_weaviate": False,
        "module_file": "course_mcp_protocol",
    },
    {
        "id": "langfuse",
        "title": "Langfuse",
        "subtitle": "AI observability, tracing & evaluation",
        "icon": "📊",
        "module_count": 4,
        "estimated_time": "~1.5 hours",
        "level": "Beginner",
        "tags": ["Langfuse", "Observability", "Python"],
        "description": "Monitor, trace, and evaluate your LLM applications. Learn to track costs, debug chains, version prompts, and build evaluation datasets.",
        "requires_weaviate": False,
        "module_file": "course_langfuse",
    },
    {
        "id": "langchain",
        "title": "LangChain",
        "subtitle": "Chains, agents & tools for LLM apps",
        "icon": "🔗",
        "module_count": 4,
        "estimated_time": "~2 hours",
        "level": "Beginner",
        "tags": ["LangChain", "Agents", "Python"],
        "description": "Build LLM-powered applications with composable chains, autonomous agents, custom tools, and conversation memory.",
        "requires_weaviate": False,
        "module_file": "course_langchain",
    },
    {
        "id": "applied-ai",
        "title": "Applied AI Engineering",
        "subtitle": "Solve real problems combining RAG, agents & MCP",
        "icon": "⚡",
        "module_count": 4,
        "estimated_time": "~3 hours",
        "level": "Advanced",
        "tags": ["RAG", "Agents", "MCP", "Claude"],
        "description": "Tackle advanced, real-world AI engineering challenges. Build RAG pipelines, multi-agent systems, fraud detection, and AI-powered APIs.",
        "requires_weaviate": False,
        "module_file": "course_applied_ai",
    },
    {
        "id": "ai-evaluation",
        "title": "AI Evaluation & Quality",
        "subtitle": "LLM-as-judge, regression testing & monitoring",
        "icon": "🎯",
        "module_count": 4,
        "estimated_time": "~2 hours",
        "level": "Advanced",
        "tags": ["Langfuse", "Claude", "Evaluation"],
        "description": "Build systematic evaluation pipelines — LLM-as-judge scoring, golden datasets, prompt regression testing, and production monitoring.",
        "requires_weaviate": False,
        "module_file": "course_ai_evaluation",
    },
    {
        "id": "intelligent-docs",
        "title": "Intelligent Document Processing",
        "subtitle": "Classify, extract & search documents with AI",
        "icon": "📄",
        "module_count": 4,
        "estimated_time": "~2 hours",
        "level": "Advanced",
        "tags": ["LangChain", "Claude", "Vector DB"],
        "description": "Build end-to-end document processing pipelines — classification, entity extraction, semantic search, and automated routing.",
        "requires_weaviate": False,
        "module_file": "course_intelligent_automation",
    },
    {
        "id": "autonomous-agents",
        "title": "Autonomous AI Agents",
        "subtitle": "Multi-agent systems, MCP & production patterns",
        "icon": "🧠",
        "module_count": 4,
        "estimated_time": "~2 hours",
        "level": "Advanced",
        "tags": ["LangChain", "MCP", "Agents"],
        "description": "Build sophisticated agent systems — ReAct loops, multi-agent pipelines, MCP tool integration, and production guardrails.",
        "requires_weaviate": False,
        "module_file": "course_autonomous_agents",
    },
]


def get_all_courses():
    return [{k: v for k, v in c.items() if k != "module_file"} for c in COURSES]


def get_course(course_id: str):
    for c in COURSES:
        if c["id"] == course_id:
            return c
    return None


def get_course_modules(course_id: str):
    course = get_course(course_id)
    if not course:
        return None
    mod = importlib.import_module(course["module_file"])
    return mod.get_all_modules()


def get_course_module(course_id: str, module_id: int):
    course = get_course(course_id)
    if not course:
        return None
    mod = importlib.import_module(course["module_file"])
    return mod.get_module(module_id)
