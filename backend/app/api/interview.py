from __future__ import annotations

import asyncio
import json
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.responses import StreamingResponse
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession

from ..api.deps import get_current_user, get_current_user_id
from ..core.config import get_settings
from ..db.session import get_db, AsyncSessionLocal
from ..models import User, OnboardingProgress
from ..schemas.interview import (
    InterviewAnswerRequest,
    InterviewAnswerResponse,
    InterviewAnswerSubmitRequest,
    InterviewAnswerSubmitResponse,
    InterviewCritique,
    InterviewProgressUpdate,
    InterviewResultsResponse,
    InterviewStartRequest,
    InterviewStartResponse,
)
from ..services.critique_service import critique_answer_with_ai
from ..services.evaluation_queue import evaluation_queue
from ..services.interview_service import evaluate_answer_async, registry
from ..services.interview_history_service import (
    ensure_session_record,
    upsert_question_results,
    finalize_session,
)
from sqlalchemy.exc import DBAPIError

router = APIRouter(prefix="/interview", tags=["interview"])
settings = get_settings()


@router.post("/start", response_model=InterviewStartResponse)
async def start_interview(
    payload: InterviewStartRequest,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db),
) -> InterviewStartResponse:
    """
    Start interview session with personalized questions.
    
    Uses user context (target role, experience level, key strengths) from 
    UserProfile and FairLaunch Pathway to generate highly relevant interview 
    questions tailored to the user's actual occupation and experience.
    """
    # Validate role input
    if not payload.role or len(payload.role.strip()) < 2:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Please provide a valid role (minimum 2 characters)"
        )
    
    try:
        interview_session = await registry.create_session(
            payload.role.strip(),
            payload.region or current_user.region.value,
            user_id=current_user.id,
            db=session
        )
    except ValueError as e:
        # Surface AI-required failures as 503 Service Unavailable with a clear message
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(e))
    
    # Track session start time
    if not hasattr(registry, 'session_start_times'):
        registry.session_start_times = {}
    registry.session_start_times[interview_session.session_id] = datetime.utcnow()
    
    # Persist session + questions immediately for incremental history
    try:
        db_record = await ensure_session_record(
            db=session,
            user_id=current_user.id,
            session_uid=interview_session.session_id,
            role=interview_session.role,
            region=interview_session.region,
            total_questions=len(interview_session.questions),
        )
        await upsert_question_results(
            db=session,
            session_record=db_record,
            question_payloads=[
                {
                    "question_id": q.id,
                    "question_text": q.question,
                    "topic": q.topic,
                }
                for q in interview_session.questions
            ],
        )
        await session.commit()
    except DBAPIError:
        await session.rollback()
        db_record = await ensure_session_record(
            db=session,
            user_id=current_user.id,
            session_uid=interview_session.session_id,
            role=interview_session.role,
            region=interview_session.region,
            total_questions=len(interview_session.questions),
        )
        await upsert_question_results(
            db=session,
            session_record=db_record,
            question_payloads=[
                {
                    "question_id": q.id,
                    "question_text": q.question,
                    "topic": q.topic,
                }
                for q in interview_session.questions
            ],
        )
        await session.commit()

    # Register callback to persist evaluations as they complete
    async def _on_eval_complete(task_id: str):
        task = evaluation_queue.get_task(task_id)
        if not task:
            return
        # Map critique keys where needed
        strengths = None
        improvements = None
        score = None
        feedback = task.feedback
        critique = task.critique
        if critique:
            strengths = critique.get("strengths")
            improvements = critique.get("weaknesses")
            score = critique.get("overall_score")

        async with AsyncSessionLocal() as dbsess:
            record = await ensure_session_record(
                db=dbsess,
                user_id=current_user.id,
                session_uid=interview_session.session_id,
                role=interview_session.role,
                region=interview_session.region,
                total_questions=len(interview_session.questions),
            )
            await upsert_question_results(
                db=dbsess,
                session_record=record,
                question_payloads=[
                    {
                        "question_id": task.question_id,
                        "question_text": task.question_text,
                        "topic": task.topic,
                        "answer": task.answer,
                        "score": score,
                        "feedback": feedback,
                        "critique": critique,
                        "strengths": strengths,
                        "improvements": improvements,
                    }
                ],
            )
            await dbsess.commit()

    evaluation_queue.register_callback(interview_session.session_id, _on_eval_complete)

    return InterviewStartResponse(
        session_id=interview_session.session_id,
        questions=interview_session.questions
    )


