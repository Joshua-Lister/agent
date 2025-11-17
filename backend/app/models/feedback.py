"""
Feedback model
"""
from sqlalchemy import Column, Integer, String, Text, DateTime, Float, ForeignKey, JSON, Enum as SQLEnum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from ..database import Base
import uuid
import enum


class FeedbackCategory(str, enum.Enum):
    """Categories of feedback"""
    SUGGESTION = "suggestion"
    IMPROVEMENT = "improvement"
    COMPLAINT = "complaint"
    BUG_REPORT = "bug_report"
    FEATURE_REQUEST = "feature_request"
    PRODUCT_QUALITY = "product_quality"
    SERVICE_QUALITY = "service_quality"
    OTHER = "other"


class Feedback(Base):
    """
    Customer feedback submissions
    """
    __tablename__ = "feedback"

    # Primary identification
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    business_id = Column(String, ForeignKey("businesses.id", ondelete="CASCADE"), nullable=False)

    # Content submitted by customer
    title = Column(String, nullable=False)
    description = Column(Text, nullable=False)
    category = Column(SQLEnum(FeedbackCategory), nullable=False, index=True)

    # Customer information (optional)
    customer_name = Column(String, nullable=True)
    customer_email = Column(String, nullable=True)
    customer_id = Column(String, nullable=True)  # If business has customer IDs

    # Context
    page_url = Column(String, nullable=True)  # Where feedback was submitted
    user_agent = Column(String, nullable=True)
    metadata = Column(JSON, default={})  # Additional context

    # AI Analysis
    ai_summary = Column(Text, nullable=True)
    ai_category = Column(String, nullable=True)
    sentiment = Column(String, nullable=True)  # positive, negative, neutral
    keywords = Column(JSON, default=[])
    related_rules = Column(JSON, default=[])  # IDs of matching business rules

    # Prioritization
    priority_score = Column(Float, default=0.0, index=True)
    business_alignment_score = Column(Float, default=0.0)
    frequency_score = Column(Float, default=0.0)
    impact_score = Column(Float, default=0.0)
    urgency_score = Column(Float, default=0.0)

    # Frequency tracking
    similar_feedback_count = Column(Integer, default=1)  # How many similar feedback items
    duplicate_of = Column(String, ForeignKey("feedback.id"), nullable=True)

    # Status tracking
    status = Column(String, default="new", index=True)  # new, analyzing, prioritized, in_progress, resolved
    is_software_related = Column(Boolean, default=False)
    requires_code = Column(Boolean, default=False)
    requires_letter = Column(Boolean, default=False)

    # Resolution
    resolution = Column(Text, nullable=True)
    resolved_at = Column(DateTime(timezone=True), nullable=True)

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    business = relationship("Business", back_populates="feedback")
    automation_tasks = relationship("AutomationTask", back_populates="feedback", cascade="all, delete-orphan")
    duplicates = relationship("Feedback", remote_side=[id])

    def __repr__(self):
        return f"<Feedback {self.title[:30]}... (Score: {self.priority_score:.2f})>"
