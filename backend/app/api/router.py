from fastapi import APIRouter

from . import (
	ai,
	auth,
	footprint,
	health,
	insights,
	interview,
	jobs,
	onboarding,
	profile,
	projects,
	resume,
	saved_jobs,
	saved_projects,
	settings,
	user,
)

api_router = APIRouter(prefix="/api")

api_router.include_router(health.router)
api_router.include_router(auth.router)
api_router.include_router(resume.router)
api_router.include_router(jobs.router)
api_router.include_router(interview.router)
api_router.include_router(footprint.router)
api_router.include_router(insights.router)
api_router.include_router(projects.router)
api_router.include_router(profile.router)
api_router.include_router(settings.router)
api_router.include_router(saved_jobs.router)
api_router.include_router(saved_projects.router)
api_router.include_router(ai.router)
api_router.include_router(onboarding.router)
api_router.include_router(user.router)
