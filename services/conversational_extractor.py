import anthropic
from config import Config
import logging
import os
import json

logger = logging.getLogger(__name__)

def extract_context_from_natural_language(user_message):
    """
    Extracts structured case context from natural language input.
    Automatically identifies claim_type, state, and policy_category.
    """
    try:
        api_key = Config.ANTHROPIC_API_KEY or os.getenv('ANTHROPIC_API_KEY')
        if not api_key:
            raise ValueError("ANTHROPIC_API_KEY not found in environment variables")
        
        client = anthropic.Anthropic(api_key=api_key)
        
        prompt = f"""Extract the case context from this natural language query.

User Query: "{user_message}"

Identify and extract:
1. claim_type: The type of claim or coverage being asked about (e.g., "Maternity Coverage", "Property Damage", "Dental Care")
2. state: The geographic location/jurisdiction (e.g., "Tamil Nadu", "California", "Texas")
3. policy_category: The insurance/policy domain (e.g., "Health Insurance", "Auto Insurance", "Life Insurance")

If any field cannot be determined from the query, use "General" as the default.

Return ONLY valid JSON:
{{
  "claim_type": "extracted claim type",
  "state": "extracted state or jurisdiction",
  "policy_category": "extracted policy category"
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
        
        # Remove any text before the first {
        start_idx = result.find('{')
        end_idx = result.rfind('}')
        
        if start_idx != -1 and end_idx != -1:
            result = result[start_idx:end_idx + 1]
        
        context = json.loads(result)
        
        logger.info(f"Extracted context from natural language: {context}")
        return context
        
    except json.JSONDecodeError as e:
        logger.error(f"JSON parsing error: {str(e)}")
        logger.error(f"Raw response was: {result}")
        logger.error(f"Attempted to parse: {result}")
        return {
            "claim_type": "General",
            "state": "General",
            "policy_category": "General"
        }
        
    except Exception as e:
        logger.error(f"Error extracting context: {str(e)}")
        return {
            "claim_type": "General",
            "state": "General",
            "policy_category": "General"
        }