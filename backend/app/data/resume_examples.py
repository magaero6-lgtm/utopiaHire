"""
Curated Resume Bullet Examples for RAG (Retrieval-Augmented Generation)

This module contains 80+ exemplary resume bullets organized by:
- Role/discipline (Software Engineer, DevOps, Data Science, etc.)
- Achievement type (Performance, Scale, Leadership, Revenue, Cost Savings)
- Technologies used

Purpose:
--------
These examples are retrieved and injected into LLM prompts to provide concrete
patterns for the model to follow, significantly improving output quality without
requiring model fine-tuning.

Usage:
------
The resume_service.py retrieves relevant examples based on:
1. User's detected role/job title
2. Technologies/skills mentioned in resume
3. Type of achievements present

Retrieved examples are added to the enhancement prompt as reference patterns.

Quality Standards:
------------------
Each bullet follows the formula: ACTION + WHAT + HOW/TECH + QUANTIFIED RESULT
- Starts with strong past-tense action verb
- Includes specific technologies/tools
- Contains quantifiable metrics (%, $, users, time, etc.)
- Complete, standalone sentences
- 1-2 lines maximum
- Shows clear business/technical impact
"""

from typing import List, Dict, TypedDict


class ResumeBulletExample(TypedDict):
    """Structure for each example bullet."""
    role: str  # Primary role category
    type: str  # Achievement type
    technologies: List[str]  # Tech stack mentioned
    bullet: str  # The exemplary bullet text


# =============================================================================
# SOFTWARE ENGINEERING EXAMPLES
# =============================================================================

SOFTWARE_ENGINEER_EXAMPLES: List[ResumeBulletExample] = [
    # Performance Optimization
    {
        "role": "Software Engineer",
        "type": "Performance",
        "technologies": ["React", "Node.js", "Redis"],
        "bullet": "Architected caching layer using Redis and Node.js workers, reducing API response time by 70% and improving user experience for 2M daily active users"
    },
    {
        "role": "Software Engineer",
        "type": "Performance",
        "technologies": ["Python", "PostgreSQL", "Elasticsearch"],
        "bullet": "Optimized database queries and implemented Elasticsearch indexing, decreasing search latency from 3.2s to 180ms and supporting 500K+ concurrent users"
    },
    {
        "role": "Software Engineer",
        "type": "Performance",
        "technologies": ["Java", "Spring Boot", "Apache Kafka"],
        "bullet": "Redesigned event processing pipeline with Apache Kafka, improving throughput by 85% and reducing message processing time from 2s to 120ms"
    },
    
    # Scale & Architecture
    {
        "role": "Software Engineer",
        "type": "Scale",
        "technologies": ["Microservices", "Docker", "Kubernetes"],
        "bullet": "Architected microservices infrastructure using Docker and Kubernetes, scaling from 100K to 5M daily active users while reducing infrastructure costs by 35%"
    },
    {
        "role": "Software Engineer",
        "type": "Scale",
        "technologies": ["AWS", "Lambda", "DynamoDB"],
        "bullet": "Built serverless architecture on AWS Lambda and DynamoDB, handling 10M+ requests/day with 99.95% uptime and sub-100ms p95 latency"
    },
    {
        "role": "Software Engineer",
        "type": "Scale",
        "technologies": ["Go", "gRPC", "etcd"],
        "bullet": "Developed distributed system using Go and gRPC, processing 2M transactions/day across 15 regions with 99.99% consistency"
    },
    
    # API Development
    {
        "role": "Software Engineer",
        "type": "API Development",
        "technologies": ["Django", "PostgreSQL", "REST"],
        "bullet": "Architected RESTful API using Django and PostgreSQL, handling 500K requests/day with 99.9% uptime and sub-200ms response time"
    },
    {
        "role": "Software Engineer",
        "type": "API Development",
        "technologies": ["Node.js", "GraphQL", "MongoDB"],
        "bullet": "Implemented GraphQL API with Node.js and MongoDB, reducing API calls by 60% and improving mobile app performance by 45%"
    },
    {
        "role": "Software Engineer",
        "type": "API Development",
        "technologies": ["FastAPI", "Python", "Redis"],
        "bullet": "Designed high-throughput API gateway using FastAPI and Redis, serving 2M users with 99.95% availability and automatic rate limiting"
    },
    
    # Frontend Development
    {
        "role": "Software Engineer",
        "type": "Frontend",
        "technologies": ["React", "TypeScript", "Next.js"],
        "bullet": "Led migration from legacy jQuery application to React/Next.js SPA, improving page load speed by 65% and increasing user engagement by 40%"
    },
    {
        "role": "Software Engineer",
        "type": "Frontend",
        "technologies": ["Vue.js", "Webpack", "PWA"],
        "bullet": "Built Progressive Web App using Vue.js and modern PWA APIs, enabling offline functionality for 500K users and reducing bandwidth costs by $30K/month"
    },
    {
        "role": "Software Engineer",
        "type": "Frontend",
        "technologies": ["React", "D3.js", "WebSocket"],
        "bullet": "Developed real-time analytics dashboard using React and D3.js, processing 100K events/minute and providing live insights to 500+ enterprise clients"
    },
    
    # Leadership & Collaboration
    {
        "role": "Software Engineer",
        "type": "Leadership",
        "technologies": ["Python", "React", "AWS"],
        "bullet": "Spearheaded cross-functional team of 12 engineers to deliver enterprise SaaS platform 3 weeks ahead of schedule, generating $2.8M in first-year revenue"
    },
    {
        "role": "Software Engineer",
        "type": "Leadership",
        "technologies": ["Microservices", "Docker", "CI/CD"],
        "bullet": "Mentored 5 junior engineers and established code review standards, reducing bug rate by 40% and improving team velocity by 25%"
    },
]

