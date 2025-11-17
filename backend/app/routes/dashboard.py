"""
Dashboard routes - For business dashboard data and analytics
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, desc
from typing import Dict, Any, List
from pydantic import BaseModel
from datetime import datetime, timedelta

from ..database import get_db
from ..models import Feedback, AutomationTask, BusinessRule, TaskStatus, FeedbackCategory

router = APIRouter()


class DashboardStats(BaseModel):
    total_feedback: int
    new_feedback: int
    in_progress: int
    resolved: int
    avg_priority_score: float
    pending_tasks: int
    feedback_by_category: Dict[str, int]
    recent_feedback: List[Dict[str, Any]]


@router.get("/{business_id}/stats", response_model=DashboardStats)
async def get_dashboard_stats(
    business_id: str,
    days: int = 30,
    db: AsyncSession = Depends(get_db),
):
    """
    Get dashboard statistics for a business
    """
    # Date filter
    since_date = datetime.utcnow() - timedelta(days=days)

    # Total feedback count
    total_query = select(func.count(Feedback.id)).where(
        Feedback.business_id == business_id
    )
    total_result = await db.execute(total_query)
    total_feedback = total_result.scalar() or 0

    # Status counts
    new_query = select(func.count(Feedback.id)).where(
        Feedback.business_id == business_id,
        Feedback.status == "new",
    )
    new_result = await db.execute(new_query)
    new_feedback = new_result.scalar() or 0

    in_progress_query = select(func.count(Feedback.id)).where(
        Feedback.business_id == business_id,
        Feedback.status == "in_progress",
    )
    in_progress_result = await db.execute(in_progress_query)
    in_progress = in_progress_result.scalar() or 0

    resolved_query = select(func.count(Feedback.id)).where(
        Feedback.business_id == business_id,
        Feedback.status == "resolved",
    )
    resolved_result = await db.execute(resolved_query)
    resolved = resolved_result.scalar() or 0

    # Average priority score
    avg_query = select(func.avg(Feedback.priority_score)).where(
        Feedback.business_id == business_id,
        Feedback.status != "resolved",
    )
    avg_result = await db.execute(avg_query)
    avg_priority = avg_result.scalar() or 0.0

    # Pending automation tasks
    pending_tasks_query = select(func.count(AutomationTask.id)).where(
        AutomationTask.status == TaskStatus.AWAITING_REVIEW,
    )
    # Would need join with Feedback to filter by business
    pending_tasks_result = await db.execute(pending_tasks_query)
    pending_tasks = pending_tasks_result.scalar() or 0

    # Feedback by category
    category_stats = {}
    for category in FeedbackCategory:
        cat_query = select(func.count(Feedback.id)).where(
            Feedback.business_id == business_id,
            Feedback.category == category,
        )
        cat_result = await db.execute(cat_query)
        count = cat_result.scalar() or 0
        if count > 0:
            category_stats[category.value] = count

    # Recent feedback
    recent_query = select(Feedback).where(
        Feedback.business_id == business_id
    ).order_by(desc(Feedback.created_at)).limit(10)
    recent_result = await db.execute(recent_query)
    recent_feedback_items = recent_result.scalars().all()

    recent_feedback = [
        {
            "id": item.id,
            "title": item.title,
            "category": item.category.value,
            "priority_score": item.priority_score,
            "status": item.status,
            "created_at": item.created_at.isoformat(),
        }
        for item in recent_feedback_items
    ]

    return DashboardStats(
        total_feedback=total_feedback,
        new_feedback=new_feedback,
        in_progress=in_progress,
        resolved=resolved,
        avg_priority_score=round(float(avg_priority), 2),
        pending_tasks=pending_tasks,
        feedback_by_category=category_stats,
        recent_feedback=recent_feedback,
    )


@router.get("/{business_id}/top-priority")
async def get_top_priority_feedback(
    business_id: str,
    limit: int = 10,
    db: AsyncSession = Depends(get_db),
):
    """
    Get highest priority feedback items
    """
    query = select(Feedback).where(
        Feedback.business_id == business_id,
        Feedback.status != "resolved",
    ).order_by(desc(Feedback.priority_score)).limit(limit)

    result = await db.execute(query)
    feedback_items = result.scalars().all()

    return {
        "items": [
            {
                "id": item.id,
                "title": item.title,
                "description": item.description[:200],
                "category": item.category.value,
                "priority_score": item.priority_score,
                "business_alignment_score": item.business_alignment_score,
                "frequency_score": item.frequency_score,
                "impact_score": item.impact_score,
                "urgency_score": item.urgency_score,
                "status": item.status,
                "created_at": item.created_at.isoformat(),
            }
            for item in feedback_items
        ]
    }


@router.get("/{business_id}/trends")
async def get_feedback_trends(
    business_id: str,
    days: int = 30,
    db: AsyncSession = Depends(get_db),
):
    """
    Get feedback trends over time
    """
    since_date = datetime.utcnow() - timedelta(days=days)

    # This is simplified - in production you'd group by date
    query = select(Feedback).where(
        Feedback.business_id == business_id,
        Feedback.created_at >= since_date,
    ).order_by(Feedback.created_at)

    result = await db.execute(query)
    feedback_items = result.scalars().all()

    # Group by date
    trends = {}
    for item in feedback_items:
        date_key = item.created_at.strftime("%Y-%m-%d")
        if date_key not in trends:
            trends[date_key] = {
                "date": date_key,
                "count": 0,
                "avg_priority": 0.0,
                "categories": {},
            }

        trends[date_key]["count"] += 1

        category = item.category.value
        if category not in trends[date_key]["categories"]:
            trends[date_key]["categories"][category] = 0
        trends[date_key]["categories"][category] += 1

    # Calculate averages
    for date_key in trends:
        date_feedback = [f for f in feedback_items if f.created_at.strftime("%Y-%m-%d") == date_key]
        if date_feedback:
            avg_priority = sum(f.priority_score for f in date_feedback) / len(date_feedback)
            trends[date_key]["avg_priority"] = round(avg_priority, 2)

    return {
        "trends": list(trends.values()),
        "total_days": days,
        "total_feedback": len(feedback_items),
    }
