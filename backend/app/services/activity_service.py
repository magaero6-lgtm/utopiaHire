"""Service for building user activity feed from actual database events"""
from __future__ import annotations

from datetime import datetime, timedelta
from typing import List, TYPE_CHECKING

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

if TYPE_CHECKING:
    from ..models import User


async def build_recent_activity(user: "User", session: AsyncSession) -> List[str]:
    """Build a list of recent activity items from user's actual database records"""
    from ..models import ResumeHistory, InterviewSessionRecord, SavedJob, Analytics
    
    activities = []
    
    # Get recent resume uploads (last 30 days)
    thirty_days_ago = datetime.utcnow() - timedelta(days=30)
    
    resume_result = await session.execute(
        select(ResumeHistory)
        .where(
            ResumeHistory.user_id == user.id,
            ResumeHistory.created_at >= thirty_days_ago
        )
        .order_by(ResumeHistory.created_at.desc())
        .limit(2)
    )
    resumes = resume_result.scalars().all()
    
    for resume in resumes:
        score_improvement = ""
        if resume.score >= 0.7:
            score_improvement = f" and achieved {int(resume.score * 100)}% score"
        activities.append(
            f"Uploaded resume for analysis{score_improvement}."
        )
    
    # Get completed interview sessions (last 30 days)
    interview_result = await session.execute(
        select(InterviewSessionRecord)
        .where(
            InterviewSessionRecord.user_id == user.id,
            InterviewSessionRecord.completed_at.isnot(None),
            InterviewSessionRecord.completed_at >= thirty_days_ago
        )
        .order_by(InterviewSessionRecord.completed_at.desc())
        .limit(3)
    )
    interviews = interview_result.unique().scalars().all()
    
    for interview in interviews:
        questions = interview.answered_questions
        role = interview.role or "target role"
        score_text = ""
        if interview.overall_score:
            score_text = f" with {int(interview.overall_score * 100)}% average score"
        activities.append(
            f"Completed mock interview for {role} role ({questions} questions{score_text})."
        )
    
    # Get recent saved jobs (last 30 days)
    saved_jobs_result = await session.execute(
        select(SavedJob)
        .where(
            SavedJob.user_id == user.id,
            SavedJob.created_at >= thirty_days_ago
        )
        .order_by(SavedJob.created_at.desc())
        .limit(5)
    )
    saved_jobs = saved_jobs_result.scalars().all()
    
    if saved_jobs:
        # Group by company or summarize
        if len(saved_jobs) >= 3:
            roles_text = f"{len(saved_jobs)} roles"
            activities.append(
                f"Saved {roles_text} aligned with your career goals and target market."
            )
        else:
            for job in saved_jobs[:2]:
                activities.append(
                    f"Saved '{job.title}' role at {job.company}."
                )
    
    # If no activities found, provide encouraging default messages
    if not activities:
        activities = [
            "Created your account and completed initial profile setup.",
            "Ready to start your career journey with AI-powered tools.",
            f"Profile is {int(_calculate_profile_completeness(user) * 100)}% complete.",
        ]
    
    return activities[:5]  # Return up to 5 most recent activities


def _calculate_profile_completeness(user: "User") -> float:
    """Calculate profile completeness percentage"""
    fields = [
        user.first_name, user.last_name, user.location, user.bio,
        user.linkedin, user.github, user.phone
    ]
    filled = sum(1 for f in fields if f)
    return filled / len(fields)