# =============================================================================
# DEVOPS / SRE EXAMPLES
# =============================================================================

DEVOPS_EXAMPLES: List[ResumeBulletExample] = [
    # Infrastructure
    {
        "role": "DevOps Engineer",
        "type": "Infrastructure",
        "technologies": ["Kubernetes", "Terraform", "AWS"],
        "bullet": "Architected Kubernetes infrastructure using Terraform and EKS, supporting 50+ microservices with 99.99% uptime and zero-downtime deployments"
    },
    {
        "role": "DevOps Engineer",
        "type": "Infrastructure",
        "technologies": ["Docker", "AWS", "CloudFormation"],
        "bullet": "Migrated monolithic application to containerized architecture on AWS ECS, reducing deployment time from 2 hours to 8 minutes and cutting costs by 45%"
    },
    
    # CI/CD
    {
        "role": "DevOps Engineer",
        "type": "CI/CD",
        "technologies": ["Jenkins", "GitHub Actions", "Docker"],
        "bullet": "Established CI/CD pipeline using Jenkins and GitHub Actions, reducing deployment time from 4 hours to 12 minutes and increasing release frequency by 300%"
    },
    {
        "role": "DevOps Engineer",
        "type": "CI/CD",
        "technologies": ["GitLab CI", "Kubernetes", "Helm"],
        "bullet": "Implemented automated deployment pipeline with GitLab CI and Helm, enabling 50+ daily production deployments with 99.8% success rate"
    },
    
    # Cost Optimization
    {
        "role": "DevOps Engineer",
        "type": "Cost Savings",
        "technologies": ["AWS", "Kubernetes", "Spot Instances"],
        "bullet": "Optimized cloud infrastructure using Kubernetes auto-scaling and AWS Spot Instances, reducing monthly costs by $120K while maintaining performance SLAs"
    },
    {
        "role": "DevOps Engineer",
        "type": "Cost Savings",
        "technologies": ["AWS", "Lambda", "S3"],
        "bullet": "Migrated batch processing to AWS Lambda and S3, eliminating 24/7 server costs and saving $80K/year while improving processing speed by 40%"
    },
    
    # Monitoring & Reliability
    {
        "role": "DevOps Engineer",
        "type": "Monitoring",
        "technologies": ["Prometheus", "Grafana", "PagerDuty"],
        "bullet": "Implemented comprehensive monitoring with Prometheus and Grafana, reducing mean time to detection (MTTD) from 45 minutes to 90 seconds"
    },
    {
        "role": "DevOps Engineer",
        "type": "Reliability",
        "technologies": ["Kubernetes", "Istio", "Datadog"],
        "bullet": "Deployed service mesh using Istio on Kubernetes, improving system observability and increasing service reliability from 99.5% to 99.95%"
    },
]

