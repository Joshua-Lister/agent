"""
Automation Service - Generates and manages automation tasks
"""
from typing import Dict, List, Any, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from datetime import datetime
from ..models import Feedback, AutomationTask, TaskType, TaskStatus, Integration, IntegrationType
from .llm_service import llm_service
import json


class AutomationService:
    """
    Service for creating and managing automated responses to feedback
    """

    async def process_feedback(
        self,
        feedback: Feedback,
        db: AsyncSession,
        auto_execute: bool = False,
    ) -> List[AutomationTask]:
        """
        Process feedback and create appropriate automation tasks

        Returns:
            List of created automation tasks
        """
        tasks = []

        # Determine what kind of automation is needed based on feedback analysis
        if feedback.requires_code:
            code_task = await self.create_code_generation_task(feedback, db)
            if code_task:
                tasks.append(code_task)

        if feedback.requires_letter:
            letter_task = await self.create_letter_draft_task(feedback, db)
            if letter_task:
                tasks.append(letter_task)

        # For product quality issues, query databases for supplier info
        if feedback.category.value == "product_quality":
            db_tasks = await self.create_database_query_tasks(feedback, db)
            tasks.extend(db_tasks)

        # Always create an action plan
        action_plan_task = await self.create_action_plan_task(feedback, db)
        if action_plan_task:
            tasks.append(action_plan_task)

        # Save all tasks
        for task in tasks:
            db.add(task)

        await db.commit()

        # Refresh tasks to get IDs
        for task in tasks:
            await db.refresh(task)

        return tasks

    async def create_code_generation_task(
        self,
        feedback: Feedback,
        db: AsyncSession,
    ) -> Optional[AutomationTask]:
        """
        Create a code generation task
        """
        try:
            # Generate code using LLM
            code_data = await llm_service.generate_code(
                feedback_description=feedback.description,
                context=json.dumps(feedback.metadata) if feedback.metadata else None,
            )

            task = AutomationTask(
                feedback_id=feedback.id,
                task_type=TaskType.CODE_GENERATION,
                title=f"Code fix for: {feedback.title}",
                description=f"Generated code to address the issue: {feedback.description[:200]}",
                code=code_data.get("code"),
                code_language=code_data.get("language"),
                code_explanation=code_data.get("explanation"),
                file_path=code_data.get("file_path"),
                generated_content=json.dumps(code_data),
                model_used=f"{llm_service.provider}:{llm_service.claude_client and 'claude' or llm_service.local_model}",
                status=TaskStatus.AWAITING_REVIEW,
                requires_approval=True,
            )

            return task

        except Exception as e:
            print(f"Error generating code: {str(e)}")
            return None

    async def create_letter_draft_task(
        self,
        feedback: Feedback,
        db: AsyncSession,
    ) -> Optional[AutomationTask]:
        """
        Create a letter draft task
        """
        try:
            # Get context from database if available
            context = await self._gather_context_for_letter(feedback, db)

            # Generate letter using LLM
            letter_data = await llm_service.draft_letter(
                feedback_description=feedback.description,
                context=context,
                recipient=feedback.customer_email or feedback.customer_name,
            )

            task = AutomationTask(
                feedback_id=feedback.id,
                task_type=TaskType.LETTER_DRAFT,
                title=f"Response letter for: {feedback.title}",
                description=f"Draft letter addressing feedback",
                letter_content=letter_data.get("content"),
                subject=letter_data.get("subject"),
                recipient=feedback.customer_email or feedback.customer_name,
                generated_content=json.dumps(letter_data),
                model_used=f"{llm_service.provider}",
                status=TaskStatus.AWAITING_REVIEW,
                requires_approval=True,
            )

            return task

        except Exception as e:
            print(f"Error drafting letter: {str(e)}")
            return None

    async def create_database_query_tasks(
        self,
        feedback: Feedback,
        db: AsyncSession,
    ) -> List[AutomationTask]:
        """
        Create database query tasks to gather relevant information
        (e.g., supplier information for product quality issues)
        """
        tasks = []

        # Get available integrations for this business
        query = select(Integration).where(
            Integration.business_id == feedback.business_id,
            Integration.is_active == True,
            Integration.is_verified == True,
        )
        result = await db.execute(query)
        integrations = result.scalars().all()

        for integration in integrations:
            # For product quality issues, query supplier database
            if integration.integration_type == IntegrationType.DATABASE:
                task = await self._create_supplier_query_task(
                    feedback, integration, db
                )
                if task:
                    tasks.append(task)

        return tasks

    async def _create_supplier_query_task(
        self,
        feedback: Feedback,
        integration: Integration,
        db: AsyncSession,
    ) -> Optional[AutomationTask]:
        """
        Create a task to query supplier information
        """
        try:
            # Extract date from feedback or use creation date
            feedback_date = feedback.created_at

            # Create a query template (this would be executed separately)
            query_template = f"""
            -- Query to find supplier for product on {feedback_date.strftime('%Y-%m-%d')}
            -- This is a template and should be reviewed before execution
            SELECT supplier_name, supplier_contact, delivery_date, product_batch
            FROM suppliers s
            JOIN deliveries d ON s.id = d.supplier_id
            WHERE d.delivery_date <= '{feedback_date.strftime('%Y-%m-%d')}'
            AND d.product_type LIKE '%{feedback.metadata.get("product_type", "product")}%'
            ORDER BY d.delivery_date DESC
            LIMIT 5;
            """

            task = AutomationTask(
                feedback_id=feedback.id,
                task_type=TaskType.DATABASE_QUERY,
                title=f"Query supplier information for {feedback.title}",
                description=f"Find supplier details for product issue on {feedback_date.strftime('%Y-%m-%d')}",
                query=query_template,
                database_name=integration.name,
                context={
                    "integration_id": integration.id,
                    "feedback_date": feedback_date.isoformat(),
                },
                status=TaskStatus.AWAITING_REVIEW,
                requires_approval=True,
            )

            return task

        except Exception as e:
            print(f"Error creating supplier query: {str(e)}")
            return None

    async def create_action_plan_task(
        self,
        feedback: Feedback,
        db: AsyncSession,
    ) -> Optional[AutomationTask]:
        """
        Create an action plan task
        """
        try:
            # Gather feedback analysis
            analysis = {
                "category": feedback.category.value,
                "sentiment": feedback.sentiment,
                "priority_score": feedback.priority_score,
                "is_software_related": feedback.is_software_related,
            }

            # Generate action plan
            action_steps = await llm_service.create_action_plan(
                feedback_description=feedback.description,
                feedback_analysis=analysis,
                context=feedback.metadata,
            )

            task = AutomationTask(
                feedback_id=feedback.id,
                task_type=TaskType.ACTION_PLAN,
                title=f"Action plan for: {feedback.title}",
                description="Comprehensive action plan to address feedback",
                action_steps=action_steps,
                generated_content=json.dumps(action_steps),
                model_used=f"{llm_service.provider}",
                status=TaskStatus.COMPLETED,  # Action plans don't need approval
                requires_approval=False,
            )

            return task

        except Exception as e:
            print(f"Error creating action plan: {str(e)}")
            return None

    async def _gather_context_for_letter(
        self,
        feedback: Feedback,
        db: AsyncSession,
    ) -> Dict[str, Any]:
        """
        Gather additional context for letter generation
        """
        context = {
            "feedback_date": feedback.created_at.strftime("%Y-%m-%d"),
            "category": feedback.category.value,
            "priority": feedback.priority_score,
        }

        # Add customer information if available
        if feedback.customer_name:
            context["customer_name"] = feedback.customer_name

        # Add any metadata
        if feedback.metadata:
            context.update(feedback.metadata)

        return context

    async def approve_task(
        self,
        task_id: str,
        approved_by: str,
        db: AsyncSession,
    ) -> AutomationTask:
        """
        Approve an automation task
        """
        query = select(AutomationTask).where(AutomationTask.id == task_id)
        result = await db.execute(query)
        task = result.scalar_one_or_none()

        if not task:
            raise ValueError(f"Task {task_id} not found")

        task.status = TaskStatus.APPROVED
        task.approved_by = approved_by
        task.approved_at = datetime.utcnow()

        await db.commit()
        await db.refresh(task)

        return task

    async def reject_task(
        self,
        task_id: str,
        reason: str,
        db: AsyncSession,
    ) -> AutomationTask:
        """
        Reject an automation task
        """
        query = select(AutomationTask).where(AutomationTask.id == task_id)
        result = await db.execute(query)
        task = result.scalar_one_or_none()

        if not task:
            raise ValueError(f"Task {task_id} not found")

        task.status = TaskStatus.REJECTED
        task.rejection_reason = reason

        await db.commit()
        await db.refresh(task)

        return task

    async def execute_task(
        self,
        task_id: str,
        db: AsyncSession,
    ) -> AutomationTask:
        """
        Execute an approved automation task
        This is a placeholder - actual execution would depend on task type
        """
        query = select(AutomationTask).where(AutomationTask.id == task_id)
        result = await db.execute(query)
        task = result.scalar_one_or_none()

        if not task:
            raise ValueError(f"Task {task_id} not found")

        if task.status != TaskStatus.APPROVED:
            raise ValueError(f"Task must be approved before execution")

        try:
            # Mark as processing
            task.status = TaskStatus.PROCESSING
            await db.commit()

            # Execute based on type
            if task.task_type == TaskType.CODE_GENERATION:
                # In production, this would integrate with version control
                result = {"status": "Code saved for review"}

            elif task.task_type == TaskType.LETTER_DRAFT:
                # In production, this would send the email
                result = {"status": "Letter queued for sending"}

            elif task.task_type == TaskType.DATABASE_QUERY:
                # In production, this would execute the query
                result = {"status": "Query executed", "rows": []}

            else:
                result = {"status": "Completed"}

            # Mark as completed
            task.executed = True
            task.executed_at = datetime.utcnow()
            task.execution_result = result
            task.status = TaskStatus.COMPLETED
            task.completed_at = datetime.utcnow()

            await db.commit()
            await db.refresh(task)

            return task

        except Exception as e:
            task.status = TaskStatus.FAILED
            task.error_message = str(e)
            await db.commit()
            raise


# Global automation service instance
automation_service = AutomationService()
