"""
Curated portfolio project examples for RAG-based personalization.

Similar to resume_examples.py, this database provides high-quality project examples
across different roles, technologies, experience levels, and industries.
These examples are retrieved and injected into LLM prompts to guide project suggestions.
"""

from typing import List, TypedDict


class ProjectExample(TypedDict):
    title: str
    description: str
    role: str  # software_engineer, product_manager, data_scientist, designer, etc.
    experience_level: str  # junior, intermediate, senior, staff
    technologies: List[str]
    difficulty: str
    outcome: str
    why_market_relevant: str
    region_focus: str  # global, africa, mena, europe, asia, americas


# ============================================================================
# SOFTWARE ENGINEER PROJECTS
# ============================================================================

SOFTWARE_ENGINEER_PROJECTS: List[ProjectExample] = [
    # Junior Level
    {
        "title": "Task Management API with Real-time Updates",
        "description": "Build a RESTful API for task management with WebSocket support for real-time collaboration. Include user authentication, task assignment, and notification system.",
        "role": "software_engineer",
        "experience_level": "junior",
        "technologies": ["Node.js", "Express", "PostgreSQL", "Socket.io", "JWT", "Docker"],
        "difficulty": "intermediate",
        "outcome": "Demonstrates API design, real-time communication, and full CRUD operations with 95%+ test coverage.",
        "why_market_relevant": "Real-time collaboration features are essential for modern SaaS products. Showcases foundational backend skills companies seek in junior engineers.",
        "region_focus": "global",
    },
    {
        "title": "E-Commerce Platform with Mobile Money Integration",
        "description": "Create a full-stack e-commerce platform optimized for low bandwidth with M-Pesa and MTN Mobile Money payment integration. Include inventory management and SMS notifications.",
        "role": "software_engineer",
        "experience_level": "junior",
        "technologies": ["React", "Node.js", "MongoDB", "Stripe", "M-Pesa API", "Twilio"],
        "difficulty": "intermediate",
        "outcome": "Shows understanding of emerging market constraints, payment system integration, and mobile-first design achieving <2s load time on 3G.",
        "why_market_relevant": "Mobile money adoption is exploding across Africa. Companies need engineers who understand local payment infrastructure and connectivity challenges.",
        "region_focus": "africa",
    },
    
    # Intermediate Level
    {
        "title": "Microservices Architecture with Service Mesh",
        "description": "Design and implement a microservices architecture using Docker, Kubernetes, and Istio service mesh. Include distributed tracing, circuit breakers, and auto-scaling policies.",
        "role": "software_engineer",
        "experience_level": "intermediate",
        "technologies": ["Go", "Docker", "Kubernetes", "Istio", "Prometheus", "Grafana", "gRPC"],
        "difficulty": "advanced",
        "outcome": "Demonstrates cloud-native architecture, observability, and scaling from 100 to 10K+ concurrent users with 99.9% uptime.",
        "why_market_relevant": "Companies are migrating to microservices for scalability. Service mesh expertise is highly sought after as infrastructure complexity grows.",
        "region_focus": "global",
    },
    {
        "title": "AI-Powered Code Review Assistant",
        "description": "Build a GitHub/GitLab bot that analyzes pull requests using LLMs, flags security vulnerabilities, suggests optimizations, and checks code style compliance. Include learning from team feedback.",
        "role": "software_engineer",
        "experience_level": "intermediate",
        "technologies": ["Python", "FastAPI", "LangChain", "OpenAI API", "PostgreSQL", "Redis", "GitHub API"],
        "difficulty": "advanced",
        "outcome": "Shows AI integration skills, webhook handling, and measurable impact: 40% reduction in review time, 65% decrease in bugs reaching production.",
        "why_market_relevant": "AI-assisted development tools are the fastest-growing segment in 2025. Companies prioritize engineers who can integrate LLMs into workflows.",
        "region_focus": "global",
    },
    {
        "title": "Distributed Cache Layer for High-Traffic APIs",
        "description": "Implement a multi-tier caching strategy using Redis Cluster and CDN integration to optimize API response times. Include cache invalidation strategies and monitoring dashboards.",
        "role": "software_engineer",
        "experience_level": "intermediate",
        "technologies": ["Redis", "Nginx", "CloudFlare", "Python", "Prometheus", "Grafana"],
        "difficulty": "advanced",
        "outcome": "Achieves 90% cache hit rate, reduces database load by 85%, and decreases API latency from 800ms to 45ms under 50K req/min load.",
        "why_market_relevant": "Performance optimization is critical as applications scale. Shows understanding of distributed systems and cost optimization.",
        "region_focus": "global",
    },
    
    # Senior Level
    {
        "title": "Multi-Region Disaster Recovery System",
        "description": "Architect a multi-region active-active deployment with automated failover, data replication, and zero-downtime database migrations. Include comprehensive observability and cost analysis.",
        "role": "software_engineer",
        "experience_level": "senior",
        "technologies": ["AWS", "Terraform", "PostgreSQL", "Consul", "DataDog", "GitHub Actions"],
        "difficulty": "expert",
        "outcome": "Demonstrates system design at scale: 99.99% uptime, <30s failover time, and 40% infrastructure cost reduction through intelligent region routing.",
        "why_market_relevant": "Global companies require engineers who can architect resilient, cost-effective infrastructure across regions while meeting compliance requirements.",
        "region_focus": "global",
    },
    {
        "title": "Platform Observability Suite with AI Anomaly Detection",
        "description": "Build comprehensive observability platform that ingests distributed tracing, logs, and metrics. Use ML models to detect anomalies, predict incidents, and auto-generate runbooks.",
        "role": "software_engineer",
        "experience_level": "senior",
        "technologies": ["OpenTelemetry", "ClickHouse", "TimescaleDB", "Python", "scikit-learn", "React", "FastAPI"],
        "difficulty": "expert",
        "outcome": "Reduces MTTR by 70%, predicts 85% of incidents before customer impact, and saves 20 hours/week in manual debugging across engineering teams.",
        "why_market_relevant": "AI-assisted operations are becoming mandatory for platform teams. Shows leadership in SRE practices and measurable business impact.",
        "region_focus": "global",
    },
]