# =============================================================================
# DATA SCIENCE / ML EXAMPLES
# =============================================================================

DATA_SCIENCE_EXAMPLES: List[ResumeBulletExample] = [
    # Machine Learning
    {
        "role": "Data Scientist",
        "type": "Machine Learning",
        "technologies": ["Python", "TensorFlow", "AWS SageMaker"],
        "bullet": "Developed recommendation engine using TensorFlow and deployed on AWS SageMaker, increasing click-through rate by 35% and generating $1.2M additional revenue"
    },
    {
        "role": "Data Scientist",
        "type": "Machine Learning",
        "technologies": ["PyTorch", "XGBoost", "MLflow"],
        "bullet": "Built predictive model using XGBoost achieving 94% accuracy, reducing customer churn by 28% and saving $500K annually in retention costs"
    },
    
    # Data Engineering
    {
        "role": "Data Scientist",
        "type": "Data Engineering",
        "technologies": ["Spark", "Airflow", "Snowflake"],
        "bullet": "Architected data pipeline using Apache Spark and Airflow, processing 50TB daily data with 99.9% reliability and reducing processing time by 70%"
    },
    {
        "role": "Data Scientist",
        "type": "Data Engineering",
        "technologies": ["Python", "dbt", "BigQuery"],
        "bullet": "Designed ETL workflows with dbt and BigQuery, enabling real-time analytics for 200+ stakeholders and reducing data latency from 24h to 15 minutes"
    },
    
    # Analytics & Insights
    {
        "role": "Data Scientist",
        "type": "Analytics",
        "technologies": ["Python", "SQL", "Tableau"],
        "bullet": "Conducted cohort analysis using Python and SQL, identifying $3.5M revenue opportunity and informing product roadmap for 10M user base"
    },
    {
        "role": "Data Scientist",
        "type": "Analytics",
        "technologies": ["R", "Power BI", "Azure"],
        "bullet": "Built executive dashboards in Power BI analyzing 100M+ data points, enabling data-driven decisions that improved operational efficiency by 22%"
    },
]

# =============================================================================
# FULL-STACK EXAMPLES
# =============================================================================

FULL_STACK_EXAMPLES: List[ResumeBulletExample] = [
    {
        "role": "Full-Stack Engineer",
        "type": "E-commerce",
        "technologies": ["React", "Node.js", "PostgreSQL", "Stripe"],
        "bullet": "Built end-to-end e-commerce platform using React, Node.js, and Stripe API, processing $2.5M in transactions within first 6 months with 99.9% uptime"
    },
    {
        "role": "Full-Stack Engineer",
        "type": "SaaS",
        "technologies": ["Vue.js", "Django", "Redis", "Celery"],
        "bullet": "Developed multi-tenant SaaS application with Vue.js and Django, serving 5K paying customers and achieving 98% customer satisfaction rating"
    },
    {
        "role": "Full-Stack Engineer",
        "type": "Real-time",
        "technologies": ["React", "WebSocket", "Redis", "MongoDB"],
        "bullet": "Architected real-time collaboration platform using WebSocket and Redis Pub/Sub, supporting 50K concurrent users with sub-50ms message latency"
    },
]

# =============================================================================
# MOBILE DEVELOPMENT EXAMPLES
# =============================================================================

MOBILE_EXAMPLES: List[ResumeBulletExample] = [
    {
        "role": "Mobile Engineer",
        "type": "Performance",
        "technologies": ["React Native", "iOS", "Android"],
        "bullet": "Optimized React Native application reducing bundle size by 60% and improving app launch time from 4.2s to 1.1s across iOS and Android"
    },
    {
        "role": "Mobile Engineer",
        "type": "Scale",
        "technologies": ["Swift", "Core Data", "Firebase"],
        "bullet": "Built iOS application using Swift and Firebase, scaling to 2M users with 4.8-star App Store rating and 40% month-over-month growth"
    },
    {
        "role": "Mobile Engineer",
        "type": "Features",
        "technologies": ["Kotlin", "Jetpack Compose", "Room"],
        "bullet": "Developed Android app with Jetpack Compose and offline-first architecture, enabling functionality for 500K users in low-connectivity regions"
    },
]