@router.post("/answer", response_model=InterviewAnswerSubmitResponse)
async def answer_question(
    payload: InterviewAnswerRequest,
    current_user: User = Depends(get_current_user),
    db_session: AsyncSession = Depends(get_db),
) -> InterviewAnswerSubmitResponse:
    session = registry.get_session(payload.session_id)
    if not session:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Session not found")

    question = next((q for q in session.questions if q.id == payload.question_id), None)
    if not question:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Question not found")

    feedback = await evaluate_answer_async(payload.answer, question)
    session.answers[payload.question_id] = payload.answer

    # Attempt to generate AI critique
    critique = None
    if payload.answer.strip():  # Only critique non-empty answers
        try:
            critique_dict = await critique_answer_with_ai(
                question.question, payload.answer, question.topic
            )
            critique = InterviewCritique(**critique_dict)
        except Exception:
            # Silently fail; critique is optional
            pass

    follow_up = None
    if feedback.score < 0.5:
        follow_up = "Share a second example that demonstrates resilience."

    return InterviewAnswerResponse(
        question_id=payload.question_id,
        feedback=feedback,
        follow_up_question=follow_up,
        critique=critique,
    )


# ============================================================================
# NEW: ASYNC CHAT-BASED INTERVIEW ENDPOINTS
# ============================================================================


@router.post("/answer/async", response_model=InterviewAnswerSubmitResponse)
async def submit_answer_async(
    payload: InterviewAnswerSubmitRequest,
    current_user: User = Depends(get_current_user),
    db_session: AsyncSession = Depends(get_db),
) -> InterviewAnswerSubmitResponse:
    """
    Submit answer and immediately get next question (async evaluation).
    
    Backend will evaluate this answer in the background while user continues.
    This creates a chat-like experience where the conversation flows naturally.
    """
    session = registry.get_session(payload.session_id)
    if not session:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Session not found")

    # Find current question
    question = next((q for q in session.questions if q.id == payload.question_id), None)
    if not question:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Question not found")

    # Store answer (allow empty answers - user may skip)
    answer_text = payload.answer if payload.answer and payload.answer.strip() else "(No response provided)"
    session.answers[payload.question_id] = answer_text

    # Persist the answer immediately
    try:
        record = await ensure_session_record(
            db=db_session,
            user_id=current_user.id,
            session_uid=payload.session_id,
            role=session.role,
            region=session.region,
            total_questions=len(session.questions),
        )
        await upsert_question_results(
            db=db_session,
            session_record=record,
            question_payloads=[
                {
                    "question_id": question.id,
                    "question_text": question.question,
                    "topic": question.topic,
                    "answer": answer_text,
                }
            ],
        )
        await db_session.commit()
    except DBAPIError:
        await db_session.rollback()
        try:
            record = await ensure_session_record(
                db=db_session,
                user_id=current_user.id,
                session_uid=payload.session_id,
                role=session.role,
                region=session.region,
                total_questions=len(session.questions),
            )
            await upsert_question_results(
                db=db_session,
                session_record=record,
                question_payloads=[
                    {
                        "question_id": question.id,
                        "question_text": question.question,
                        "topic": question.topic,
                        "answer": answer_text,
                    }
                ],
            )
            await db_session.commit()
        except Exception:
            pass

    # Start async evaluation in background (don't wait for results)
    # Only evaluate if answer is non-empty
    if payload.answer and payload.answer.strip():
        await evaluation_queue.add_task(
            session_id=payload.session_id,
            question_id=payload.question_id,
            question_text=question.question,
            answer=payload.answer,
            topic=question.topic,
        )

    # Next question is produced in background; wait for it
    next_question = None
    try:
        next_question = await registry.get_next_question(payload.session_id)
    except Exception:
        next_question = None

    if next_question:
        # Persist the next question in history immediately
        try:
            record = await ensure_session_record(
                db=db_session,
                user_id=current_user.id,
                session_uid=payload.session_id,
                role=session.role,
                region=session.region,
                total_questions=len(session.questions),
            )
            await upsert_question_results(
                db=db_session,
                session_record=record,
                question_payloads=[
                    {
                        "question_id": next_question.id,
                        "question_text": next_question.question,
                        "topic": next_question.topic,
                    }
                ],
            )
            await db_session.commit()
        except Exception:
            try:
                await db_session.rollback()
            except Exception:
                pass

        questions_remaining = max(session.total_questions - len(session.questions), 0)
        return InterviewAnswerSubmitResponse(
            session_id=payload.session_id,
            next_question=next_question,
            is_last_question=(questions_remaining == 0),
            questions_remaining=questions_remaining,
            message="Answer received! Next question ready.",
        )

    # No more questions: finalize in background and return
    async def _finalize_later():
        try:
            # Wait up to 120s for all evaluations to complete
            timeout = 120
            start = asyncio.get_event_loop().time()
            while evaluation_queue.get_pending_tasks(payload.session_id) and (asyncio.get_event_loop().time() - start) < timeout:
                await asyncio.sleep(0.5)

            # Compute aggregates and finalize session record
            try:
                completed_tasks = evaluation_queue.get_completed_tasks(payload.session_id)
                scores = [t.critique.get('overall_score', 0) for t in completed_tasks if t.critique and t.critique.get('overall_score')]
                avg_score = sum(scores) / len(scores) if scores else None

                strengths, improvements, tips = [], [], []
                for t in completed_tasks:
                    if t.critique:
                        strengths.extend(t.critique.get('strengths', []))
                        improvements.extend(t.critique.get('weaknesses', []))
                        tips.extend(t.critique.get('actionable_tips', []))

                async with AsyncSessionLocal() as _db:
                    record = await ensure_session_record(
                        db=_db,
                        user_id=current_user.id,
                        session_uid=payload.session_id,
                        role=session.role,
                        region=session.region,
                        total_questions=len(session.questions),
                    )
                    await finalize_session(
                        db=_db,
                        session_record=record,
                        answered_questions=len(completed_tasks),
                        overall_score=avg_score,
                        average_answer_score=avg_score,
                        strengths=list(set(strengths))[:10],
                        improvements=list(set(improvements))[:10],
                        tips=list(set(tips))[:10],
                    )
                    await _db.commit()
            except Exception:
                pass
        except Exception:
            pass

    asyncio.create_task(_finalize_later())

    return InterviewAnswerSubmitResponse(
        session_id=payload.session_id,
        next_question=None,
        is_last_question=True,
        questions_remaining=0,
        message="All questions answered! Processing results...",
    )


