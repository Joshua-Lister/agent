"""
Automation routes - For managing automation tasks
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from typing import Optional, List
from pydantic import BaseModel
from datetime import datetime

from ..database import get_db
from ..models import AutomationTask, TaskType, TaskStatus
from ..core.automation_service import automation_service

router = APIRouter()


# Pydantic models
class AutomationTaskResponse(BaseModel):
    id: str
    feedback_id: str
    task_type: str
    title: str
    status: str
    requires_approval: bool
    code: Optional[str] = None
    letter_content: Optional[str] = None
    action_steps: Optional[list] = None
    created_at: datetime

    class Config:
        from_attributes = True


class TaskApproval(BaseModel):
    approved_by: str


class TaskRejection(BaseModel):
    reason: str


@router.get("/feedback/{feedback_id}/tasks", response_model=List[AutomationTaskResponse])
async def get_feedback_tasks(
    feedback_id: str,
    db: AsyncSession = Depends(get_db),
):
    """
    Get all automation tasks for a feedback item
    """
    query = select(AutomationTask).where(
        AutomationTask.feedback_id == feedback_id
    ).order_by(desc(AutomationTask.created_at))

    result = await db.execute(query)
    tasks = result.scalars().all()

    return tasks


@router.get("/tasks/pending", response_model=List[AutomationTaskResponse])
async def get_pending_tasks(
    business_id: Optional[str] = None,
    task_type: Optional[TaskType] = None,
    skip: int = 0,
    limit: int = 50,
    db: AsyncSession = Depends(get_db),
):
    """
    Get all pending tasks awaiting review
    """
    query = select(AutomationTask).where(
        AutomationTask.status == TaskStatus.AWAITING_REVIEW
    )

    if task_type:
        query = query.where(AutomationTask.task_type == task_type)

    # If business_id provided, filter by business through feedback
    # This would require a join, simplified here
    query = query.order_by(desc(AutomationTask.created_at)).offset(skip).limit(limit)

    result = await db.execute(query)
    tasks = result.scalars().all()

    return tasks


@router.get("/tasks/{task_id}", response_model=AutomationTaskResponse)
async def get_task(
    task_id: str,
    db: AsyncSession = Depends(get_db),
):
    """
    Get a specific automation task
    """
    query = select(AutomationTask).where(AutomationTask.id == task_id)
    result = await db.execute(query)
    task = result.scalar_one_or_none()

    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    return task


@router.post("/tasks/{task_id}/approve")
async def approve_task(
    task_id: str,
    approval: TaskApproval,
    db: AsyncSession = Depends(get_db),
):
    """
    Approve an automation task
    """
    try:
        task = await automation_service.approve_task(
            task_id=task_id,
            approved_by=approval.approved_by,
            db=db,
        )
        return {"message": "Task approved", "task": task}
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.post("/tasks/{task_id}/reject")
async def reject_task(
    task_id: str,
    rejection: TaskRejection,
    db: AsyncSession = Depends(get_db),
):
    """
    Reject an automation task
    """
    try:
        task = await automation_service.reject_task(
            task_id=task_id,
            reason=rejection.reason,
            db=db,
        )
        return {"message": "Task rejected", "task": task}
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.post("/tasks/{task_id}/execute")
async def execute_task(
    task_id: str,
    db: AsyncSession = Depends(get_db),
):
    """
    Execute an approved automation task
    """
    try:
        task = await automation_service.execute_task(
            task_id=task_id,
            db=db,
        )
        return {"message": "Task executed", "task": task}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Execution failed: {str(e)}")
