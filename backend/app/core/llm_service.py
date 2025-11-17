"""
LLM Service - Supports Claude API and local models
"""
from typing import Optional, Dict, Any, List
import httpx
from anthropic import Anthropic
from ..config import settings
import json


class LLMService:
    """
    Service for interacting with LLM providers (Claude API or local models)
    """

    def __init__(self):
        self.provider = settings.LLM_PROVIDER

        # Initialize Claude client if using Claude
        if self.provider == "claude" and settings.ANTHROPIC_API_KEY:
            self.claude_client = Anthropic(api_key=settings.ANTHROPIC_API_KEY)
        else:
            self.claude_client = None

        # Local LLM settings
        self.local_url = settings.LOCAL_LLM_URL
        self.local_model = settings.LOCAL_LLM_MODEL

    async def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        max_tokens: int = 2000,
        temperature: float = 0.7,
    ) -> str:
        """
        Generate text using the configured LLM provider
        """
        if self.provider == "claude":
            return await self._generate_claude(prompt, system_prompt, max_tokens, temperature)
        else:
            return await self._generate_local(prompt, system_prompt, max_tokens, temperature)

    async def _generate_claude(
        self,
        prompt: str,
        system_prompt: Optional[str],
        max_tokens: int,
        temperature: float,
    ) -> str:
        """Generate text using Claude API"""
        try:
            messages = [{"role": "user", "content": prompt}]

            kwargs = {
                "model": settings.CLAUDE_MODEL,
                "max_tokens": max_tokens,
                "temperature": temperature,
                "messages": messages,
            }

            if system_prompt:
                kwargs["system"] = system_prompt

            response = self.claude_client.messages.create(**kwargs)
            return response.content[0].text

        except Exception as e:
            raise Exception(f"Claude API error: {str(e)}")

    async def _generate_local(
        self,
        prompt: str,
        system_prompt: Optional[str],
        max_tokens: int,
        temperature: float,
    ) -> str:
        """Generate text using local LLM (Ollama compatible)"""
        try:
            full_prompt = prompt
            if system_prompt:
                full_prompt = f"{system_prompt}\n\n{prompt}"

            async with httpx.AsyncClient(timeout=120.0) as client:
                response = await client.post(
                    f"{self.local_url}/api/generate",
                    json={
                        "model": self.local_model,
                        "prompt": full_prompt,
                        "stream": False,
                        "options": {
                            "temperature": temperature,
                            "num_predict": max_tokens,
                        }
                    }
                )
                response.raise_for_status()
                result = response.json()
                return result.get("response", "")

        except Exception as e:
            raise Exception(f"Local LLM error: {str(e)}")

    async def analyze_feedback(
        self,
        feedback_text: str,
        business_context: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Analyze feedback and extract key information
        """
        system_prompt = """You are an AI assistant that analyzes customer feedback.
Extract and return the following information in JSON format:
{
  "summary": "Brief summary of the feedback",
  "category": "One of: suggestion, improvement, complaint, bug_report, feature_request, product_quality, service_quality, other",
  "sentiment": "One of: positive, negative, neutral",
  "is_software_related": true/false,
  "keywords": ["keyword1", "keyword2", ...],
  "urgency": "One of: low, medium, high, critical",
  "impact_estimate": "One of: low, medium, high",
  "requires_code": true/false,
  "requires_letter": true/false
}"""

        if business_context:
            system_prompt += f"\n\nBusiness context:\n{business_context}"

        prompt = f"Analyze this customer feedback:\n\n{feedback_text}"

        response = await self.generate(
            prompt=prompt,
            system_prompt=system_prompt,
            max_tokens=1000,
            temperature=0.3,
        )

        # Parse JSON response
        try:
            # Try to extract JSON from response
            import re
            json_match = re.search(r'\{.*\}', response, re.DOTALL)
            if json_match:
                return json.loads(json_match.group())
            else:
                return json.loads(response)
        except json.JSONDecodeError:
            # Fallback if parsing fails
            return {
                "summary": response[:200],
                "category": "other",
                "sentiment": "neutral",
                "is_software_related": False,
                "keywords": [],
                "urgency": "medium",
                "impact_estimate": "medium",
                "requires_code": False,
                "requires_letter": False,
            }

    async def calculate_business_alignment(
        self,
        feedback_text: str,
        business_rules: List[Dict[str, Any]],
    ) -> Dict[str, float]:
        """
        Calculate how well feedback aligns with business rules
        Returns a dict mapping rule_id to alignment score (0-1)
        """
        if not business_rules:
            return {}

        rules_text = "\n".join([
            f"- {rule['name']}: {rule['description']}"
            for rule in business_rules
        ])

        system_prompt = """You are an AI that evaluates how well customer feedback aligns with business rules and requirements.
For each business rule, assign an alignment score from 0.0 (not aligned) to 1.0 (perfectly aligned).
Return only a JSON object mapping rule names to scores."""

        prompt = f"""Business Rules:
{rules_text}

Customer Feedback:
{feedback_text}

Evaluate alignment and return JSON with rule names as keys and scores as values."""

        response = await self.generate(
            prompt=prompt,
            system_prompt=system_prompt,
            max_tokens=500,
            temperature=0.2,
        )

        try:
            import re
            json_match = re.search(r'\{.*\}', response, re.DOTALL)
            if json_match:
                scores = json.loads(json_match.group())
            else:
                scores = json.loads(response)

            # Map rule names back to IDs
            result = {}
            for rule in business_rules:
                rule_name = rule['name']
                if rule_name in scores:
                    result[rule['id']] = scores[rule_name]

            return result

        except json.JSONDecodeError:
            return {}

    async def generate_code(
        self,
        feedback_description: str,
        context: Optional[str] = None,
    ) -> Dict[str, str]:
        """
        Generate code to address software-related feedback
        """
        system_prompt = """You are an expert software developer. Generate clean, well-documented code to address the feedback.
Return your response in JSON format:
{
  "code": "The actual code",
  "language": "Programming language",
  "explanation": "Explanation of the code",
  "file_path": "Suggested file path or location"
}"""

        prompt = f"Generate code to address this feedback:\n\n{feedback_description}"
        if context:
            prompt += f"\n\nAdditional context:\n{context}"

        response = await self.generate(
            prompt=prompt,
            system_prompt=system_prompt,
            max_tokens=2000,
            temperature=0.4,
        )

        try:
            import re
            json_match = re.search(r'\{.*\}', response, re.DOTALL)
            if json_match:
                return json.loads(json_match.group())
            else:
                return json.loads(response)
        except json.JSONDecodeError:
            return {
                "code": response,
                "language": "unknown",
                "explanation": "Generated code",
                "file_path": "unknown",
            }

    async def draft_letter(
        self,
        feedback_description: str,
        context: Optional[Dict[str, Any]] = None,
        recipient: Optional[str] = None,
    ) -> Dict[str, str]:
        """
        Draft a formal letter in response to feedback
        """
        system_prompt = """You are a professional business writer. Draft a formal, courteous letter addressing the customer feedback.
Return your response in JSON format:
{
  "subject": "Email/Letter subject",
  "content": "The letter content",
  "tone": "professional/apologetic/grateful/informative"
}"""

        prompt = f"Draft a letter addressing this feedback:\n\n{feedback_description}"

        if context:
            prompt += f"\n\nContext information:\n{json.dumps(context, indent=2)}"

        if recipient:
            prompt += f"\n\nRecipient: {recipient}"

        response = await self.generate(
            prompt=prompt,
            system_prompt=system_prompt,
            max_tokens=1500,
            temperature=0.5,
        )

        try:
            import re
            json_match = re.search(r'\{.*\}', response, re.DOTALL)
            if json_match:
                return json.loads(json_match.group())
            else:
                return json.loads(response)
        except json.JSONDecodeError:
            return {
                "subject": "Response to Your Feedback",
                "content": response,
                "tone": "professional",
            }

    async def create_action_plan(
        self,
        feedback_description: str,
        feedback_analysis: Dict[str, Any],
        context: Optional[Dict[str, Any]] = None,
    ) -> List[Dict[str, str]]:
        """
        Create an action plan to address the feedback
        """
        system_prompt = """You are a business operations expert. Create a detailed action plan to address customer feedback.
Return a JSON array of action steps:
[
  {
    "step": 1,
    "action": "Description of action",
    "responsible": "Role/department responsible",
    "timeline": "Estimated timeline"
  },
  ...
]"""

        prompt = f"""Create an action plan for this feedback:

Feedback: {feedback_description}

Analysis: {json.dumps(feedback_analysis, indent=2)}"""

        if context:
            prompt += f"\n\nContext: {json.dumps(context, indent=2)}"

        response = await self.generate(
            prompt=prompt,
            system_prompt=system_prompt,
            max_tokens=1500,
            temperature=0.4,
        )

        try:
            import re
            json_match = re.search(r'\[.*\]', response, re.DOTALL)
            if json_match:
                return json.loads(json_match.group())
            else:
                return json.loads(response)
        except json.JSONDecodeError:
            return [
                {
                    "step": 1,
                    "action": "Review feedback details",
                    "responsible": "Team",
                    "timeline": "1 day"
                }
            ]


# Global LLM service instance
llm_service = LLMService()
