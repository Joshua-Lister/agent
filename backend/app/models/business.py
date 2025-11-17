"""
Business and BusinessRule models
"""
from sqlalchemy import Column, Integer, String, Text, DateTime, Float, ForeignKey, JSON, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from ..database import Base
import uuid


class Business(Base):
    """
    Represents a business that deploys the feedback agent
    """
    __tablename__ = "businesses"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String, nullable=False, index=True)
    industry = Column(String, nullable=True)
    description = Column(Text, nullable=True)

    # Contact information
    email = Column(String, nullable=False)
    website = Column(String, nullable=True)

    # Configuration
    config = Column(JSON, default={})
    prioritization_weights = Column(JSON, default={
        "business_alignment": 0.4,
        "frequency": 0.3,
        "impact": 0.2,
        "urgency": 0.1
    })

    # API key for widget
    api_key = Column(String, unique=True, nullable=False, default=lambda: str(uuid.uuid4()))

    # Status
    is_active = Column(Boolean, default=True)

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    rules = relationship("BusinessRule", back_populates="business", cascade="all, delete-orphan")
    feedback = relationship("Feedback", back_populates="business", cascade="all, delete-orphan")
    integrations = relationship("Integration", back_populates="business", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Business {self.name}>"


class BusinessRule(Base):
    """
    Business requirements, standards, and rules for prioritization
    """
    __tablename__ = "business_rules"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    business_id = Column(String, ForeignKey("businesses.id", ondelete="CASCADE"), nullable=False)

    # Rule details
    name = Column(String, nullable=False)
    description = Column(Text, nullable=False)
    category = Column(String, nullable=False, index=True)  # e.g., "quality", "performance", "compliance"

    # Rule content
    rule_text = Column(Text, nullable=False)  # Natural language description
    keywords = Column(JSON, default=[])  # Keywords to match against

    # Priority settings
    priority_weight = Column(Float, default=1.0)  # How important is this rule?
    is_critical = Column(Boolean, default=False)  # Critical rules get immediate attention

    # Status
    is_active = Column(Boolean, default=True)

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    business = relationship("Business", back_populates="rules")

    def __repr__(self):
        return f"<BusinessRule {self.name} for {self.business_id}>"
