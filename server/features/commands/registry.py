"""Built-in slash command registry.

Each command is a prompt template that gets sent to Claude via the existing
chat pipeline.  Commands are inspired by github.com/wshobson/commands.
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Command:
    name: str
    category: str          # "tools" or "workflows"
    subcategory: str       # e.g. "debugging", "architecture", …
    description: str       # one-liner shown in palette
    prompt_template: str   # may contain $ARGUMENTS placeholder
    has_arguments: bool = True
    icon: str = ""         # optional emoji/icon hint for frontend


# ---------------------------------------------------------------------------
# TOOLS
# ---------------------------------------------------------------------------

_TOOLS: list[Command] = [
    # — AI/ML —
    Command(
        name="ai-assistant",
        category="tools",
        subcategory="ai-ml",
        description="Design and build a production-ready AI assistant",
        icon="🤖",
        prompt_template=(
            "You are an expert AI assistant developer. Design and implement a production-ready "
            "AI assistant for the following requirements:\n\n$ARGUMENTS\n\n"
            "Cover: architecture design, NLU/NLP pipeline, dialogue management, context handling, "
            "error recovery, and deployment considerations."
        ),
    ),
    Command(
        name="ai-review",
        category="tools",
        subcategory="ai-ml",
        description="Review AI/ML code for best practices",
        icon="🔬",
        prompt_template=(
            "Perform a specialized AI/ML code review on the following:\n\n$ARGUMENTS\n\n"
            "Examine: model code quality, AI best practices, data handling, model management, "
            "LLM-specific considerations, and vector database optimization. "
            "Provide actionable feedback with severity levels."
        ),
    ),
    Command(
        name="prompt-optimize",
        category="tools",
        subcategory="ai-ml",
        description="Optimize prompts for better AI performance",
        icon="✨",
        prompt_template=(
            "Optimize the following prompt or prompt strategy for improved AI performance:\n\n"
            "$ARGUMENTS\n\n"
            "Apply prompt engineering techniques: context optimization, token efficiency, "
            "output formatting, chain-of-thought structuring, and testing methodology."
        ),
    ),

    # — Architecture —
    Command(
        name="code-explain",
        category="tools",
        subcategory="architecture",
        description="Explain complex code with diagrams and breakdowns",
        icon="📖",
        prompt_template=(
            "Explain the following code clearly for developers of all skill levels:\n\n"
            "$ARGUMENTS\n\n"
            "Provide: a clear narrative, visual diagrams (mermaid/ascii), step-by-step breakdown, "
            "key concepts, and potential gotchas."
        ),
    ),
    Command(
        name="code-migrate",
        category="tools",
        subcategory="architecture",
        description="Plan and execute code migration between frameworks",
        icon="🔄",
        prompt_template=(
            "Assist with migrating the following codebase/component:\n\n$ARGUMENTS\n\n"
            "Provide a comprehensive migration plan including: dependency mapping, breaking changes, "
            "automated migration scripts, testing strategy, and rollback procedures."
        ),
    ),
    Command(
        name="refactor-clean",
        category="tools",
        subcategory="architecture",
        description="Refactor code using clean code and SOLID principles",
        icon="🧹",
        prompt_template=(
            "Refactor the following code using clean code principles and SOLID design patterns:\n\n"
            "$ARGUMENTS\n\n"
            "Provide prioritized improvements with: before/after examples, rationale for each change, "
            "impact assessment, and suggested implementation order."
        ),
    ),
    Command(
        name="tech-debt",
        category="tools",
        subcategory="architecture",
        description="Analyze and prioritize technical debt",
        icon="📊",
        prompt_template=(
            "Analyze technical debt in the following codebase/area:\n\n$ARGUMENTS\n\n"
            "Identify, quantify, and prioritize issues that slow development. "
            "Provide an actionable remediation plan with effort estimates and business impact."
        ),
    ),

    # — Debugging —
    Command(
        name="smart-debug",
        category="tools",
        subcategory="debugging",
        description="Debug complex issues with multi-agent analysis",
        icon="🔍",
        prompt_template=(
            "Debug the following complex issue using systematic analysis:\n\n$ARGUMENTS\n\n"
            "Provide: root cause analysis, reproduction steps, multiple fix approaches ranked by "
            "risk/effort, and prevention recommendations."
        ),
    ),
    Command(
        name="debug-trace",
        category="tools",
        subcategory="debugging",
        description="Set up debugging and tracing infrastructure",
        icon="🔎",
        prompt_template=(
            "Configure comprehensive debugging and tracing for:\n\n$ARGUMENTS\n\n"
            "Cover: remote debugging setup, distributed tracing, performance profiling, "
            "structured logging, and observability best practices."
        ),
    ),
    Command(
        name="error-analysis",
        category="tools",
        subcategory="debugging",
        description="Analyze error patterns and implement fixes",
        icon="❌",
        prompt_template=(
            "Perform comprehensive error analysis on:\n\n$ARGUMENTS\n\n"
            "Examine error patterns, implement debugging strategies, and improve "
            "logging, monitoring, and error handling."
        ),
    ),
    Command(
        name="error-trace",
        category="tools",
        subcategory="debugging",
        description="Implement error tracking and monitoring",
        icon="📡",
        prompt_template=(
            "Implement comprehensive error tracking and monitoring for:\n\n$ARGUMENTS\n\n"
            "Cover: real-time error detection, structured logging, intelligent alerting, "
            "and integration with tools like Sentry."
        ),
    ),
    Command(
        name="issue",
        category="tools",
        subcategory="debugging",
        description="Analyze and fix a GitHub issue",
        icon="🎫",
        prompt_template=(
            "Analyze and fix the following GitHub issue:\n\n$ARGUMENTS\n\n"
            "Use a four-phase workflow: Plan (understand the issue), Create (implement fix), "
            "Test (verify the fix), Deploy (prepare for merge)."
        ),
    ),

    # — Testing —
    Command(
        name="test-harness",
        category="tools",
        subcategory="testing",
        description="Generate a comprehensive testing framework",
        icon="🧪",
        prompt_template=(
            "Generate a comprehensive testing framework for:\n\n$ARGUMENTS\n\n"
            "Cover: unit tests, integration tests, e2e tests, performance tests, "
            "and CI/CD integration with proper mocking and fixtures."
        ),
    ),
    Command(
        name="tdd-red",
        category="tools",
        subcategory="testing",
        description="TDD Red phase — write failing tests first",
        icon="🔴",
        prompt_template=(
            "Following TDD red phase principles, generate comprehensive failing tests for:\n\n"
            "$ARGUMENTS\n\n"
            "Define clear expected behaviors from requirements. Tests should fail initially "
            "and serve as a specification for the implementation."
        ),
    ),
    Command(
        name="tdd-green",
        category="tools",
        subcategory="testing",
        description="TDD Green phase — make failing tests pass",
        icon="🟢",
        prompt_template=(
            "Following TDD green phase, implement minimal code to make failing tests pass for:\n\n"
            "$ARGUMENTS\n\n"
            "Focus on simplicity — avoid over-engineering. Write just enough code to turn red tests green."
        ),
    ),
    Command(
        name="tdd-refactor",
        category="tools",
        subcategory="testing",
        description="TDD Refactor phase — improve code under test coverage",
        icon="🔵",
        prompt_template=(
            "Following TDD refactor phase, improve code while maintaining passing tests for:\n\n"
            "$ARGUMENTS\n\n"
            "Apply design patterns, reduce duplication, and improve readability "
            "while keeping all tests green."
        ),
    ),
    Command(
        name="api-mock",
        category="tools",
        subcategory="testing",
        description="Create mock API services for testing",
        icon="🎭",
        prompt_template=(
            "Create comprehensive mock API services for:\n\n$ARGUMENTS\n\n"
            "Simulate real API behavior for development and testing. "
            "Include realistic response data, error scenarios, and latency simulation."
        ),
    ),
    Command(
        name="api-scaffold",
        category="tools",
        subcategory="testing",
        description="Scaffold a full API with tests and deployment",
        icon="🏗️",
        prompt_template=(
            "Generate a full API scaffold for:\n\n$ARGUMENTS\n\n"
            "Include: framework selection, implementation templates, testing suite, "
            "CI/CD configuration, and deployment setup."
        ),
    ),

    # — Security —
    Command(
        name="security-scan",
        category="tools",
        subcategory="security",
        description="Scan for vulnerabilities and OWASP Top 10 risks",
        icon="🛡️",
        prompt_template=(
            "Perform application security scanning on:\n\n$ARGUMENTS\n\n"
            "Identify OWASP Top 10 vulnerabilities, assess risk levels, "
            "and provide remediation guidance with automated fixes where possible."
        ),
    ),
    Command(
        name="compliance-check",
        category="tools",
        subcategory="security",
        description="Audit regulatory compliance (GDPR, HIPAA, SOC2)",
        icon="📜",
        prompt_template=(
            "Perform a comprehensive regulatory compliance audit on:\n\n$ARGUMENTS\n\n"
            "Check against GDPR, HIPAA, SOC2, and PCI-DSS standards. "
            "Provide guidance for implementing required controls."
        ),
    ),
    Command(
        name="accessibility-audit",
        category="tools",
        subcategory="security",
        description="Audit WCAG compliance and accessibility",
        icon="♿",
        prompt_template=(
            "Conduct a WCAG compliance and accessibility audit on:\n\n$ARGUMENTS\n\n"
            "Test: color contrast, keyboard navigation, screen reader compatibility, "
            "ARIA attributes, and provide remediation strategies."
        ),
    ),

    # — DevOps —
    Command(
        name="deploy-checklist",
        category="tools",
        subcategory="devops",
        description="Generate deployment checklists and configuration",
        icon="🚀",
        prompt_template=(
            "Generate deployment configuration and checklists for:\n\n$ARGUMENTS\n\n"
            "Cover: pre-deployment verification, infrastructure setup, CI/CD pipelines, "
            "database procedures, monitoring, and rollback plans."
        ),
    ),
    Command(
        name="docker-optimize",
        category="tools",
        subcategory="devops",
        description="Optimize Docker images for production",
        icon="🐳",
        prompt_template=(
            "Optimize Docker configuration for production:\n\n$ARGUMENTS\n\n"
            "Improve: image size, security, multi-stage builds, caching, "
            "and provide framework-specific optimizations."
        ),
    ),
    Command(
        name="k8s-manifest",
        category="tools",
        subcategory="devops",
        description="Generate Kubernetes manifests and Helm charts",
        icon="☸️",
        prompt_template=(
            "Generate production-ready Kubernetes manifests for:\n\n$ARGUMENTS\n\n"
            "Include: deployments, services, ingress, config maps, secrets, "
            "Helm charts, and GitOps-ready configurations."
        ),
    ),
    Command(
        name="monitor-setup",
        category="tools",
        subcategory="devops",
        description="Set up monitoring and observability infrastructure",
        icon="📈",
        prompt_template=(
            "Establish comprehensive monitoring and observability for:\n\n$ARGUMENTS\n\n"
            "Set up: Prometheus metrics, OpenTelemetry tracing, log aggregation, "
            "Grafana dashboards, and alerting rules."
        ),
    ),
    Command(
        name="slo-implement",
        category="tools",
        subcategory="devops",
        description="Define SLOs, SLIs, and error budgets",
        icon="🎯",
        prompt_template=(
            "Establish Service Level Objectives for:\n\n$ARGUMENTS\n\n"
            "Design meaningful SLIs, set appropriate SLO targets, "
            "create monitoring systems, and balance reliability with feature velocity."
        ),
    ),

    # — Data/Database —
    Command(
        name="data-pipeline",
        category="tools",
        subcategory="data",
        description="Design scalable data pipelines",
        icon="🔗",
        prompt_template=(
            "Design and implement a scalable data pipeline for:\n\n$ARGUMENTS\n\n"
            "Cover: data ingestion, transformation, orchestration, storage, "
            "streaming, quality assurance, and optimization."
        ),
    ),
    Command(
        name="data-validation",
        category="tools",
        subcategory="data",
        description="Create data validation and quality systems",
        icon="✅",
        prompt_template=(
            "Create a comprehensive data validation system for:\n\n$ARGUMENTS\n\n"
            "Include: schema validation, data quality checks, profiling, "
            "error handling, and reporting mechanisms."
        ),
    ),
    Command(
        name="db-migrate",
        category="tools",
        subcategory="data",
        description="Plan zero-downtime database migrations",
        icon="🗄️",
        prompt_template=(
            "Plan a database migration strategy for:\n\n$ARGUMENTS\n\n"
            "Ensure zero-downtime deployment with: rollback strategies, "
            "validation checks, performance optimization, and data integrity verification."
        ),
    ),

    # — Dependencies —
    Command(
        name="deps-audit",
        category="tools",
        subcategory="dependencies",
        description="Audit dependencies for vulnerabilities",
        icon="🔐",
        prompt_template=(
            "Perform comprehensive dependency security analysis on:\n\n$ARGUMENTS\n\n"
            "Scan for: vulnerabilities, license compliance issues, outdated packages, "
            "and provide actionable remediation strategies."
        ),
    ),
    Command(
        name="deps-upgrade",
        category="tools",
        subcategory="dependencies",
        description="Safely upgrade project dependencies",
        icon="⬆️",
        prompt_template=(
            "Upgrade dependencies safely for:\n\n$ARGUMENTS\n\n"
            "Analyze: breaking changes, create incremental upgrade plan, "
            "and set up automated testing strategies for verification."
        ),
    ),
    Command(
        name="config-validate",
        category="tools",
        subcategory="dependencies",
        description="Validate application configuration",
        icon="⚙️",
        prompt_template=(
            "Validate and secure application configuration for:\n\n$ARGUMENTS\n\n"
            "Check: validation schemas, consistency across environments, "
            "secrets handling, and configuration best practices."
        ),
    ),

    # — Documentation —
    Command(
        name="doc-generate",
        category="tools",
        subcategory="documentation",
        description="Generate comprehensive API and code documentation",
        icon="📝",
        prompt_template=(
            "Generate comprehensive documentation for:\n\n$ARGUMENTS\n\n"
            "Include: API documentation, architecture diagrams, user guides, "
            "and technical references synchronized with the codebase."
        ),
    ),
    Command(
        name="pr-enhance",
        category="tools",
        subcategory="documentation",
        description="Create high-quality pull request descriptions",
        icon="📋",
        prompt_template=(
            "Create a high-quality pull request for:\n\n$ARGUMENTS\n\n"
            "Generate: comprehensive description, review checklist, "
            "change impact analysis, and testing notes."
        ),
    ),
    Command(
        name="standup-notes",
        category="tools",
        subcategory="documentation",
        description="Generate daily standup notes from recent work",
        icon="📰",
        has_arguments=False,
        prompt_template=(
            "Generate daily standup notes by reviewing my recent work. "
            "Check git log, recent file changes, and any task tracking context. "
            "Format as: Yesterday, Today, Blockers."
        ),
    ),

    # — Agent Collaboration —
    Command(
        name="multi-agent-review",
        category="tools",
        subcategory="agents",
        description="Multi-perspective code review (security, architecture, perf)",
        icon="👥",
        prompt_template=(
            "Perform a multi-perspective code review on:\n\n$ARGUMENTS\n\n"
            "Review from these perspectives: security, architecture, performance, "
            "and testing. Consolidate findings with severity ratings."
        ),
    ),
    Command(
        name="multi-agent-optimize",
        category="tools",
        subcategory="agents",
        description="Optimize performance across database, app, and frontend",
        icon="⚡",
        prompt_template=(
            "Optimize application performance holistically for:\n\n$ARGUMENTS\n\n"
            "Analyze and improve across: database queries, application logic, "
            "and frontend rendering. Coordinate improvements across layers."
        ),
    ),

    # — Operations —
    Command(
        name="cost-optimize",
        category="tools",
        subcategory="operations",
        description="Analyze and reduce cloud infrastructure costs",
        icon="💰",
        prompt_template=(
            "Analyze cloud infrastructure spending for:\n\n$ARGUMENTS\n\n"
            "Identify savings opportunities across compute, storage, and networking "
            "while maintaining performance and reliability."
        ),
    ),
    Command(
        name="onboard",
        category="tools",
        subcategory="operations",
        description="Onboard to a new project by exploring the codebase",
        icon="🗺️",
        prompt_template=(
            "Onboard to this project by thoroughly exploring the codebase.\n\n$ARGUMENTS\n\n"
            "Explore: directory structure, key modules, architecture patterns, "
            "dependencies, build system, and document findings."
        ),
    ),
    Command(
        name="context-save",
        category="tools",
        subcategory="operations",
        description="Save current project context for later sessions",
        icon="💾",
        has_arguments=False,
        prompt_template=(
            "Capture and preserve the current project state including: "
            "architecture decisions, active patterns, coordination history, "
            "and key context. Save to a structured format for future session continuity."
        ),
    ),
    Command(
        name="context-restore",
        category="tools",
        subcategory="operations",
        description="Restore previously saved project context",
        icon="📂",
        has_arguments=False,
        prompt_template=(
            "Restore previously saved project context. Load and apply comprehensive "
            "project knowledge from any saved context files for session continuity."
        ),
    ),
    Command(
        name="langchain-agent",
        category="tools",
        subcategory="ai-ml",
        description="Build a LangChain/LangGraph agent system",
        icon="🦜",
        prompt_template=(
            "Generate a complete, production-ready LangChain/LangGraph agent system for:\n\n"
            "$ARGUMENTS\n\n"
            "Include: agent architecture, tool implementation, memory management, "
            "and RAG integration."
        ),
    ),
]

# ---------------------------------------------------------------------------
# WORKFLOWS
# ---------------------------------------------------------------------------

_WORKFLOWS: list[Command] = [
    # — Core Development —
    Command(
        name="feature-development",
        category="workflows",
        subcategory="development",
        description="Orchestrate full feature development with specialized agents",
        icon="🏭",
        prompt_template=(
            "Orchestrate feature development for:\n\n$ARGUMENTS\n\n"
            "Coordinate specialized phases: backend architecture, frontend development, "
            "test automation, and deployment engineering. "
            "Ensure each phase completes before the next begins."
        ),
    ),
    Command(
        name="full-review",
        category="workflows",
        subcategory="development",
        description="Multi-perspective code review (quality, security, arch, perf)",
        icon="🔍",
        prompt_template=(
            "Orchestrate a comprehensive multi-perspective code review for:\n\n$ARGUMENTS\n\n"
            "Deploy specialized review perspectives: code quality, security, architecture, "
            "performance, and testing. Synthesize all findings into a prioritized report."
        ),
    ),
    Command(
        name="smart-fix",
        category="workflows",
        subcategory="development",
        description="Intelligently route issues to the right fix strategy",
        icon="🧠",
        prompt_template=(
            "Intelligently analyze and fix the following issue:\n\n$ARGUMENTS\n\n"
            "Automatically determine the problem domain (deployment, code, database, performance, legacy) "
            "and apply the appropriate fix strategy."
        ),
    ),
    Command(
        name="tdd-cycle",
        category="workflows",
        subcategory="development",
        description="Execute full TDD red-green-refactor cycle",
        icon="🔄",
        prompt_template=(
            "Execute a comprehensive TDD workflow for:\n\n$ARGUMENTS\n\n"
            "Follow strict red-green-refactor discipline across 6 phases: "
            "test specification, RED (failing tests), GREEN (make pass), REFACTOR, "
            "integration tests, and continuous improvement."
        ),
    ),

    # — Process Automation —
    Command(
        name="git-workflow",
        category="workflows",
        subcategory="automation",
        description="Orchestrate complete Git workflow with review and PR",
        icon="🌿",
        prompt_template=(
            "Orchestrate a complete Git workflow for:\n\n$ARGUMENTS\n\n"
            "Review code changes, validate tests, verify deployment readiness, "
            "then create commits and pull requests following best practices."
        ),
    ),
    Command(
        name="improve-agent",
        category="workflows",
        subcategory="automation",
        description="Improve an existing AI agent's performance",
        icon="🔧",
        prompt_template=(
            "Improve the following AI agent:\n\n$ARGUMENTS\n\n"
            "Analyze recent performance, identify failure patterns, "
            "update the agent's prompt with new examples and instructions, then test."
        ),
    ),
    Command(
        name="legacy-modernize",
        category="workflows",
        subcategory="automation",
        description="Modernize legacy code through coordinated analysis",
        icon="🏚️",
        prompt_template=(
            "Modernize the following legacy code:\n\n$ARGUMENTS\n\n"
            "Coordinate: analysis, testing, review, security auditing, "
            "and phased implementation to bring the code up to modern standards."
        ),
    ),
    Command(
        name="multi-platform",
        category="workflows",
        subcategory="automation",
        description="Build a feature across web, mobile, and API",
        icon="📱",
        prompt_template=(
            "Build the following feature across multiple platforms:\n\n$ARGUMENTS\n\n"
            "Run parallel implementations for web, mobile, and API "
            "while maintaining consistency and shared business logic."
        ),
    ),
    Command(
        name="workflow-automate",
        category="workflows",
        subcategory="automation",
        description="Design CI/CD and automation pipelines",
        icon="⚙️",
        prompt_template=(
            "Design and implement automation for:\n\n$ARGUMENTS\n\n"
            "Create: CI/CD pipelines, GitHub Actions, automated testing, "
            "and deployment workflows to reduce manual work."
        ),
    ),

    # — Advanced Orchestration —
    Command(
        name="full-stack-feature",
        category="workflows",
        subcategory="orchestration",
        description="Build a feature across the full stack",
        icon="🏗️",
        prompt_template=(
            "Orchestrate full-stack feature implementation for:\n\n$ARGUMENTS\n\n"
            "Coordinate across: backend, frontend, mobile, and API development "
            "with architectural design, QA, and deployment phases."
        ),
    ),
    Command(
        name="security-hardening",
        category="workflows",
        subcategory="orchestration",
        description="Comprehensive security hardening across the stack",
        icon="🔒",
        prompt_template=(
            "Implement comprehensive security hardening for:\n\n$ARGUMENTS\n\n"
            "Address: vulnerability assessment, secure architecture patterns, "
            "authentication/authorization, input validation, and security controls."
        ),
    ),
    Command(
        name="data-driven-feature",
        category="workflows",
        subcategory="orchestration",
        description="Build data-driven features with analytics and ML",
        icon="📊",
        prompt_template=(
            "Build a data-driven feature for:\n\n$ARGUMENTS\n\n"
            "Coordinate: data pipelines, analytics, and ML components "
            "across five phases from analysis to production deployment."
        ),
    ),
    Command(
        name="performance-optimization",
        category="workflows",
        subcategory="orchestration",
        description="Optimize performance across the entire stack",
        icon="🚀",
        prompt_template=(
            "Identify and resolve performance bottlenecks for:\n\n$ARGUMENTS\n\n"
            "Optimize across: CPU, memory, I/O, database, APIs, "
            "frontend, mobile, and infrastructure layers."
        ),
    ),
    Command(
        name="incident-response",
        category="workflows",
        subcategory="orchestration",
        description="Handle production incidents from detection to prevention",
        icon="🚨",
        prompt_template=(
            "Handle the following production incident:\n\n$ARGUMENTS\n\n"
            "Guide through: assessment, root cause analysis, fix implementation, "
            "and post-incident prevention measures."
        ),
    ),
    Command(
        name="ml-pipeline",
        category="workflows",
        subcategory="orchestration",
        description="Design and implement an ML pipeline end-to-end",
        icon="🧬",
        prompt_template=(
            "Design and implement a comprehensive ML pipeline for:\n\n$ARGUMENTS\n\n"
            "Cover: data ingestion, feature engineering, model training, "
            "evaluation, deployment, monitoring, and reproducibility."
        ),
    ),
]

# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

ALL_COMMANDS: list[Command] = _TOOLS + _WORKFLOWS

_BY_NAME: dict[str, Command] = {c.name: c for c in ALL_COMMANDS}

SUBCATEGORIES: dict[str, str] = {
    "ai-ml": "AI / ML",
    "architecture": "Architecture",
    "debugging": "Debugging",
    "testing": "Testing",
    "security": "Security",
    "devops": "DevOps",
    "data": "Data / Database",
    "dependencies": "Dependencies",
    "documentation": "Documentation",
    "agents": "Agent Collaboration",
    "operations": "Operations",
    "development": "Core Development",
    "automation": "Process Automation",
    "orchestration": "Advanced Orchestration",
}


def get_command(name: str) -> Command | None:
    return _BY_NAME.get(name)


def search_commands(query: str) -> list[Command]:
    """Simple substring search across name + description."""
    q = query.lower()
    return [
        c for c in ALL_COMMANDS
        if q in c.name.lower() or q in c.description.lower() or q in c.subcategory.lower()
    ]


def list_commands(
    category: str | None = None,
    subcategory: str | None = None,
) -> list[Command]:
    result = ALL_COMMANDS
    if category:
        result = [c for c in result if c.category == category]
    if subcategory:
        result = [c for c in result if c.subcategory == subcategory]
    return result
