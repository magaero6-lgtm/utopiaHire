"""
Resume Feedback Model

Tracks user feedback on AI resume suggestions.
Enables learning which suggestions are helpful and improving prompts.
"""
from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import TYPE_CHECKING, Optional

from sqlalchemy import (
    Boolean,
    DateTime,
    Enum as SQLEnum,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..db.base_class import Base

if TYPE_CHECKING:
    from .user import User
    from .resume import ResumeHistory


class SuggestionType(str, Enum):
    """Types of AI suggestions"""
    IMPROVEMENT_TIP = "improvement_tip"
    RISK_FLAG = "risk_flag"
    SKILL_HIGHLIGHT = "skill_highlight"
    FORMATTING = "formatting"
    CONTENT = "content"
    OTHER = "other"


class ResumeFeedback(Base):
    """
    User feedback on AI resume suggestions.
    
    Purpose:
    - Track which suggestions users find helpful
    - Identify which suggestions lead to action
    - A/B test different prompts
    - Improve AI accuracy over time
    
    Example Analytics:
    - "85% of users found 'add metrics' suggestions helpful"
    - "Only 30% acted on 'formatting' suggestions"
    - "Senior users prefer different tips than juniors"
    """
    __tablename__ = "resume_feedback"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    
    # Foreign Keys
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    resume_id: Mapped[int] = mapped_column(
        ForeignKey("resume_history.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    
    # Suggestion Details
    suggestion_type: Mapped[SuggestionType] = mapped_column(
        SQLEnum(SuggestionType, name="suggestion_type_enum"),
        nullable=False,
        index=True,
        comment="Type of AI suggestion"
    )
    suggestion_text: Mapped[str] = mapped_column(
        Text,
        nullable=False,
        comment="The actual suggestion shown to user"
    )
    
    # Feedback
    was_helpful: Mapped[Optional[bool]] = mapped_column(
        Boolean,
        nullable=True,
        comment="Did user find this helpful? (thumbs up/down)"
    )
    was_implemented: Mapped[Optional[bool]] = mapped_column(
        Boolean,
        nullable=True,
        comment="Did user act on this suggestion?"
    )
    user_comment: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True,
        comment="Optional user comment/reason"
    )
    
    # Metadata
    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
        nullable=False
    )
    feedback_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime,
        nullable=True,
        comment="When user provided feedback"
    )
    
    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="resume_feedback")
    resume: Mapped["ResumeHistory"] = relationship("ResumeHistory", back_populates="feedback")
    
    def mark_helpful(self, helpful: bool, comment: Optional[str] = None):
        """Mark suggestion as helpful or not"""
        self.was_helpful = helpful
        self.user_comment = comment
        self.feedback_at = datetime.utcnow()
    
    def mark_implemented(self, implemented: bool):
        """Mark whether user acted on suggestion"""
        self.was_implemented = implemented
        if implemented and self.feedback_at is None:
            self.feedback_at = datetime.utcnow()
    
    def __repr__(self) -> str:
        return (
            f"ResumeFeedback(id={self.id}, user_id={self.user_id}, "
            f"type={self.suggestion_type}, helpful={self.was_helpful})"
        )