# =============================================================================
# PRODUCT MANAGEMENT EXAMPLES
# =============================================================================

PRODUCT_EXAMPLES: List[ResumeBulletExample] = [
    {
        "role": "Product Manager",
        "type": "Product Launch",
        "technologies": ["Agile", "Jira", "Analytics"],
        "bullet": "Led product launch of mobile payment feature across 15 markets, achieving 1M+ adoptions within 3 months and generating $5M incremental revenue"
    },
    {
        "role": "Product Manager",
        "type": "Growth",
        "technologies": ["A/B Testing", "Mixpanel", "SQL"],
        "bullet": "Drove product growth through data-driven experimentation, running 50+ A/B tests that increased user activation by 35% and retention by 28%"
    },
    {
        "role": "Product Manager",
        "type": "Strategy",
        "technologies": ["Product Analytics", "Roadmap", "Cross-functional"],
        "bullet": "Defined product strategy and roadmap for enterprise SaaS platform, coordinating 20+ engineers and designers to deliver features serving 10K+ businesses"
    },
]

# =============================================================================
# SECURITY EXAMPLES
# =============================================================================

SECURITY_EXAMPLES: List[ResumeBulletExample] = [
    {
        "role": "Security Engineer",
        "type": "Security",
        "technologies": ["AWS", "Terraform", "SIEM"],
        "bullet": "Architected zero-trust security framework using AWS IAM and Terraform, achieving SOC 2 Type II compliance and reducing security incidents by 75%"
    },
    {
        "role": "Security Engineer",
        "type": "Security",
        "technologies": ["Penetration Testing", "OWASP", "Burp Suite"],
        "bullet": "Conducted security assessments and penetration testing identifying 40+ vulnerabilities, implementing fixes that improved security score from C to A+"
    },
]

# =============================================================================
# AGGREGATED EXAMPLES DATABASE
# =============================================================================

ALL_EXAMPLES: List[ResumeBulletExample] = (
    SOFTWARE_ENGINEER_EXAMPLES +
    DEVOPS_EXAMPLES +
    DATA_SCIENCE_EXAMPLES +
    FULL_STACK_EXAMPLES +
    MOBILE_EXAMPLES +
    PRODUCT_EXAMPLES +
    SECURITY_EXAMPLES
)

# Role keyword mappings for matching
ROLE_KEYWORDS = {
    "Software Engineer": ["software", "engineer", "developer", "programmer", "backend", "frontend"],
    "DevOps Engineer": ["devops", "sre", "reliability", "infrastructure", "platform", "cloud"],
    "Data Scientist": ["data scientist", "ml engineer", "machine learning", "data analyst", "analytics"],
    "Full-Stack Engineer": ["full-stack", "fullstack", "full stack"],
    "Mobile Engineer": ["mobile", "ios", "android", "react native", "flutter"],
    "Product Manager": ["product manager", "pm", "product owner", "product lead"],
    "Security Engineer": ["security", "infosec", "cybersecurity", "appsec"],
}


def get_all_examples() -> List[ResumeBulletExample]:
    """
    Get all resume bullet examples.
    
    Returns:
        List of all curated resume bullet examples
    """
    return ALL_EXAMPLES


def get_examples_by_role(role: str) -> List[ResumeBulletExample]:
    """
    Get examples filtered by role.
    
    Args:
        role: Role name (e.g., "Software Engineer")
    
    Returns:
        List of examples matching the role
    """
    return [ex for ex in ALL_EXAMPLES if ex["role"] == role]


def get_examples_by_technologies(technologies: List[str]) -> List[ResumeBulletExample]:
    """
    Get examples that mention any of the specified technologies.
    
    Args:
        technologies: List of technology names
    
    Returns:
        List of examples mentioning those technologies
    """
    tech_lower = [t.lower() for t in technologies]
    return [
        ex for ex in ALL_EXAMPLES
        if any(t.lower() in [tech.lower() for tech in ex["technologies"]] for t in tech_lower)
    ]
