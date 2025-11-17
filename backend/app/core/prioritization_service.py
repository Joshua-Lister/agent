"""
Prioritization Service - Calculates priority scores for feedback
"""
from typing import Dict, List, Any, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from ..models import Feedback, BusinessRule
from .llm_service import llm_service
import math


class PrioritizationService:
    """
    Service for calculating feedback priority scores based on:
    - Business alignment (how well it matches business rules)
    - Frequency (how often similar feedback appears)
    - Impact (estimated impact on business)
    - Urgency (how quickly it needs attention)
    """

    def __init__(self):
        self.default_weights = {
            "business_alignment": 0.4,
            "frequency": 0.3,
            "impact": 0.2,
            "urgency": 0.1,
        }

    async def calculate_priority_score(
        self,
        feedback: Feedback,
        business_rules: List[BusinessRule],
        db: AsyncSession,
        weights: Optional[Dict[str, float]] = None,
    ) -> Dict[str, float]:
        """
        Calculate comprehensive priority score for feedback

        Formula: (alignment * 0.4) + (frequency * 0.3) + (impact * 0.2) + (urgency * 0.1)
        Each component: 0.0-1.0, final score scaled to 0-100

        Returns:
            Dict with component scores and final priority (0-100)
        """
        if weights is None:
            weights = self.default_weights

        # Calculate individual components
        business_alignment = await self._calculate_business_alignment(
            feedback, business_rules
        )
        frequency = await self._calculate_frequency_score(feedback, db)
        impact = await self._calculate_impact_score(feedback)
        urgency = await self._calculate_urgency_score(feedback)

        # Calculate weighted priority score
        priority_score = (
            business_alignment * weights.get("business_alignment", 0.4) +
            frequency * weights.get("frequency", 0.3) +
            impact * weights.get("impact", 0.2) +
            urgency * weights.get("urgency", 0.1)
        )

        # Normalize to 0-100 scale
        priority_score = min(100.0, max(0.0, priority_score * 100))

        return {
            "priority_score": round(priority_score, 2),
            "business_alignment_score": round(business_alignment * 100, 2),
            "frequency_score": round(frequency * 100, 2),
            "impact_score": round(impact * 100, 2),
            "urgency_score": round(urgency * 100, 2),
        }

    async def _calculate_business_alignment(
        self,
        feedback: Feedback,
        business_rules: List[BusinessRule],
    ) -> float:
        """
        Calculate how well feedback aligns with business rules
        Returns score from 0.0 to 1.0
        """
        if not business_rules:
            return 0.5  # Neutral score if no rules defined

        # Prepare rules for LLM
        rules_data = [
            {
                "id": rule.id,
                "name": rule.name,
                "description": rule.description,
                "priority_weight": rule.priority_weight,
                "is_critical": rule.is_critical,
            }
            for rule in business_rules if rule.is_active
        ]

        if not rules_data:
            return 0.5

        # Use LLM to calculate alignment
        alignment_scores = await llm_service.calculate_business_alignment(
            feedback.description,
            rules_data,
        )

        if not alignment_scores:
            # Fallback: simple keyword matching
            return self._keyword_based_alignment(feedback, business_rules)

        # Calculate weighted average alignment
        total_weight = 0.0
        weighted_sum = 0.0

        for rule in rules_data:
            rule_id = rule["id"]
            if rule_id in alignment_scores:
                weight = rule["priority_weight"]
                if rule["is_critical"]:
                    weight *= 2.0  # Critical rules get 2x weight

                weighted_sum += alignment_scores[rule_id] * weight
                total_weight += weight

        if total_weight == 0:
            return 0.5

        return min(1.0, weighted_sum / total_weight)

    def _keyword_based_alignment(
        self,
        feedback: Feedback,
        business_rules: List[BusinessRule],
    ) -> float:
        """
        Fallback method using keyword matching
        """
        feedback_text = f"{feedback.title} {feedback.description}".lower()
        matches = 0
        total_rules = 0

        for rule in business_rules:
            if not rule.is_active:
                continue

            total_rules += 1
            keywords = rule.keywords or []

            for keyword in keywords:
                if keyword.lower() in feedback_text:
                    matches += 1
                    break

        if total_rules == 0:
            return 0.5

        return matches / total_rules

    async def _calculate_frequency_score(
        self,
        feedback: Feedback,
        db: AsyncSession,
    ) -> float:
        """
        Calculate frequency score based on similar feedback
        Returns score from 0.0 to 1.0
        """
        # Count similar feedback (basic implementation using keywords)
        # In production, you'd use embeddings or more sophisticated matching

        similar_count = feedback.similar_feedback_count or 1

        # Use logarithmic scale to prevent extreme scores
        # 1 instance = 0.0, 10 instances = ~0.5, 100 instances = ~1.0
        if similar_count <= 1:
            return 0.0

        frequency_score = math.log10(similar_count) / 2.0  # Log base 10, divided by 2

        return min(1.0, frequency_score)

    async def _calculate_impact_score(
        self,
        feedback: Feedback,
    ) -> float:
        """
        Calculate estimated impact score
        Returns score from 0.0 to 1.0
        """
        # Map from AI analysis
        impact_map = {
            "low": 0.25,
            "medium": 0.5,
            "high": 0.75,
            "critical": 1.0,
        }

        # Get from AI analysis or metadata
        impact_estimate = None

        if feedback.metadata and "impact_estimate" in feedback.metadata:
            impact_estimate = feedback.metadata["impact_estimate"]

        if not impact_estimate:
            # Default to medium
            impact_estimate = "medium"

        return impact_map.get(impact_estimate, 0.5)

    async def _calculate_urgency_score(
        self,
        feedback: Feedback,
    ) -> float:
        """
        Calculate urgency score
        Returns score from 0.0 to 1.0
        """
        urgency_map = {
            "low": 0.25,
            "medium": 0.5,
            "high": 0.75,
            "critical": 1.0,
        }

        # Get from AI analysis or metadata
        urgency = None

        if feedback.metadata and "urgency" in feedback.metadata:
            urgency = feedback.metadata["urgency"]

        if not urgency:
            # Default based on category
            if feedback.category in ["complaint", "bug_report"]:
                urgency = "high"
            elif feedback.category in ["feature_request", "improvement"]:
                urgency = "medium"
            else:
                urgency = "low"

        return urgency_map.get(urgency, 0.5)

    async def find_similar_feedback(
        self,
        feedback: Feedback,
        db: AsyncSession,
        threshold: float = 0.7,
    ) -> List[Feedback]:
        """
        Find similar existing feedback using keywords and category
        In production, use embeddings for better similarity
        """
        # Get feedback with same category from same business
        query = select(Feedback).where(
            Feedback.business_id == feedback.business_id,
            Feedback.category == feedback.category,
            Feedback.id != feedback.id,
            Feedback.status != "resolved",
        )

        result = await db.execute(query)
        similar_items = result.scalars().all()

        # Filter by keyword overlap (basic similarity)
        feedback_keywords = set(feedback.keywords or [])
        filtered_similar = []

        for item in similar_items:
            item_keywords = set(item.keywords or [])
            if not feedback_keywords or not item_keywords:
                continue

            # Calculate Jaccard similarity
            intersection = len(feedback_keywords & item_keywords)
            union = len(feedback_keywords | item_keywords)

            if union > 0 and (intersection / union) >= threshold:
                filtered_similar.append(item)

        return filtered_similar

    async def update_feedback_priorities(
        self,
        business_id: str,
        db: AsyncSession,
        weights: Optional[Dict[str, float]] = None,
    ):
        """
        Recalculate priorities for all pending feedback for a business
        """
        # Get all business rules
        rules_query = select(BusinessRule).where(
            BusinessRule.business_id == business_id,
            BusinessRule.is_active == True,
        )
        rules_result = await db.execute(rules_query)
        business_rules = rules_result.scalars().all()

        # Get all pending feedback
        feedback_query = select(Feedback).where(
            Feedback.business_id == business_id,
            Feedback.status.in_(["new", "analyzing", "prioritized"]),
        )
        feedback_result = await db.execute(feedback_query)
        all_feedback = feedback_result.scalars().all()

        # Recalculate for each
        for feedback in all_feedback:
            scores = await self.calculate_priority_score(
                feedback, business_rules, db, weights
            )

            # Update feedback
            feedback.priority_score = scores["priority_score"]
            feedback.business_alignment_score = scores["business_alignment_score"]
            feedback.frequency_score = scores["frequency_score"]
            feedback.impact_score = scores["impact_score"]
            feedback.urgency_score = scores["urgency_score"]

        await db.commit()


# Global prioritization service instance
prioritization_service = PrioritizationService()
