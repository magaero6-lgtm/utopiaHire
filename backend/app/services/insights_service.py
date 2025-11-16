from __future__ import annotations

from typing import List, Optional, TYPE_CHECKING

from ..schemas.insights import CareerInsightsResponse, InsightMetric, InsightRecommendation

if TYPE_CHECKING:
    from ..models import User, OnboardingProgress


def build_insights(
    user: "User",
    resume_scores: List[float],
    interview_scores: List[float],
    saved_jobs_count: int,
    onboarding: Optional["OnboardingProgress"],
    recent_activity: List[str],
) -> CareerInsightsResponse:
    # Calculate resume strength from actual scores
    resume_value = resume_scores[0] if resume_scores else 0.0
    has_resume = len(resume_scores) > 0
    
    # Calculate interview readiness from actual interview sessions
    interview_value = sum(interview_scores) / len(interview_scores) if interview_scores else 0.0
    has_interviews = len(interview_scores) > 0
    
    # Calculate market alignment based on saved jobs and profile completeness
    profile_completeness = _calculate_profile_completeness(user)
    job_engagement = min(saved_jobs_count / 10.0, 1.0)  # Normalize to 0-1
    market_value = (profile_completeness + job_engagement) / 2.0

    # Build metrics with personalized descriptions
    metrics = [
        InsightMetric(
            label="Resume Strength",
            value=round(resume_value, 2),
            description=_get_resume_description(resume_value, has_resume),
        ),
        InsightMetric(
            label="Interview Readiness",
            value=round(interview_value, 2),
            description=_get_interview_description(interview_value, has_interviews),
        ),
        InsightMetric(
            label="Market Alignment",
            value=round(market_value, 2),
            description=_get_market_description(market_value, saved_jobs_count, profile_completeness),
        ),
    ]

    # Generate personalized recommendations
    recommendations = _build_recommendations(
        resume_value, interview_value, market_value, has_resume, has_interviews, saved_jobs_count
    )

    # Extract skill gaps from onboarding data
    skill_gaps = _extract_skill_gaps(onboarding, user)

    # Build personalized weekly plan
    weekly_plan = _build_weekly_plan(
        user, resume_value, interview_value, has_resume, has_interviews, onboarding
    )

    # Generate personalized summary
    summary = _build_summary(user, resume_value, interview_value, market_value, has_resume, has_interviews)

    return CareerInsightsResponse(
        summary=summary,
        metrics=metrics,
        recommendations=recommendations,
        skill_gaps=skill_gaps,
        weekly_plan=weekly_plan,
        recent_activity=recent_activity,
    )


def _calculate_profile_completeness(user: "User") -> float:
    """Calculate how complete the user's profile is (0.0 to 1.0)"""
    fields_to_check = [
        user.first_name, user.last_name, user.location, user.bio,
        user.linkedin, user.github, user.phone
    ]
    filled_fields = sum(1 for field in fields_to_check if field)
    return filled_fields / len(fields_to_check)


def _get_resume_description(score: float, has_resume: bool) -> str:
    """Generate personalized resume strength description"""
    if not has_resume:
        return "Upload your resume to get instant AI-powered analysis and improvement tips."
    elif score >= 0.8:
        return "Excellent! Your resume demonstrates strong market-ready capabilities."
    elif score >= 0.6:
        return "Good foundation. Consider adding more quantified achievements."
    else:
        return "Needs improvement. Focus on concrete achievements with measurable impact."


def _get_interview_description(score: float, has_interviews: bool) -> str:
    """Generate personalized interview readiness description"""
    if not has_interviews:
        return "Complete a mock interview to assess your response quality and get personalized feedback."
    elif score >= 0.8:
        return "Strong performance! Your responses show excellent structure and depth."
    elif score >= 0.6:
        return "Solid responses. Practice more scenario-based questions to improve."
    else:
        return "Keep practicing. Focus on the STAR framework for structured answers."


def _get_market_description(score: float, saved_jobs: int, profile_completeness: float) -> str:
    """Generate personalized market alignment description"""
    if saved_jobs == 0:
        return "Start exploring job opportunities in your region to understand market demand."
    elif profile_completeness < 0.5:
        return "Complete your profile to improve match quality with relevant opportunities."
    elif score >= 0.7:
        return f"Strong alignment! You've saved {saved_jobs} roles matching your profile."
    else:
        return f"You've saved {saved_jobs} roles. Expand your skills to match more opportunities."


