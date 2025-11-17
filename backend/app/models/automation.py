"""
Automation task models
"""
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, JSON, Enum as SQLEnum, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from ..database import Base
import uuid
import enum


class TaskType(str, enum.Enum):
    """Types of automation tasks"""
    CODE_GENERATION = "code_generation"
    LETTER_DRAFT = "letter_draft"
    DATABASE_QUERY = "database_query"
    ACTION_PLAN = "action_plan"
    EMAIL_DRAFT = "email_draft"
    RESPONSE = "response"


class TaskStatus(str, enum.Enum):
    """Status of automation tasks"""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    AWAITING_REVIEW = "awaiting_review"
    APPROVED = "approved"
    REJECTED = "rejected"
    FAILED = "failed"


class AutomationTask(Base):
    """
    AI-generated automation tasks (code, letters, queries, etc.)
    """
    __tablename__ = "automation_tasks"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    feedback_id = Column(String, ForeignKey("feedback.id", ondelete="CASCADE"), nullable=False)

    # Task details
    task_type = Column(SQLEnum(TaskType), nullable=False, index=True)
    title = Column(String, nullable=False)
    description = Column(Text, nullable=True)

    # AI-generated content
    generated_content = Column(Text, nullable=True)
    prompt_used = Column(Text, nullable=True)  # The prompt sent to LLM
    model_used = Column(String, nullable=True)  # Which model generated this

    # For code generation
    code = Column(Text, nullable=True)
    code_language = Column(String, nullable=True)
    code_explanation = Column(Text, nullable=True)
    file_path = Column(String, nullable=True)  # Suggested file path

    # For letters/emails
    letter_content = Column(Text, nullable=True)
    recipient = Column(String, nullable=True)
    subject = Column(String, nullable=True)

    # For database queries
    query = Column(Text, nullable=True)
    query_results = Column(JSON, nullable=True)
    database_name = Column(String, nullable=True)

    # For action plans
    action_steps = Column(JSON, default=[])  # List of steps

    # Context and metadata
    context = Column(JSON, default={})  # Additional context used
    metadata = Column(JSON, default={})

    # Status and review
    status = Column(SQLEnum(TaskStatus), default=TaskStatus.PENDING, index=True)
    requires_approval = Column(Boolean, default=True)
    approved_by = Column(String, nullable=True)
    approved_at = Column(DateTime(timezone=True), nullable=True)
    rejection_reason = Column(Text, nullable=True)

    # Execution
    executed = Column(Boolean, default=False)
    executed_at = Column(DateTime(timezone=True), nullable=True)
    execution_result = Column(JSON, nullable=True)
    error_message = Column(Text, nullable=True)

    # Retry logic
    retry_count = Column(Integer, default=0)
    max_retries = Column(Integer, default=3)

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    completed_at = Column(DateTime(timezone=True), nullable=True)

    # Relationships
    feedback = relationship("Feedback", back_populates="automation_tasks")

    def __repr__(self):
        return f"<AutomationTask {self.task_type} for Feedback {self.feedback_id}>"