@router.post("/complete")
async def complete_interview(
    payload: dict,
    current_user: User = Depends(get_current_user),
    db_session: AsyncSession = Depends(get_db),
) -> dict:
    """
    Mark interview session as complete and save to database.
    Called when user finishes all questions.
    """
    session_id = payload.get("session_id")
    if not session_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="session_id is required"
        )
    
    interview_session = registry.get_session(session_id)
    if not interview_session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Session not found"
        )
    
    # Mark session as completed in registry
    completed_at = datetime.utcnow()
    # Calculate duration if start time is available in registry
    start_time = getattr(registry, 'session_start_times', {}).get(session_id, completed_at)
    duration = int((completed_at - start_time).total_seconds())
    
    # Get completed evaluations
    completed_tasks = evaluation_queue.get_completed_tasks(session_id)
    
    # Calculate overall statistics
    scores = [task.critique.get('overall_score', 0) for task in completed_tasks if task.critique and task.critique.get('overall_score')]
    avg_score = sum(scores) / len(scores) if scores else None
    
    # Aggregate strengths and improvements
    all_strengths = []
    all_improvements = []
    all_tips = []
    for task in completed_tasks:
        if task.critique:
            all_strengths.extend(task.critique.get('strengths', []))
            all_improvements.extend(task.critique.get('weaknesses', []))
            all_tips.extend(task.critique.get('actionable_tips', []))
    
    # Upsert into the existing session record and finalize
    record = await ensure_session_record(
        db=db_session,
        user_id=current_user.id,
        session_uid=session_id,
        role=interview_session.role,
        region=interview_session.region,
        total_questions=len(interview_session.questions),
    )

    # Upsert all question results (ensure critiques are saved)
    await upsert_question_results(
        db=db_session,
        session_record=record,
        question_payloads=[
            {
                "question_id": q.id,
                "question_text": q.question,
                "topic": q.topic,
                "answer": interview_session.answers.get(q.id, None),
                "score": (t.critique.get('overall_score') if t and t.critique else None),
                "feedback": (t.feedback if t else None),
                "critique": (t.critique if t else None),
                "strengths": (t.critique.get('strengths', []) if t and t.critique else None),
                "improvements": (t.critique.get('weaknesses', []) if t and t.critique else None),
            }
            for q in interview_session.questions
            for t in [next((ct for ct in completed_tasks if ct.question_id == q.id), None)]
        ],
    )

    await finalize_session(
        db=db_session,
        session_record=record,
        answered_questions=len(completed_tasks),
        overall_score=avg_score,
        average_answer_score=avg_score,
        strengths=list(set(all_strengths))[:10] if all_strengths else [],
        improvements=list(set(all_improvements))[:10] if all_improvements else [],
        tips=list(set(all_tips))[:10] if all_tips else [],
    )

    await db_session.commit()
    
    return {
        "status": "completed",
        "session_id": session_id,
        "database_id": record.id,
        "message": "Interview session completed and saved successfully"
    }


