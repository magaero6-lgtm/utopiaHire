"""
Enhanced profile scanning service for GitHub, LinkedIn, and portfolio sites.

Extracts professional information including:
- Programming languages and proficiency
- Projects and contributions
- Technologies and frameworks
- Professional experience
"""
from __future__ import annotations

import re
from typing import Dict, List, Optional, Tuple
from urllib.parse import urlparse, unquote
import httpx

from ..core.config import get_settings

settings = get_settings()


async def scan_github_profile(username: str) -> Dict[str, any]:
    """
    Scan GitHub profile and extract professional information.
    
    Returns:
        - languages: List of programming languages with usage percentages
        - top_repos: List of notable repositories with descriptions
        - contributions: Total contribution count
        - technologies: Extracted technologies and frameworks
    """
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            # Get user profile
            user_response = await client.get(
                f"https://api.github.com/users/{username}",
                headers={"Accept": "application/vnd.github.v3+json"}
            )
            
            if user_response.status_code != 200:
                return _empty_github_result(f"Could not access GitHub profile for {username}")
            
            user_data = user_response.json()
            
            # Get user's repositories
            repos_response = await client.get(
                f"https://api.github.com/users/{username}/repos?sort=updated&per_page=30",
                headers={"Accept": "application/vnd.github.v3+json"}
            )
            
            repos = repos_response.json() if repos_response.status_code == 200 else []
            
            # Extract languages from repositories
            languages = {}
            top_repos = []
            technologies = set()
            
            for repo in repos[:15]:  # Analyze top 15 repos
                if repo.get("fork"):
                    continue  # Skip forked repos
                    
                # Get language stats for this repo
                if repo.get("languages_url"):
                    lang_response = await client.get(
                        repo["languages_url"],
                        headers={"Accept": "application/vnd.github.v3+json"}
                    )
                    if lang_response.status_code == 200:
                        repo_langs = lang_response.json()
                        for lang, bytes_count in repo_langs.items():
                            languages[lang] = languages.get(lang, 0) + bytes_count
                
                # Extract project info
                if repo.get("stargazers_count", 0) > 0 or repo.get("forks_count", 0) > 0:
                    top_repos.append({
                        "name": repo["name"],
                        "description": repo.get("description", "No description"),
                        "stars": repo.get("stargazers_count", 0),
                        "forks": repo.get("forks_count", 0),
                        "language": repo.get("language", "Unknown"),
                        "url": repo["html_url"],
                    })
                
                # Extract technologies from repo name and description
                repo_text = f"{repo['name']} {repo.get('description', '')}".lower()
                technologies.update(_extract_technologies(repo_text))
            
            # Sort languages by usage
            total_bytes = sum(languages.values())
            language_stats = [
                {
                    "name": lang,
                    "percentage": round((bytes_count / total_bytes) * 100, 1) if total_bytes > 0 else 0,
                    "bytes": bytes_count
                }
                for lang, bytes_count in sorted(languages.items(), key=lambda x: x[1], reverse=True)
            ]
            
            # Sort repos by stars
            top_repos.sort(key=lambda x: (x["stars"], x["forks"]), reverse=True)
            
            return {
                "success": True,
                "platform": "GitHub",
                "username": username,
                "profile_url": user_data.get("html_url", ""),
                "name": user_data.get("name", username),
                "bio": user_data.get("bio", ""),
                "public_repos": user_data.get("public_repos", 0),
                "followers": user_data.get("followers", 0),
                "following": user_data.get("following", 0),
                "languages": language_stats[:10],  # Top 10 languages
                "top_projects": top_repos[:10],  # Top 10 projects
                "technologies": sorted(list(technologies)),
                "location": user_data.get("location", ""),
                "company": user_data.get("company", ""),
                "blog": user_data.get("blog", ""),
            }
    
    except Exception as e:
        return _empty_github_result(f"Error scanning GitHub: {str(e)}")


async def scan_linkedin_profile(profile_url: str) -> Dict[str, any]:
    """
    Scan LinkedIn profile (limited without API access).
    
    Note: LinkedIn's API requires special access. This provides basic info
    from the URL and suggests manual review.
    """
    try:
        parsed = urlparse(profile_url)
        path_parts = [p for p in parsed.path.split("/") if p]
        
        username = None
        if "in" in path_parts and len(path_parts) > path_parts.index("in") + 1:
            username = path_parts[path_parts.index("in") + 1]
        
        return {
            "success": True,
            "platform": "LinkedIn",
            "profile_url": profile_url,
            "username": username or "unknown",
            "message": "LinkedIn profiles require manual review or LinkedIn API access",
            "extraction_notes": [
                "Look for: Current role and company",
                "Skills & endorsements section",
                "Featured projects and recommendations",
                "Education and certifications",
                "Languages spoken",
            ],
            "recommendations": [
                "Ensure headline includes target role keywords",
                "Add quantifiable achievements to experience descriptions",
                "Request recommendations from colleagues",
                "Keep Featured section updated with recent work",
            ],
        }
    
    except Exception as e:
        return {
            "success": False,
            "platform": "LinkedIn",
            "error": str(e),
        }