# ============================================================================
# PRODUCT MANAGER PROJECTS
# ============================================================================

PRODUCT_MANAGER_PROJECTS: List[ProjectExample] = [
    {
        "title": "0-to-1 Product Discovery for Underbanked Segment",
        "description": "Conduct user research, competitive analysis, and build MVP for fintech product targeting underbanked customers. Include prototype, usability tests, and go-to-market strategy.",
        "role": "product_manager",
        "experience_level": "intermediate",
        "technologies": ["Figma", "Notion", "Mixpanel", "UserTesting", "Airtable"],
        "difficulty": "intermediate",
        "outcome": "Validates product-market fit with 65% conversion from prototype to waitlist (450 signups), identifies 3 core pain points, and builds case for $500K seed funding.",
        "why_market_relevant": "Financial inclusion is a massive opportunity across emerging markets. Shows end-to-end product thinking from research to funding pitch.",
        "region_focus": "africa",
    },
    {
        "title": "A/B Testing Framework for Growth Experiments",
        "description": "Design and implement experimentation framework including hypothesis template, metrics dashboard, and automated statistical significance calculations. Document 10 experiments with learnings.",
        "role": "product_manager",
        "experience_level": "intermediate",
        "technologies": ["SQL", "Python", "Looker", "Amplitude", "Google Optimize"],
        "difficulty": "intermediate",
        "outcome": "Increases experiment velocity by 3x, achieves 12% signup conversion improvement, and builds data-driven culture. Portfolio includes detailed experiment write-ups.",
        "why_market_relevant": "Growth PMs must demonstrate experimentation rigor. Companies want PMs who can design tests, interpret data, and drive measurable outcomes.",
        "region_focus": "global",
    },
    {
        "title": "Product Roadmap for AI Feature Launch",
        "description": "Build comprehensive roadmap for integrating LLM-powered features into existing product. Include cost analysis, privacy considerations, phased rollout plan, and success metrics.",
        "role": "product_manager",
        "experience_level": "senior",
        "technologies": ["ProductPlan", "Confluence", "Jira", "OpenAI API", "Mixpanel"],
        "difficulty": "advanced",
        "outcome": "Coordinates 4 teams across 6 months, launches to 100K users with 89% satisfaction, and generates $200K MRR while staying under budget by 15%.",
        "why_market_relevant": "Every company is adding AI features in 2025. Shows ability to coordinate complex launches, manage AI-specific risks, and drive revenue.",
        "region_focus": "global",
    },
]


# ============================================================================
# DATA SCIENTIST / ML ENGINEER PROJECTS
# ============================================================================

