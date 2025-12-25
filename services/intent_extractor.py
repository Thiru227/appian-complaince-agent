import anthropic
from config import Config
import logging
import os
import json

logger = logging.getLogger(__name__)

def extract_intent(case_context):
    try:
        api_key = Config.ANTHROPIC_API_KEY or os.getenv('ANTHROPIC_API_KEY')
        if not api_key:
            raise ValueError("ANTHROPIC_API_KEY not found in environment variables")
        
        client = anthropic.Anthropic(api_key=api_key)
        
        prompt = f"""Extract the decision question from this case context.

Case Context:
- Claim Type: {case_context['claim_type']}
- State: {case_context['state']}
- Policy Category: {case_context['policy_category']}

Return ONLY a JSON object with this structure:
{{
  "decision_question": "the specific yes/no or factual question being asked",
  "jurisdiction": "the state/region",
  "policy_domain": "the policy category"
}}

Example:
{{
  "decision_question": "Is maternity coverage available in the first year?",
  "jurisdiction": "Tamil Nadu",
  "policy_domain": "Health Insurance"
}}

JSON:"""

        response = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=200,
            messages=[{"role": "user", "content": prompt}]
        )
        
        result = response.content[0].text.strip()
        
        # Remove markdown code blocks
        result = result.replace('```json', '').replace('```', '').strip()
        
        # Extract JSON from response (remove any text before/after JSON)
        start_idx = result.find('{')
        end_idx = result.rfind('}')
        
        if start_idx != -1 and end_idx != -1:
            result = result[start_idx:end_idx + 1]
        
        intent = json.loads(result)
        
        logger.info(f"Extracted intent: {intent}")
        return intent
        
    except Exception as e:
        logger.error(f"Error extracting intent: {str(e)}")
        return {
            "decision_question": f"What are the policy guidelines for {case_context['claim_type']} in {case_context['state']}?",
            "jurisdiction": case_context['state'],
            "policy_domain": case_context['policy_category']
        }