async def scan_portfolio_site(url: str) -> Dict[str, any]:
    """
    Scan portfolio/personal website for professional information.
    
    Extracts:
        - Technologies mentioned
        - Project descriptions
        - Skills listed
    """
    try:
        async with httpx.AsyncClient(timeout=15.0, follow_redirects=True) as client:
            response = await client.get(url, headers={
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
            })
            
            if response.status_code != 200:
                return {
                    "success": False,
                    "platform": "Portfolio",
                    "error": f"Could not access site (status {response.status_code})",
                }
            
            html_content = response.text.lower()
            
            # Extract technologies
            technologies = _extract_technologies(html_content)
            
            # Extract common portfolio sections
            has_projects = any(keyword in html_content for keyword in ["project", "portfolio", "work"])
            has_skills = any(keyword in html_content for keyword in ["skill", "technology", "expertise"])
            has_contact = any(keyword in html_content for keyword in ["contact", "email", "hire"])
            has_about = any(keyword in html_content for keyword in ["about", "bio", "introduction"])
            
            return {
                "success": True,
                "platform": "Portfolio",
                "url": url,
                "technologies": sorted(list(technologies)),
                "sections_found": {
                    "projects": has_projects,
                    "skills": has_skills,
                    "contact": has_contact,
                    "about": has_about,
                },
                "recommendations": _generate_portfolio_recommendations(
                    has_projects, has_skills, has_contact, has_about, technologies
                ),
            }
    
    except Exception as e:
        return {
            "success": False,
            "platform": "Portfolio",
            "error": str(e),
        }


def _extract_technologies(text: str) -> set:
    """Extract technology keywords from text."""
    tech_keywords = {
        # Programming languages
        "python", "javascript", "typescript", "java", "c++", "c#", "go", "rust",
        "php", "ruby", "swift", "kotlin", "scala", "r", "matlab", "perl",
        # Frontend
        "react", "vue", "angular", "svelte", "next.js", "nuxt", "gatsby",
        "html", "css", "sass", "scss", "tailwind", "bootstrap", "material-ui",
        # Backend
        "node.js", "express", "fastapi", "django", "flask", "spring", "asp.net",
        "rails", "laravel", "symfony",
        # Databases
        "postgresql", "mysql", "mongodb", "redis", "elasticsearch", "cassandra",
        "dynamodb", "firebase", "supabase", "sql", "nosql",
        # Cloud & DevOps
        "aws", "azure", "gcp", "docker", "kubernetes", "k8s", "terraform",
        "ansible", "jenkins", "github actions", "gitlab ci", "circleci",
        # Data & ML
        "pandas", "numpy", "scikit-learn", "tensorflow", "pytorch", "keras",
        "spark", "hadoop", "airflow", "dbt",
        # Mobile
        "react native", "flutter", "ios", "android", "xamarin",
        # Other
        "graphql", "rest api", "grpc", "websocket", "microservices",
        "serverless", "lambda", "api gateway",
    }
    
    found = set()
    text_lower = text.lower()
    for tech in tech_keywords:
        if tech in text_lower:
            found.add(tech)
    
    return found


def _generate_portfolio_recommendations(
    has_projects: bool,
    has_skills: bool,
    has_contact: bool,
    has_about: bool,
    technologies: set
) -> List[str]:
    """Generate recommendations for portfolio improvement."""
    recommendations = []
    
    if not has_projects:
        recommendations.append("Add a Projects section showcasing your best work with descriptions and links")
    
    if not has_skills:
        recommendations.append("Include a Skills/Technologies section to make your expertise clear")
    
    if not has_contact:
        recommendations.append("Add clear contact information or a contact form")
    
    if not has_about:
        recommendations.append("Include an About section with your professional story and value proposition")
    
    if len(technologies) < 3:
        recommendations.append("Mention more specific technologies and tools you've used in projects")
    
    recommendations.extend([
        "Ensure all projects have live demos or GitHub links",
        "Add measurable results/impact for each project (users, performance, etc.)",
        "Keep content updated with your latest work",
        "Optimize for mobile viewing",
    ])
    
    return recommendations


def _empty_github_result(error_message: str) -> Dict[str, any]:
    """Return empty result structure for GitHub."""
    return {
        "success": False,
        "platform": "GitHub",
        "error": error_message,
        "languages": [],
        "top_projects": [],
        "technologies": [],
    }
