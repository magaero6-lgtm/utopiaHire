"""
Background task queue for async interview evaluation.
Evaluates and critiques answers while frontend loads next question.
"""
from __future__ import annotations

import asyncio
import json
from dataclasses import dataclass, field
from datetime import datetime
from typing import Callable, Dict, List, Optional

from .critique_service import critique_answer_with_ai
from .interview_service import evaluate_answer_async


@dataclass
class EvaluationTask:
    """A background evaluation task."""
    task_id: str
    session_id: str
    question_id: str
    question_text: str
    answer: str
    topic: str
    created_at: str
    completed_at: Optional[str] = None
    feedback: Optional[Dict] = None
    critique: Optional[Dict] = None
    status: str = "pending"  # pending, processing, completed, failed
    error: Optional[str] = None


class EvaluationQueue:
    """
    Manages async evaluation tasks.
    Evaluates answers in background while user continues interview.
    """

    def __init__(self):
        self.tasks: Dict[str, EvaluationTask] = {}
        self.session_tasks: Dict[str, List[str]] = {}  # session_id -> [task_ids]
        self.callbacks: Dict[str, List[Callable]] = {}  # session_id -> [callbacks]

    async def add_task(
        self,
        session_id: str,
        question_id: str,
        question_text: str,
        answer: str,
        topic: str,
    ) -> str:
        """Add a new evaluation task and start processing."""
        import uuid

        task_id = str(uuid.uuid4())
        task = EvaluationTask(
            task_id=task_id,
            session_id=session_id,
            question_id=question_id,
            question_text=question_text,
            answer=answer,
            topic=topic,
            created_at=datetime.utcnow().isoformat(),
        )

        self.tasks[task_id] = task
        if session_id not in self.session_tasks:
            self.session_tasks[session_id] = []
        self.session_tasks[session_id].append(task_id)

        # Start processing in background
        asyncio.create_task(self._process_task(task_id))

        return task_id

    async def _process_task(self, task_id: str) -> None:
        """Process a single evaluation task."""
        task = self.tasks.get(task_id)
        if not task:
            return

        try:
            task.status = "processing"

            # Generate heuristic feedback
            from ..schemas.interview import InterviewQuestion

            question = InterviewQuestion(
                id=task.question_id,
                question=task.question_text,
                topic=task.topic,
                suggested_time_seconds=90,
            )

            feedback = await evaluate_answer_async(task.answer, question)
            task.feedback = {
                "score": feedback.score,
                "feedback": feedback.feedback,
                "strengths": feedback.strengths,
                "improvements": feedback.improvements,
            }

            # Generate AI critique (optional, non-blocking)
            if task.answer.strip():
                try:
                    critique_dict = await critique_answer_with_ai(
                        task.question_text, task.answer, task.topic
                    )
                    task.critique = critique_dict
                except Exception as e:
                    task.error = f"Critique generation failed: {str(e)}"

            task.status = "completed"
            task.completed_at = datetime.utcnow().isoformat()

            # Trigger callbacks
            await self._trigger_callbacks(task.session_id, task_id)

        except Exception as e:
            task.status = "failed"
            task.error = str(e)
            task.completed_at = datetime.utcnow().isoformat()
            await self._trigger_callbacks(task.session_id, task_id)

    async def _trigger_callbacks(self, session_id: str, task_id: str) -> None:
        """Call registered callbacks when task completes."""
        callbacks = self.callbacks.get(session_id, [])
        for callback in callbacks:
            try:
                if asyncio.iscoroutinefunction(callback):
                    await callback(task_id)
                else:
                    callback(task_id)
            except Exception:
                pass  # Silently ignore callback errors

    def get_task(self, task_id: str) -> Optional[EvaluationTask]:
        """Get task status and results."""
        return self.tasks.get(task_id)

    def get_session_tasks(self, session_id: str) -> List[EvaluationTask]:
        """Get all tasks for a session."""
        task_ids = self.session_tasks.get(session_id, [])
        return [self.tasks[tid] for tid in task_ids if tid in self.tasks]

    def get_completed_tasks(self, session_id: str) -> List[EvaluationTask]:
        """Get only completed tasks."""
        return [t for t in self.get_session_tasks(session_id) if t.status == "completed"]

    def get_pending_tasks(self, session_id: str) -> List[EvaluationTask]:
        """Get pending/processing tasks."""
        return [t for t in self.get_session_tasks(session_id) if t.status != "completed"]

    def register_callback(self, session_id: str, callback: Callable) -> None:
        """Register callback for task completion."""
        if session_id not in self.callbacks:
            self.callbacks[session_id] = []
        self.callbacks[session_id].append(callback)

    def clear_session(self, session_id: str) -> None:
        """Clear all tasks for a session."""
        task_ids = self.session_tasks.get(session_id, [])
        for task_id in task_ids:
            if task_id in self.tasks:
                del self.tasks[task_id]
        if session_id in self.session_tasks:
            del self.session_tasks[session_id]
        if session_id in self.callbacks:
            del self.callbacks[session_id]

    def get_session_progress(self, session_id: str, total_questions: int) -> Dict:
        """Get session evaluation progress."""
        tasks = self.get_session_tasks(session_id)
        completed = len(self.get_completed_tasks(session_id))
        pending = len(self.get_pending_tasks(session_id))

        return {
            "total_questions": total_questions,
            "answers_submitted": len(tasks),
            "evaluations_completed": completed,
            "evaluations_pending": pending,
            "progress_percent": int((completed / max(len(tasks), 1)) * 100) if tasks else 0,
        }


# Global queue instance
evaluation_queue = EvaluationQueue()
