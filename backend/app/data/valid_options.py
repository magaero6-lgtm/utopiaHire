"""
Valid Options for User Input

Curated lists of valid skills, roles, industries, and other user inputs.
Used by ValidationService for input validation and suggestion.
"""

# Technical Skills (100+ common skills in tech industry)
VALID_TECH_SKILLS = [
    # Programming Languages
    "Python", "JavaScript", "TypeScript", "Java", "C++", "C#", "Go", "Rust",
    "Ruby", "PHP", "Swift", "Kotlin", "Scala", "R", "MATLAB", "Perl",
    
    # Frontend
    "React", "Vue.js", "Angular", "Svelte", "Next.js", "Nuxt.js",
    "HTML", "CSS", "Sass", "Less", "Tailwind CSS", "Bootstrap",
    "jQuery", "Redux", "MobX", "Webpack", "Vite",
    
    # Backend
    "Node.js", "Express.js", "Django", "Flask", "FastAPI",
    "Spring Boot", "ASP.NET", "Ruby on Rails", "Laravel",
    "Nest.js", "GraphQL", "REST API", "gRPC",
    
    # Databases
    "PostgreSQL", "MySQL", "MongoDB", "Redis", "Elasticsearch",
    "Oracle", "SQL Server", "SQLite", "Cassandra", "DynamoDB",
    "Firebase", "Supabase", "PlanetScale", "CockroachDB",
    
    # Cloud & DevOps
    "AWS", "Azure", "Google Cloud", "DigitalOcean", "Heroku",
    "Docker", "Kubernetes", "Terraform", "Ansible", "Jenkins",
    "GitHub Actions", "GitLab CI", "CircleCI", "Travis CI",
    "Nginx", "Apache", "Linux", "Ubuntu", "CentOS",
    
    # Data Science & ML
    "TensorFlow", "PyTorch", "Scikit-learn", "Pandas", "NumPy",
    "Keras", "Jupyter", "Apache Spark", "Hadoop", "MLflow",
    "Hugging Face", "LangChain", "OpenAI API", "Anthropic Claude",
    
    # Mobile
    "React Native", "Flutter", "iOS Development", "Android Development",
    "SwiftUI", "Jetpack Compose", "Expo",
    
    # Testing
    "Jest", "Pytest", "JUnit", "Mocha", "Cypress", "Selenium",
    "Playwright", "Postman", "k6", "Locust",
    
    # Other Tools
    "Git", "GitHub", "GitLab", "Bitbucket", "Jira", "Confluence",
    "Figma", "Adobe XD", "Sketch", "InVision", "Miro",
    "VS Code", "IntelliJ IDEA", "PyCharm", "WebStorm",
    
    # Methodologies
    "Agile", "Scrum", "Kanban", "DevOps", "CI/CD", "TDD",
    "Microservices", "Serverless", "Event-Driven Architecture",
]

# Skill Synonyms (common variations)
SKILL_SYNONYMS = {
    "react": "React",
    "reactjs": "React",
    "react.js": "React",
    "vue": "Vue.js",
    "vuejs": "Vue.js",
    "angular": "Angular",
    "angularjs": "Angular",
    "nodejs": "Node.js",
    "node": "Node.js",
    "typescript": "TypeScript",
    "ts": "TypeScript",
    "javascript": "JavaScript",
    "js": "JavaScript",
    "python": "Python",
    "py": "Python",
    "postgres": "PostgreSQL",
    "postgresql": "PostgreSQL",
    "mongo": "MongoDB",
    "mongodb": "MongoDB",
    "docker": "Docker",
    "kubernetes": "Kubernetes",
    "k8s": "Kubernetes",
    "aws": "AWS",
    "amazon web services": "AWS",
    "gcp": "Google Cloud",
    "google cloud platform": "Google Cloud",
    "github actions": "GitHub Actions",
    "ci/cd": "CI/CD",
    "tensorflow": "TensorFlow",
    "pytorch": "PyTorch",
    "scikit-learn": "Scikit-learn",
    "sklearn": "Scikit-learn",
    "nextjs": "Next.js",
    "next": "Next.js",
    "tailwind": "Tailwind CSS",
    "tailwindcss": "Tailwind CSS",
}

