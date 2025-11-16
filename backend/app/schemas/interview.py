from typing import List, Optional, Dict

from pydantic import BaseModel


class InterviewStartRequest(BaseModel):
    role: str
    region: str


class InterviewQuestion(BaseModel):
    id: str
    question: str
    topic: str
    suggested_time_seconds: int = 90  # Default 90 seconds per question


class InterviewStartResponse(BaseModel):
    session_id: str
    questions: List[InterviewQuestion]


class InterviewAnswerRequest(BaseModel):
    session_id: str
    question_id: str
    answer: str


class CriteriaScores(BaseModel):
    """Detailed scoring breakdown for interview answers."""
    clarity: int  # 0-100
    correctness: int  # 0-100
    relevance: int  # 0-100
    structure: int  # 0-100
    examples: int  # 0-100


class InterviewCritique(BaseModel):
    """AI-powered critique with detailed feedback."""
    overall_score: int  # 0-100 average
    criteria_scores: CriteriaScores
    strengths: List[str]
    weaknesses: List[str]
    actionable_tips: List[str]
    suggested_answer: str


class InterviewFeedback(BaseModel):
    score: float  # For backward compat
    feedback: List[str]
    strengths: List[str]
    improvements: List[str]
    critique: Optional[InterviewCritique] = None


class InterviewAnswerResponse(BaseModel):
    question_id: str
    feedback: InterviewFeedback
    follow_up_question: Optional[str] = None
    critique: Optional[InterviewCritique] = None


class InterviewStreamEvent(BaseModel):
    event: str
    data: str


class InterviewTranscript(BaseModel):
    """Multi-turn interview transcript."""
    session_id: str
    role: str
    region: str
    questions: List[InterviewQuestion]
    answers: Dict[str, str]  # question_id -> answer_text
    critiques: Dict[str, InterviewCritique]  # question_id -> critique
    created_at: str
    completed_at: Optional[str] = None
    overall_score: Optional[float] = None


# ============================================================================
# CHAT-BASED INTERVIEW MODELS (NEW)
# ============================================================================

class ChatMessage(BaseModel):
    """A message in the interview conversation."""
    type: str  # "question", "answer", "feedback", "result"
    role: str  # "interviewer" or "candidate"
    content: str
    question_id: Optional[str] = None
    answer: Optional[str] = None
    score: Optional[float] = None
    critique: Optional[InterviewCritique] = None
    timestamp: str


class InterviewAnswerSubmitRequest(BaseModel):
    """Submit answer for current question (async evaluation)."""
    session_id: str
    question_id: str
    answer: str


class InterviewAnswerSubmitResponse(BaseModel):
    """Immediately return next question without waiting for critique."""
    session_id: str
    next_question: Optional[InterviewQuestion] = None
    is_last_question: bool
    questions_remaining: int
    message: str  # "Answer received, generating next question..."


class InterviewProgressUpdate(BaseModel):
    """Progress update from backend (question evaluated)."""
    event_type: str  # "question_evaluated", "critique_ready", "interview_complete"
    question_id: str
    feedback: Optional[InterviewFeedback] = None
    critique: Optional[InterviewCritique] = None
    overall_progress: int  # percentage 0-100


class InterviewResultsResponse(BaseModel):
    """Final results after interview completed."""
    session_id: str
    total_questions: int
    completed_questions: int
    overall_score: float
    messages: List[ChatMessage]
    critiques: Dict[str, InterviewCritique]  # question_id -> critique
    average_score_by_criteria: Dict[str, float]  # "clarity" -> avg
    strengths: List[str]
    weaknesses: List[str]
    recommendations: List[str]