DATA_SCIENTIST_PROJECTS: List[ProjectExample] = [
    {
        "title": "Churn Prediction Model with Explainability",
        "description": "Build and deploy ML model to predict customer churn with SHAP explanations. Include data pipeline, model monitoring, and A/B test comparing model-driven retention campaigns.",
        "role": "data_scientist",
        "experience_level": "intermediate",
        "technologies": ["Python", "scikit-learn", "SHAP", "MLflow", "FastAPI", "PostgreSQL"],
        "difficulty": "advanced",
        "outcome": "Achieves 82% precision in identifying at-risk users, increases retention by 18%, and generates $450K annual revenue impact through targeted interventions.",
        "why_market_relevant": "Retention is cheaper than acquisition. Companies need data scientists who can build interpretable models that drive business decisions.",
        "region_focus": "global",
    },
    {
        "title": "Computer Vision for Agricultural Yield Prediction",
        "description": "Train ML model using satellite imagery and weather data to predict crop yields for smallholder farmers. Build mobile-first dashboard and SMS alert system for farmers.",
        "role": "data_scientist",
        "experience_level": "intermediate",
        "technologies": ["Python", "TensorFlow", "Sentinel Hub API", "FastAPI", "Flutter", "Twilio"],
        "difficulty": "advanced",
        "outcome": "Achieves 76% accuracy on yield prediction, helps 2,000 farmers optimize planting schedules, and reduces crop loss by 23% through early warnings.",
        "why_market_relevant": "AgTech is booming across Africa. Shows ability to apply ML to social impact use cases with measurable outcomes in emerging markets.",
        "region_focus": "africa",
    },
    {
        "title": "Real-Time Fraud Detection System",
        "description": "Build streaming fraud detection pipeline processing 10K+ transactions/second. Use ensemble models with online learning to adapt to new fraud patterns. Include fairness audits.",
        "role": "data_scientist",
        "experience_level": "senior",
        "technologies": ["Kafka", "Flink", "XGBoost", "Python", "Redis", "PostgreSQL", "Fairlearn"],
        "difficulty": "expert",
        "outcome": "Detects fraud with 94% recall and <100ms latency, prevents $2.3M in fraudulent transactions annually, and passes fairness audit with zero demographic bias.",
        "why_market_relevant": "Real-time ML at scale is critical for fintech and e-commerce. Demonstrates streaming architecture, model deployment, and ethical AI practices.",
        "region_focus": "global",
    },
]


# ============================================================================
# FRONTEND / FULL-STACK PROJECTS
# ============================================================================

FRONTEND_PROJECTS: List[ProjectExample] = [
    {
        "title": "Accessibility-First Design System",
        "description": "Build comprehensive design system with React components meeting WCAG 2.1 AAA standards. Include Storybook documentation, automated accessibility testing, and migration guide.",
        "role": "frontend_engineer",
        "experience_level": "intermediate",
        "technologies": ["React", "TypeScript", "Storybook", "Axe-core", "Jest", "Figma"],
        "difficulty": "advanced",
        "outcome": "35 reusable components with 100% accessibility compliance, reduces development time by 40%, and enables expansion to European market (WCAG required).",
        "why_market_relevant": "Accessibility is legally required in EU and increasingly expected globally. Shows design systems expertise and inclusive engineering practices.",
        "region_focus": "europe",
    },
    {
        "title": "Progressive Web App for Offline-First Commerce",
        "description": "Build PWA optimized for 2G/3G networks with offline cart, background sync, and data compression. Achieve <100KB initial bundle and Lighthouse score >90.",
        "role": "frontend_engineer",
        "experience_level": "intermediate",
        "technologies": ["React", "Service Workers", "IndexedDB", "Workbox", "Webpack", "Lighthouse CI"],
        "difficulty": "advanced",
        "outcome": "Works fully offline, loads in <3s on 2G, increases mobile conversions by 45%, and reduces data usage by 80% compared to competitors.",
        "why_market_relevant": "Emerging markets prioritize mobile-first, offline-capable experiences. Shows understanding of performance optimization and connectivity constraints.",
        "region_focus": "africa",
    },
    {
        "title": "Real-Time Collaborative Editor",
        "description": "Build Google Docs-style collaborative editor with CRDT conflict resolution, rich text formatting, comments, and version history. Include presence indicators and undo/redo.",
        "role": "full_stack_engineer",
        "experience_level": "senior",
        "technologies": ["React", "Yjs", "WebRTC", "WebSocket", "Node.js", "PostgreSQL", "Redis"],
        "difficulty": "expert",
        "outcome": "Supports 50+ concurrent editors with <50ms sync latency, zero data conflicts, and 99.95% uptime. Used by 5,000+ users creating 100K documents.",
        "why_market_relevant": "Real-time collaboration is table stakes for modern productivity tools. Demonstrates complex state management and distributed systems expertise.",
        "region_focus": "global",
    },
]


