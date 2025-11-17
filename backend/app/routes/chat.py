"""
Chat routes - Conversational interface for businesses
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List, Dict, Any
from pydantic import BaseModel
from datetime import datetime

from ..database import get_db
from ..models import Business, BusinessRule, Feedback
from ..core.llm_service import llm_service
from ..core.prioritization_service import prioritization_service

router = APIRouter()


class ChatMessage(BaseModel):
    role: str  # "user" or "assistant"
    content: str
    timestamp: datetime = None

    class Config:
        from_attributes = True


class ChatRequest(BaseModel):
    business_id: str
    message: str
    conversation_history: List[ChatMessage] = []


class ChatResponse(BaseModel):
    response: str
    actions_taken: List[Dict[str, Any]] = []
    suggestions: List[str] = []


@router.post("/message", response_model=ChatResponse)
async def chat_with_agent(
    request: ChatRequest,
    db: AsyncSession = Depends(get_db),
):
    """
    Conversational interface for businesses to interact with the agent

    Businesses can:
    - Ask questions about their feedback
    - Configure business rules
    - Request priority recalculations
    - Get insights and recommendations
    """
    # Verify business exists
    query = select(Business).where(Business.id == request.business_id)
    result = await db.execute(query)
    business = result.scalar_one_or_none()

    if not business:
        raise HTTPException(status_code=404, detail="Business not found")

    # Get business context
    rules_query = select(BusinessRule).where(
        BusinessRule.business_id == request.business_id,
        BusinessRule.is_active == True,
    )
    rules_result = await db.execute(rules_query)
    business_rules = rules_result.scalars().all()

    feedback_query = select(Feedback).where(
        Feedback.business_id == request.business_id
    ).limit(5)
    feedback_result = await db.execute(feedback_query)
    recent_feedback = feedback_result.scalars().all()

    # Build context for LLM
    context = f"""You are a business feedback management assistant for {business.name}.

Business Context:
- Industry: {business.industry or 'Not specified'}
- Description: {business.description or 'Not provided'}
- Active Business Rules: {len(business_rules)}
- Total Feedback Items: {len(recent_feedback)}

Business Rules:
"""
    for rule in business_rules[:5]:  # Top 5 rules
        context += f"- {rule.name}: {rule.description}\n"

    context += f"\nRecent Feedback Summary:\n"
    for feedback in recent_feedback[:5]:
        context += f"- [{feedback.category.value}] {feedback.title} (Priority: {feedback.priority_score:.1f})\n"

    # Prepare conversation
    conversation = []
    for msg in request.conversation_history[-5:]:  # Keep last 5 messages
        conversation.append({
            "role": msg.role,
            "content": msg.content
        })

    # Add current message
    user_message = request.message

    # Detect intent and take actions
    actions_taken = []
    suggestions = []

    # Check if user wants to recalculate priorities
    if any(keyword in user_message.lower() for keyword in ["recalculate", "update priorities", "refresh"]):
        try:
            await prioritization_service.update_feedback_priorities(
                business_id=request.business_id,
                db=db,
                weights=business.prioritization_weights,
            )
            actions_taken.append({
                "action": "recalculate_priorities",
                "status": "completed",
                "message": "Recalculated priorities for all feedback"
            })
        except Exception as e:
            actions_taken.append({
                "action": "recalculate_priorities",
                "status": "failed",
                "message": str(e)
            })

    # Check if user wants to create a business rule
    if any(keyword in user_message.lower() for keyword in ["add rule", "create rule", "new rule"]):
        suggestions.append("To create a new business rule, please provide: rule name, category, description, and keywords")

    # Check if user wants statistics
    if any(keyword in user_message.lower() for keyword in ["stats", "statistics", "summary", "overview"]):
        suggestions.append("Use the dashboard to view detailed statistics and trends")

    # Build system prompt
    system_prompt = f"""{context}

You are helping the business owner manage their customer feedback.

Available Actions:
1. Answer questions about feedback, rules, and priorities
2. Provide recommendations for improving feedback management
3. Explain how the prioritization system works
4. Suggest new business rules based on feedback patterns
5. Help interpret feedback trends and insights

Guidelines:
- Be concise and actionable
- Provide specific insights based on the business context
- Suggest concrete next steps when appropriate
- Explain technical concepts in business-friendly language

If the user wants to perform an action (like creating a rule or updating settings), acknowledge it and guide them on next steps."""

    # Generate response using LLM
    try:
        # Build full prompt
        full_prompt = user_message

        response = await llm_service.generate(
            prompt=full_prompt,
            system_prompt=system_prompt,
            max_tokens=1000,
            temperature=0.7,
        )

        return ChatResponse(
            response=response,
            actions_taken=actions_taken,
            suggestions=suggestions,
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating response: {str(e)}")


@router.post("/quick-insight")
async def get_quick_insight(
    business_id: str,
    db: AsyncSession = Depends(get_db),
):
    """
    Get a quick AI-generated insight about the business's feedback
    """
    # Get business
    query = select(Business).where(Business.id == business_id)
    result = await db.execute(query)
    business = result.scalar_one_or_none()

    if not business:
        raise HTTPException(status_code=404, detail="Business not found")

    # Get recent high-priority feedback
    feedback_query = select(Feedback).where(
        Feedback.business_id == business_id,
        Feedback.status != "resolved",
    ).order_by(Feedback.priority_score.desc()).limit(10)
    feedback_result = await db.execute(feedback_query)
    top_feedback = feedback_result.scalars().all()

    if not top_feedback:
        return {
            "insight": "No pending feedback at the moment. Great job staying on top of customer input!",
            "action_items": []
        }

    # Prepare feedback summary for LLM
    feedback_summary = "\n".join([
        f"- [{f.category.value}] {f.title} (Priority: {f.priority_score:.1f}, Sentiment: {f.sentiment})"
        for f in top_feedback
    ])

    system_prompt = """You are a business analyst. Analyze the top priority customer feedback and provide:
1. A brief insight (2-3 sentences) about patterns or key themes
2. 2-3 concrete action items the business should consider

Keep it concise and actionable."""

    prompt = f"""Analyze this top-priority customer feedback for {business.name}:

{feedback_summary}

Provide a brief insight and actionable recommendations."""

    try:
        response = await llm_service.generate(
            prompt=prompt,
            system_prompt=system_prompt,
            max_tokens=500,
            temperature=0.6,
        )

        # Try to extract action items (simple approach)
        lines = response.split("\n")
        insight_lines = []
        action_items = []

        for line in lines:
            line = line.strip()
            if line and (line.startswith("-") or line.startswith("•") or line[0].isdigit()):
                action_items.append(line.lstrip("-•0123456789. "))
            elif line:
                insight_lines.append(line)

        insight = " ".join(insight_lines) if insight_lines else response

        return {
            "insight": insight,
            "action_items": action_items[:3],  # Top 3
            "feedback_analyzed": len(top_feedback),
        }

    except Exception as e:
        return {
            "insight": f"Unable to generate insight at this time: {str(e)}",
            "action_items": [],
        }
