"""
Integration models for connecting to external databases and APIs
"""
from sqlalchemy import Column, String, Text, DateTime, ForeignKey, JSON, Enum as SQLEnum, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from ..database import Base
import uuid
import enum


class IntegrationType(str, enum.Enum):
    """Types of integrations"""
    DATABASE = "database"  # PostgreSQL, MySQL, etc.
    REST_API = "rest_api"
    GRAPHQL = "graphql"
    WEBHOOK = "webhook"
    FILE_STORAGE = "file_storage"
    CRM = "crm"  # Salesforce, HubSpot, etc.
    ERP = "erp"  # SAP, Oracle, etc.
    CUSTOM = "custom"


class Integration(Base):
    """
    External system integrations for businesses
    """
    __tablename__ = "integrations"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    business_id = Column(String, ForeignKey("businesses.id", ondelete="CASCADE"), nullable=False)

    # Integration details
    name = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    integration_type = Column(SQLEnum(IntegrationType), nullable=False)

    # Connection details (encrypted in production)
    connection_string = Column(Text, nullable=True)  # For databases
    api_endpoint = Column(String, nullable=True)  # For APIs
    api_key = Column(String, nullable=True)  # API authentication
    credentials = Column(JSON, default={})  # Other credentials (should be encrypted)

    # Configuration
    config = Column(JSON, default={})  # Type-specific configuration
    headers = Column(JSON, default={})  # For API requests
    query_templates = Column(JSON, default={})  # Pre-defined queries

    # Usage tracking
    last_used = Column(DateTime(timezone=True), nullable=True)
    total_queries = Column(Integer, default=0)
    failed_queries = Column(Integer, default=0)

    # Status
    is_active = Column(Boolean, default=True)
    is_verified = Column(Boolean, default=False)  # Connection tested successfully
    last_error = Column(Text, nullable=True)

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    business = relationship("Business", back_populates="integrations")

    def __repr__(self):
        return f"<Integration {self.name} ({self.integration_type})>"