@router.get("/progress/{session_id}")
async def get_interview_progress(
    session_id: str,
    _user_id: int = Depends(get_current_user_id),
) -> dict:
    """Get current evaluation progress (for polling)."""
    session = registry.get_session(session_id)
    if not session:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Session not found")

    progress = evaluation_queue.get_session_progress(session_id, len(session.questions))
    
    # Add completed tasks with results - format for frontend
    completed_tasks = evaluation_queue.get_completed_tasks(session_id)
    completed_evaluations = [
        {
            "question_id": task.question_id,
            "critique_result": task.critique or task.feedback,  # Use critique if available, else feedback
            "feedback": task.feedback,
            "completed_at": task.completed_at,
        }
        for task in completed_tasks
    ]

    return {
        **progress,
        "completed_evaluations": completed_evaluations,
        "pending_tasks": len(evaluation_queue.get_pending_tasks(session_id)),
    }


@router.get("/results/{session_id}", response_model=InterviewResultsResponse)
async def get_interview_results(
    session_id: str,
    _user_id: int = Depends(get_current_user_id),
) -> InterviewResultsResponse:
    """
    Get final results after interview is complete.
    Returns all answers, critiques, and aggregate analysis.
    """
    session = registry.get_session(session_id)
    if not session:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Session not found")

    # Wait for all evaluations to complete (max 30 seconds)
    pending_tasks = evaluation_queue.get_pending_tasks(session_id)
    timeout = 30
    start_time = asyncio.get_event_loop().time()

    while pending_tasks and (asyncio.get_event_loop().time() - start_time) < timeout:
        await asyncio.sleep(0.5)
        pending_tasks = evaluation_queue.get_pending_tasks(session_id)

    # Collect all results
    completed_tasks = evaluation_queue.get_completed_tasks(session_id)
    
    critiques = {}
    overall_scores = []
    criteria_scores = {
        "clarity": [],
        "correctness": [],
        "relevance": [],
        "structure": [],
        "examples": [],
    }

    for task in completed_tasks:
        if task.critique:
            critique = InterviewCritique(**task.critique)
            critiques[task.question_id] = critique
            overall_scores.append(critique.overall_score)
            criteria_scores["clarity"].append(critique.criteria_scores.clarity)
            criteria_scores["correctness"].append(critique.criteria_scores.correctness)
            criteria_scores["relevance"].append(critique.criteria_scores.relevance)
            criteria_scores["structure"].append(critique.criteria_scores.structure)
            criteria_scores["examples"].append(critique.criteria_scores.examples)

    # Calculate averages
    overall_score = sum(overall_scores) / len(overall_scores) if overall_scores else 0
    avg_criteria = {
        k: sum(v) / len(v) if v else 0 for k, v in criteria_scores.items()
    }

    # Aggregate strengths/weaknesses
    all_strengths = []
    all_weaknesses = []
    for task in completed_tasks:
        if task.critique:
            all_strengths.extend(task.critique.get("strengths", []))
            all_weaknesses.extend(task.critique.get("weaknesses", []))

    # Remove duplicates
    all_strengths = list(set(all_strengths))[:5]
    all_weaknesses = list(set(all_weaknesses))[:5]

    # Generate recommendations
    recommendations = []
    if avg_criteria["clarity"] < 70:
        recommendations.append("Focus on clear communication. Practice explaining technical concepts concisely.")
    if avg_criteria["relevance"] < 70:
        recommendations.append("Stay focused on the question. Read carefully before answering.")
    if avg_criteria["structure"] < 70:
        recommendations.append("Organize your thoughts. Use the STAR method: Situation, Task, Action, Result.")
    if overall_score < 60:
        recommendations.append("Practice with more examples. Prepare specific stories from your experience.")

    return InterviewResultsResponse(
        session_id=session_id,
        total_questions=len(session.questions),
        completed_questions=len(completed_tasks),
        overall_score=overall_score,
        messages=[],  # Could populate from transcript if needed
        critiques=critiques,
        average_score_by_criteria=avg_criteria,
        strengths=all_strengths,
        weaknesses=all_weaknesses,
        recommendations=recommendations,
    )