# Valid Job Roles/Titles
VALID_ROLES = [
    # Engineering
    "Software Engineer",
    "Senior Software Engineer",
    "Staff Software Engineer",
    "Principal Engineer",
    "Frontend Developer",
    "Backend Developer",
    "Full Stack Developer",
    "Mobile Developer",
    "DevOps Engineer",
    "Site Reliability Engineer",
    "Cloud Engineer",
    "Security Engineer",
    "QA Engineer",
    "Test Engineer",
    
    # Data & AI
    "Data Scientist",
    "Data Engineer",
    "Data Analyst",
    "Machine Learning Engineer",
    "AI Engineer",
    "Research Scientist",
    "MLOps Engineer",
    
    # Product & Design
    "Product Manager",
    "Technical Product Manager",
    "Product Designer",
    "UX Designer",
    "UI Designer",
    "UX Researcher",
    
    # Leadership
    "Engineering Manager",
    "Technical Lead",
    "Team Lead",
    "CTO",
    "VP of Engineering",
    "Director of Engineering",
]

# Valid Industries
VALID_INDUSTRIES = [
    "Fintech", "Healthcare", "EdTech", "E-commerce", "SaaS",
    "Enterprise Software", "Consumer Tech", "Gaming", "Social Media",
    "Cybersecurity", "Cloud Infrastructure", "AI/ML", "Blockchain",
    "IoT", "Robotics", "Automotive", "Real Estate", "Travel",
    "Media & Entertainment", "Marketing Tech", "HR Tech", "Legal Tech",
]

# Valid Work Arrangements
VALID_WORK_ARRANGEMENTS = [
    "Remote",
    "Hybrid",
    "On-site",
    "Flexible",
]

# Valid Experience Levels
VALID_EXPERIENCE_LEVELS = [
    "Entry Level",
    "Junior",
    "Intermediate",
    "Senior",
    "Lead",
    "Principal/Staff",
]

# Currency Codes (ISO 4217)
VALID_CURRENCIES = [
    "USD",  # United States Dollar
    "EUR",  # Euro
    "GBP",  # British Pound
    "CAD",  # Canadian Dollar
    "AUD",  # Australian Dollar
    "NZD",  # New Zealand Dollar
    "ZAR",  # South African Rand
    "KES",  # Kenyan Shilling
    "NGN",  # Nigerian Naira
    "EGP",  # Egyptian Pound
    "AED",  # UAE Dirham
    "SAR",  # Saudi Riyal
    "INR",  # Indian Rupee
    "SGD",  # Singapore Dollar
    "HKD",  # Hong Kong Dollar
    "JPY",  # Japanese Yen
    "CNY",  # Chinese Yuan
]

# Common Locations (Cities/Countries)
COMMON_LOCATIONS = [
    # North America
    "San Francisco", "New York", "Seattle", "Austin", "Boston",
    "Toronto", "Vancouver", "Montreal",
    
    # Europe
    "London", "Berlin", "Amsterdam", "Paris", "Dublin",
    "Stockholm", "Copenhagen", "Zurich", "Barcelona", "Madrid",
    
    # Africa
    "Cape Town", "Johannesburg", "Lagos", "Nairobi", "Cairo",
    "Accra", "Kigali", "Dar es Salaam",
    
    # MENA
    "Dubai", "Abu Dhabi", "Riyadh", "Tel Aviv", "Doha",
    
    # Asia Pacific
    "Singapore", "Hong Kong", "Tokyo", "Sydney", "Melbourne",
    "Bangalore", "Mumbai", "Delhi",
    
    # Remote
    "Remote Worldwide", "Remote (US)", "Remote (EU)", "Remote (Africa)",
]
