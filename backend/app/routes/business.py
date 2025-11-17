"""
Business routes - For managing businesses and business rules
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import Optional, List
from pydantic import BaseModel, Field
from datetime import datetime

from ..database import get_db
from ..models import Business, BusinessRule

router = APIRouter()


# Pydantic models
class BusinessCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=200)
    industry: Optional[str] = None
    description: Optional[str] = None
    email: str
    website: Optional[str] = None
    config: Optional[dict] = {}
    prioritization_weights: Optional[dict] = None


class BusinessResponse(BaseModel):
    id: str
    name: str
    industry: Optional[str]
    email: str
    website: Optional[str]
    api_key: str
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


class BusinessRuleCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=200)
    description: str = Field(..., min_length=10)
    category: str
    rule_text: str
    keywords: Optional[List[str]] = []
    priority_weight: float = Field(default=1.0, ge=0.0, le=10.0)
    is_critical: bool = False


class BusinessRuleResponse(BaseModel):
    id: str
    business_id: str
    name: str
    description: str
    category: str
    priority_weight: float
    is_critical: bool
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


# Business endpoints
@router.post("/create", response_model=BusinessResponse)
async def create_business(
    business_data: BusinessCreate,
    db: AsyncSession = Depends(get_db),
):
    """
    Create a new business account
    """
    # Check if business with email already exists
    query = select(Business).where(Business.email == business_data.email)
    result = await db.execute(query)
    existing = result.scalar_one_or_none()

    if existing:
        raise HTTPException(status_code=400, detail="Business with this email already exists")

    # Create business
    business = Business(
        name=business_data.name,
        industry=business_data.industry,
        description=business_data.description,
        email=business_data.email,
        website=business_data.website,
        config=business_data.config or {},
        prioritization_weights=business_data.prioritization_weights or {
            "business_alignment": 0.4,
            "frequency": 0.3,
            "impact": 0.2,
            "urgency": 0.1,
        },
    )

    db.add(business)
    await db.commit()
    await db.refresh(business)

    return business


@router.get("/{business_id}", response_model=BusinessResponse)
async def get_business(
    business_id: str,
    db: AsyncSession = Depends(get_db),
):
    """
    Get business by ID
    """
    query = select(Business).where(Business.id == business_id)
    result = await db.execute(query)
    business = result.scalar_one_or_none()

    if not business:
        raise HTTPException(status_code=404, detail="Business not found")

    return business


@router.put("/{business_id}/weights")
async def update_prioritization_weights(
    business_id: str,
    weights: dict,
    db: AsyncSession = Depends(get_db),
):
    """
    Update prioritization weights for a business
    """
    query = select(Business).where(Business.id == business_id)
    result = await db.execute(query)
    business = result.scalar_one_or_none()

    if not business:
        raise HTTPException(status_code=404, detail="Business not found")

    # Validate weights
    required_keys = ["business_alignment", "frequency", "impact", "urgency"]
    if not all(key in weights for key in required_keys):
        raise HTTPException(
            status_code=400,
            detail=f"Weights must include: {', '.join(required_keys)}"
        )

    # Validate weights sum to 1.0
    total = sum(weights.values())
    if not (0.99 <= total <= 1.01):  # Allow small floating point errors
        raise HTTPException(
            status_code=400,
            detail=f"Weights must sum to 1.0, got {total}"
        )

    business.prioritization_weights = weights
    await db.commit()

    return {"message": "Weights updated", "weights": weights}


# Business Rules endpoints
@router.post("/{business_id}/rules", response_model=BusinessRuleResponse)
async def create_business_rule(
    business_id: str,
    rule_data: BusinessRuleCreate,
    db: AsyncSession = Depends(get_db),
):
    """
    Create a new business rule
    """
    # Verify business exists
    query = select(Business).where(Business.id == business_id)
    result = await db.execute(query)
    business = result.scalar_one_or_none()

    if not business:
        raise HTTPException(status_code=404, detail="Business not found")

    # Create rule
    rule = BusinessRule(
        business_id=business_id,
        name=rule_data.name,
        description=rule_data.description,
        category=rule_data.category,
        rule_text=rule_data.rule_text,
        keywords=rule_data.keywords or [],
        priority_weight=rule_data.priority_weight,
        is_critical=rule_data.is_critical,
    )

    db.add(rule)
    await db.commit()
    await db.refresh(rule)

    return rule


@router.get("/{business_id}/rules", response_model=List[BusinessRuleResponse])
async def get_business_rules(
    business_id: str,
    active_only: bool = True,
    db: AsyncSession = Depends(get_db),
):
    """
    Get all business rules
    """
    query = select(BusinessRule).where(BusinessRule.business_id == business_id)

    if active_only:
        query = query.where(BusinessRule.is_active == True)

    result = await db.execute(query)
    rules = result.scalars().all()

    return rules


@router.put("/rules/{rule_id}", response_model=BusinessRuleResponse)
async def update_business_rule(
    rule_id: str,
    rule_data: BusinessRuleCreate,
    db: AsyncSession = Depends(get_db),
):
    """
    Update a business rule
    """
    query = select(BusinessRule).where(BusinessRule.id == rule_id)
    result = await db.execute(query)
    rule = result.scalar_one_or_none()

    if not rule:
        raise HTTPException(status_code=404, detail="Rule not found")

    # Update fields
    rule.name = rule_data.name
    rule.description = rule_data.description
    rule.category = rule_data.category
    rule.rule_text = rule_data.rule_text
    rule.keywords = rule_data.keywords
    rule.priority_weight = rule_data.priority_weight
    rule.is_critical = rule_data.is_critical

    await db.commit()
    await db.refresh(rule)

    return rule


@router.delete("/rules/{rule_id}")
async def delete_business_rule(
    rule_id: str,
    db: AsyncSession = Depends(get_db),
):
    """
    Deactivate a business rule (soft delete)
    """
    query = select(BusinessRule).where(BusinessRule.id == rule_id)
    result = await db.execute(query)
    rule = result.scalar_one_or_none()

    if not rule:
        raise HTTPException(status_code=404, detail="Rule not found")

    rule.is_active = False
    await db.commit()

    return {"message": "Rule deactivated"}
