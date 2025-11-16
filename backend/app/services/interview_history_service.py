from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, Iterable, List, Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..models import InterviewQuestionResult, InterviewSessionRecord


async def ensure_session_record(
    *,
    db: AsyncSession,
    user_id: int,
    session_uid: str,
    role: str,
    region: str,
    total_questions: int,
) -> InterviewSessionRecord:
    record = await db.scalar(
        select(InterviewSessionRecord).where(InterviewSessionRecord.session_uid == session_uid)
    )
    if record:
        record.total_questions = total_questions
        record.role = role
        record.region = region
        return record

    record = InterviewSessionRecord(
        user_id=user_id,
        session_uid=session_uid,
        role=role,
        region=region,
        total_questions=total_questions,
        answered_questions=0,
    )
    db.add(record)
    await db.flush()
    return record


async def upsert_question_results(
    *,
    db: AsyncSession,
    session_record: InterviewSessionRecord,
    question_payloads: Iterable[Dict[str, Any]],
) -> None:
    # Avoid triggering lazy loads (which cause MissingGreenlet with async engine) by querying explicitly
    result_rows = await db.execute(
        select(InterviewQuestionResult).where(
            InterviewQuestionResult.session_id == session_record.id
        )
    )
    # Use unique() because models use joined eager loading on relationships which can duplicate rows
    existing_rows = result_rows.unique().scalars().all()
    existing = {r.question_id: r for r in existing_rows}

    for item in question_payloads:
        question_id = item.get("question_id")
        if not question_id:
            continue
        strengths = item.get("strengths")
        improvements = item.get("improvements")
        feedback = item.get("feedback")
        critique = item.get("critique")
        answer = item.get("answer")

        if question_id in existing:
            record = existing[question_id]
            record.question_text = item.get("question_text", record.question_text)
            record.topic = item.get("topic", record.topic)
            record.score = item.get("score")
            record.feedback = feedback
            record.critique = critique
            record.strengths = strengths
            record.improvements = improvements
            record.answer = answer
        else:
            db.add(
                InterviewQuestionResult(
                    session_id=session_record.id,
                    question_id=question_id,
                    question_text=item.get("question_text", ""),
                    topic=item.get("topic"),
                    score=item.get("score"),
                    feedback=feedback,
                    critique=critique,
                    strengths=strengths,
                    improvements=improvements,
                    answer=answer,
                )
            )

    await db.flush()


async def finalize_session(
    *,
    db: AsyncSession,
    session_record: InterviewSessionRecord,
    answered_questions: int,
    overall_score: Optional[float],
    average_answer_score: Optional[float],
    strengths: List[str],
    improvements: List[str],
    tips: List[str],
) -> InterviewSessionRecord:
    session_record.answered_questions = answered_questions
    session_record.overall_score = overall_score
    session_record.average_answer_score = average_answer_score
    session_record.strengths = strengths or None
    session_record.improvements = improvements or None
    session_record.tips = tips or None
    session_record.completed_at = datetime.utcnow()
    if session_record.started_at:
        session_record.duration_seconds = int(
            (session_record.completed_at - session_record.started_at).total_seconds()
        )
    await db.flush()
    return session_record


async def fetch_history(
    *, db: AsyncSession, user_id: int, limit: int = 50, offset: int = 0
) -> List[InterviewSessionRecord]:
    stmt = (
        select(InterviewSessionRecord)
        .where(InterviewSessionRecord.user_id == user_id)
        .order_by(InterviewSessionRecord.started_at.desc())
        .limit(limit)
        .offset(offset)
    )
    result = await db.execute(stmt)
    return result.scalars().all()