# ============================================================================
# DEVOPS / PLATFORM ENGINEER PROJECTS
# ============================================================================

DEVOPS_PROJECTS: List[ProjectExample] = [
    {
        "title": "Kubernetes-based Internal Developer Platform",
        "description": "Build self-service platform for developers to deploy apps with GitOps, automated provisioning of databases/caches, secrets management, and cost tracking per team.",
        "role": "devops_engineer",
        "experience_level": "senior",
        "technologies": ["Kubernetes", "ArgoCD", "Terraform", "Vault", "Prometheus", "Backstage"],
        "difficulty": "expert",
        "outcome": "Reduces deployment time from 2 days to 15 minutes, increases developer satisfaction by 60%, and cuts infrastructure costs by 30% through resource optimization.",
        "why_market_relevant": "Platform engineering is the hottest DevOps trend in 2025. Companies need engineers who can build self-service platforms that accelerate development.",
        "region_focus": "global",
    },
    {
        "title": "Carbon-Aware Workload Scheduling",
        "description": "Build system that schedules batch jobs and scales compute based on grid carbon intensity. Include cost-benefit analysis and integration with major cloud providers.",
        "role": "devops_engineer",
        "experience_level": "senior",
        "technologies": ["Kubernetes", "Karpenter", "Electricity Maps API", "Python", "Prometheus"],
        "difficulty": "advanced",
        "outcome": "Reduces carbon emissions by 28% while maintaining SLAs, achieves carbon-neutral certification, and saves $85K annually on compute costs.",
        "why_market_relevant": "Sustainable engineering is becoming a C-suite priority. Demonstrates systems thinking and alignment with ESG goals driving 2025 tech investments.",
        "region_focus": "global",
    },
]


# ============================================================================
# RAG HELPER FUNCTIONS
# ============================================================================

# Aggregate all project examples
ALL_PROJECT_EXAMPLES: List[ProjectExample] = [
    *SOFTWARE_ENGINEER_PROJECTS,
    *PRODUCT_MANAGER_PROJECTS,
    *DATA_SCIENTIST_PROJECTS,
    *FRONTEND_PROJECTS,
    *DEVOPS_PROJECTS,
]


# Role keywords for matching
ROLE_KEYWORDS = {
    "software_engineer": ["software engineer", "backend", "full stack", "full-stack", "developer", "swe"],
    "frontend_engineer": ["frontend", "front-end", "react", "vue", "angular", "ui engineer"],
    "product_manager": ["product manager", "pm", "product owner", "product lead"],
    "data_scientist": ["data scientist", "ml engineer", "machine learning", "ai engineer", "data analyst"],
    "devops_engineer": ["devops", "platform engineer", "sre", "site reliability", "infrastructure"],
}


def get_all_project_examples() -> List[ProjectExample]:
    """Return all project examples."""
    return ALL_PROJECT_EXAMPLES


def get_projects_by_role(role: str) -> List[ProjectExample]:
    """Get projects filtered by role."""
    role_lower = role.lower()
    
    # Map input role to our standardized roles
    matched_role = None
    for standard_role, keywords in ROLE_KEYWORDS.items():
        if any(keyword in role_lower for keyword in keywords):
            matched_role = standard_role
            break
    
    if not matched_role:
        return []
    
    return [p for p in ALL_PROJECT_EXAMPLES if p["role"] == matched_role]


def get_projects_by_experience(experience_level: str) -> List[ProjectExample]:
    """Get projects filtered by experience level."""
    level_lower = experience_level.lower()
    return [p for p in ALL_PROJECT_EXAMPLES if p["experience_level"] == level_lower]


def get_projects_by_tech(technologies: List[str]) -> List[ProjectExample]:
    """Get projects that use specific technologies."""
    tech_lower = [t.lower() for t in technologies]
    
    matching_projects = []
    for project in ALL_PROJECT_EXAMPLES:
        project_tech_lower = [t.lower() for t in project["technologies"]]
        # Check if any technology matches
        if any(tech in tech_lower for tech in project_tech_lower):
            matching_projects.append(project)
    
    return matching_projects


def get_projects_by_region(region: str) -> List[ProjectExample]:
    """Get projects filtered by regional focus."""
    region_lower = region.lower()
    # Return global projects + region-specific projects
    return [
        p for p in ALL_PROJECT_EXAMPLES 
        if p["region_focus"] == "global" or region_lower in p["region_focus"]
    ]