@router.get("/stream")
async def interview_stream(request: Request):
    if not settings.enable_sse:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Streaming disabled")

    async def event_generator():
        counter = 0
        while True:
            if await request.is_disconnected():
                break
            payload = {"timestamp": datetime.utcnow().isoformat(), "status": "listening", "count": counter}
            yield f"event: heartbeat\ndata: {json.dumps(payload)}\n\n"
            counter += 1
            await asyncio.sleep(5)

    return StreamingResponse(event_generator(), media_type="text/event-stream")


@router.get("/history")
async def get_interview_history(
    current_user: User = Depends(get_current_user),
    db_session: AsyncSession = Depends(get_db),
) -> list[dict]:
    """Get user's interview history from database."""
    from ..models.interview import InterviewSessionRecord
    
    # Query user's interview sessions, ordered by most recent first
    result = await db_session.execute(
        select(InterviewSessionRecord)
        .options(selectinload(InterviewSessionRecord.question_results))
        .where(InterviewSessionRecord.user_id == current_user.id)
        .order_by(InterviewSessionRecord.completed_at.desc())
    )
    sessions = result.scalars().all()
    
    # Format for frontend
    history = []
    for session in sessions:
        history.append({
            "id": session.id,
            "session_id": session.session_uid,
            "role": session.role,
            "region": session.region,
            "date": session.completed_at.isoformat() if session.completed_at else session.created_at.isoformat(),
            "started_at": session.started_at.isoformat(),
            "completed_at": session.completed_at.isoformat() if session.completed_at else None,
            "duration_seconds": session.duration_seconds,
            "questions_count": session.total_questions,
            "answered_count": session.answered_questions,
            "evaluation": {
                "score": session.overall_score,
                "average_score": session.average_answer_score,
                "strengths": session.strengths or [],
                "improvements": session.improvements or [],
                "tips": session.tips or []
            },
            "questions": [
                {
                    "id": q.question_id,
                    "question": q.question_text,
                    "topic": q.topic,
                    "answer": q.answer,
                    "score": q.score,
                    "feedback": q.feedback,
                    "critique": q.critique,
                    "strengths": q.strengths or [],
                    "improvements": q.improvements or []
                }
                for q in session.question_results
            ] if session.question_results else []
        })
    
    return history


@router.get("/export/{session_id}")
async def export_interview_session(
    session_id: str,
    current_user: User = Depends(get_current_user),
    db_session: AsyncSession = Depends(get_db),
) -> dict:
    """Export interview session data for download (JSON format)."""
    from ..models.interview import InterviewSessionRecord
    
    # Query the specific session
    result = await db_session.execute(
        select(InterviewSessionRecord)
        .options(selectinload(InterviewSessionRecord.question_results))
        .where(
            InterviewSessionRecord.session_uid == session_id,
            InterviewSessionRecord.user_id == current_user.id
        )
    )
    session_record = result.scalar_one_or_none()
    
    if not session_record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Interview session not found"
        )
    
    # Format comprehensive export data
    export_data = {
        "export_date": datetime.utcnow().isoformat(),
        "user": {
            "name": current_user.full_name,
            "email": current_user.email
        },
        "interview": {
            "session_id": session_record.session_uid,
            "role": session_record.role,
            "region": session_record.region,
            "started_at": session_record.started_at.isoformat(),
            "completed_at": session_record.completed_at.isoformat() if session_record.completed_at else None,
            "duration_minutes": round(session_record.duration_seconds / 60, 1) if session_record.duration_seconds else None,
            "total_questions": session_record.total_questions,
            "answered_questions": session_record.answered_questions
        },
        "performance": {
            "overall_score": session_record.overall_score,
            "average_answer_score": session_record.average_answer_score,
            "strengths": session_record.strengths or [],
            "areas_for_improvement": session_record.improvements or [],
            "actionable_tips": session_record.tips or []
        },
        "questions_and_answers": [
            {
                "question_number": idx + 1,
                "question": q.question_text,
                "topic": q.topic,
                "your_answer": q.answer or "(No response)",
                "score": q.score,
                "feedback": q.feedback,
                "critique": q.critique,
                "strengths": q.strengths or [],
                "improvements": q.improvements or []
            }
            for idx, q in enumerate(session_record.question_results or [])
        ]
    }
    
    return export_data