def _build_recommendations(
    resume: float, interview: float, market: float,
    has_resume: bool, has_interviews: bool, saved_jobs: int
) -> List[InsightRecommendation]:
    """Build prioritized recommendations based on user's current state"""
    recommendations = []
    
    # Priority 1: Resume if not uploaded or low score
    if not has_resume:
        recommendations.append(InsightRecommendation(
            title="Upload your resume",
            detail="Get instant AI analysis with actionable feedback on structure, content, and ATS compatibility.",
        ))
    elif resume < 0.6:
        recommendations.append(InsightRecommendation(
            title="Strengthen quantified achievements",
            detail="Add specific metrics showing impact: revenue growth, efficiency gains, or user reach.",
        ))
    
    # Priority 2: Interview practice if not done or low score
    if not has_interviews:
        recommendations.append(InsightRecommendation(
            title="Complete your first mock interview",
            detail="Practice with AI-powered scenarios tailored to your target role and region.",
        ))
    elif interview < 0.6:
        recommendations.append(InsightRecommendation(
            title="Refine your interview storytelling",
            detail="Use the STAR framework: Situation, Task, Action, Result for each response.",
        ))
    
    # Priority 3: Market exploration if low saved jobs
    if saved_jobs < 3:
        recommendations.append(InsightRecommendation(
            title="Research roles in your target market",
            detail="Save at least 5-10 relevant job postings to understand skills and expectations.",
        ))
    elif market < 0.6:
        recommendations.append(InsightRecommendation(
            title="Expand complementary skills",
            detail="Identify top 3 missing skills from saved jobs and build mini-projects to demonstrate them.",
        ))
    
    # Ensure we always have at least 3 recommendations
    if len(recommendations) < 3:
        recommendations.append(InsightRecommendation(
            title="Build a portfolio project",
            detail="Create a showcase project demonstrating end-to-end problem-solving in your domain.",
        ))
    
    return recommendations[:3]  # Return top 3


def _extract_skill_gaps(onboarding: Optional["OnboardingProgress"], user: "User") -> List[str]:
    """Extract skill gaps from onboarding responses and profile"""
    skill_gaps = []
    
    # Default skill gaps based on region
    regional_skills = {
        "Africa": ["Digital transformation", "Mobile-first development", "Infrastructure scaling"],
        "MENA": ["Regional compliance", "Arabic localization", "Payment integration"],
        "Europe": ["GDPR compliance", "Multi-language support", "Accessibility standards"],
        "Asia": ["Scalable architecture", "Cross-platform development", "API design"],
        "North America": ["Cloud infrastructure", "DevOps practices", "Security best practices"],
        "South America": ["Microservices", "Real-time systems", "Data analytics"],
        "Oceania": ["Remote collaboration", "Agile practices", "Cloud native development"],
    }
    
    # Get region-specific skills
    if user.region and user.region.value in regional_skills:
        skill_gaps.extend(regional_skills[user.region.value][:3])
    
    # If onboarding data available, extract from responses
    if onboarding and onboarding.responses:
        story_strengths = onboarding.responses.get("story_strengths", {})
        if story_strengths:
            # Extract skills that were marked as "to improve"
            skills_to_improve = story_strengths.get("skills_to_improve", [])
            if skills_to_improve:
                skill_gaps = skills_to_improve[:3]
    
    # Fallback if no skills identified
    if not skill_gaps:
        skill_gaps = ["Advanced analytics", "Stakeholder storytelling", "System design"]
    
    return skill_gaps[:3]


def _build_weekly_plan(
    user: "User", resume: float, interview: float,
    has_resume: bool, has_interviews: bool,
    onboarding: Optional["OnboardingProgress"]
) -> List[str]:
    """Build a personalized weekly action plan"""
    plan = []
    
    # Task 1: Resume related
    if not has_resume:
        plan.append("Upload your resume for AI-powered analysis and improvement tips.")
    elif resume < 0.7:
        plan.append("Review resume bullet points and align with STAR framework.")
    else:
        plan.append("Refresh resume with your latest achievement and quantified impact.")
    
    # Task 2: Interview related
    if not has_interviews:
        plan.append("Complete a mock interview focused on scenario-based questions.")
    elif interview < 0.7:
        plan.append("Practice 3 behavioral questions using the STAR structure.")
    else:
        plan.append("Record yourself answering a challenging question and review for improvements.")
    
    # Task 3: Market research based on region
    region_name = user.region.value if user.region else "your target region"
    plan.append(f"Research 3 companies in {region_name} and document their key expectations.")
    
    return plan


def _build_summary(
    user: "User", resume: float, interview: float, market: float,
    has_resume: bool, has_interviews: bool
) -> str:
    """Generate a personalized summary based on user's current state"""
    first_name = user.first_name or "there"
    
    if not has_resume and not has_interviews:
        return (
            f"Welcome {first_name}! Start by uploading your resume and completing a mock interview "
            f"to get personalized insights and actionable feedback."
        )
    elif not has_resume:
        return (
            f"Great interview practice, {first_name}! Now upload your resume to get a complete "
            f"career readiness assessment and targeted improvement plan."
        )
    elif not has_interviews:
        return (
            f"Solid resume foundation, {first_name}! Complete a mock interview to assess your "
            f"storytelling skills and get real-time feedback on your responses."
        )
    
    # Both resume and interview completed
    avg_score = (resume + interview + market) / 3
    
    if avg_score >= 0.75:
        return (
            f"Excellent progress, {first_name}! You're demonstrating strong career readiness. "
            f"Focus on refining your storytelling and expanding market-specific skills."
        )
    elif avg_score >= 0.6:
        return (
            f"Good foundation, {first_name}! Continue strengthening your quantified achievements "
            f"and practice scenario-based interview responses for your target region."
        )
    else:
        return (
            f"Keep building momentum, {first_name}! Prioritize concrete achievements in your resume "
            f"and structured storytelling in interviews. You're making progress!"
        )
