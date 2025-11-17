"""
Feedback routes - For customer feedback submission and management
"""
from fastapi import APIRouter, Depends, HTTPException, Header
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from typing import Optional, List
from pydantic import BaseModel, Field
from datetime import datetime

from ..database import get_db
from ..models import Feedback, FeedbackCategory, Business, BusinessRule
from ..core.llm_service import llm_service
from ..core.prioritization_service import prioritization_service
from ..core.automation_service import automation_service

router = APIRouter()


# Pydantic models for requests/responses
class FeedbackCreate(BaseModel):
    title: str = Field(..., min_length=5, max_length=200)
    description: str = Field(..., min_length=10)
    category: FeedbackCategory
    customer_name: Optional[str] = None
    customer_email: Optional[str] = None
    page_url: Optional[str] = None
    metadata: Optional[dict] = {}


class FeedbackResponse(BaseModel):
    id: str
    title: str
    description: str
    category: str
    priority_score: float
    status: str
    created_at: datetime

    class Config:
        from_attributes = True


@router.post("/submit", response_model=FeedbackResponse)
async def submit_feedback(
    feedback_data: FeedbackCreate,
    x_api_key: str = Header(..., alias="X-API-Key"),
    db: AsyncSession = Depends(get_db),
):
    """
    Submit customer feedback (called by the widget)
    """
    # Verify API key and get business
    query = select(Business).where(
        Business.api_key == x_api_key,
        Business.is_active == True,
    )
    result = await db.execute(query)
    business = result.scalar_one_or_none()

    if not business:
        raise HTTPException(status_code=401, detail="Invalid API key")

    # Create feedback entry
    feedback = Feedback(
        business_id=business.id,
        title=feedback_data.title,
        description=feedback_data.description,
        category=feedback_data.category,
        customer_name=feedback_data.customer_name,
        customer_email=feedback_data.customer_email,
        page_url=feedback_data.page_url,
        metadata=feedback_data.metadata or {},
        status="analyzing",
    )

    db.add(feedback)
    await db.flush()  # Get the ID without committing

    # Analyze feedback with AI
    try:
        analysis = await llm_service.analyze_feedback(
            feedback_text=f"{feedback.title}\n\n{feedback.description}",
            business_context=business.description,
        )

        # Update feedback with analysis
        feedback.ai_summary = analysis.get("summary")
        feedback.ai_category = analysis.get("category")
        feedback.sentiment = analysis.get("sentiment")
        feedback.keywords = analysis.get("keywords", [])
        feedback.is_software_related = analysis.get("is_software_related", False)
        feedback.requires_code = analysis.get("requires_code", False)
        feedback.requires_letter = analysis.get("requires_letter", False)

        # Store urgency and impact in metadata
        feedback.metadata["urgency"] = analysis.get("urgency", "medium")
        feedback.metadata["impact_estimate"] = analysis.get("impact_estimate", "medium")

    except Exception as e:
        print(f"Error analyzing feedback: {str(e)}")
        # Continue even if analysis fails

    # Get business rules for prioritization
    rules_query = select(BusinessRule).where(
        BusinessRule.business_id == business.id,
        BusinessRule.is_active == True,
    )
    rules_result = await db.execute(rules_query)
    business_rules = rules_result.scalars().all()

    # Calculate priority score
    try:
        scores = await prioritization_service.calculate_priority_score(
            feedback=feedback,
            business_rules=business_rules,
            db=db,
            weights=business.prioritization_weights,
        )

        feedback.priority_score = scores["priority_score"]
        feedback.business_alignment_score = scores["business_alignment_score"]
        feedback.frequency_score = scores["frequency_score"]
        feedback.impact_score = scores["impact_score"]
        feedback.urgency_score = scores["urgency_score"]

    except Exception as e:
        print(f"Error calculating priority: {str(e)}")
        feedback.priority_score = 50.0  # Default medium priority

    feedback.status = "prioritized"
    await db.commit()
    await db.refresh(feedback)

    # Create automation tasks asynchronously (don't wait)
    try:
        await automation_service.process_feedback(feedback, db)
    except Exception as e:
        print(f"Error creating automation tasks: {str(e)}")

    return feedback


@router.get("/{feedback_id}", response_model=FeedbackResponse)
async def get_feedback(
    feedback_id: str,
    db: AsyncSession = Depends(get_db),
):
    """
    Get feedback by ID
    """
    query = select(Feedback).where(Feedback.id == feedback_id)
    result = await db.execute(query)
    feedback = result.scalar_one_or_none()

    if not feedback:
        raise HTTPException(status_code=404, detail="Feedback not found")

    return feedback


@router.get("/business/{business_id}/all", response_model=List[FeedbackResponse])
async def get_business_feedback(
    business_id: str,
    skip: int = 0,
    limit: int = 50,
    status: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
):
    """
    Get all feedback for a business
    """
    query = select(Feedback).where(Feedback.business_id == business_id)

    if status:
        query = query.where(Feedback.status == status)

    query = query.order_by(desc(Feedback.priority_score)).offset(skip).limit(limit)

    result = await db.execute(query)
    feedback_list = result.scalars().all()

    return feedback_list


@router.put("/{feedback_id}/status")
async def update_feedback_status(
    feedback_id: str,
    status: str,
    resolution: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
):
    """
    Update feedback status
    """
    query = select(Feedback).where(Feedback.id == feedback_id)
    result = await db.execute(query)
    feedback = result.scalar_one_or_none()

    if not feedback:
        raise HTTPException(status_code=404, detail="Feedback not found")

    feedback.status = status

    if resolution:
        feedback.resolution = resolution

    if status == "resolved":
        feedback.resolved_at = datetime.utcnow()

    await db.commit()
    await db.refresh(feedback)

    return {"message": "Status updated", "feedback": feedback}
