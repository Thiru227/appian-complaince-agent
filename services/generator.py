import anthropic
from config import Config
import logging
import os
import json

logger = logging.getLogger(__name__)

def generate_structured_answer(chunks, intent):
    """
    Generates a structured answer with primary decision and supporting context.
    OUTPUT CONTRACT: Must return proper JSON structure.
    """
    try:
        api_key = Config.ANTHROPIC_API_KEY or os.getenv('ANTHROPIC_API_KEY')
        if not api_key:
            raise ValueError("ANTHROPIC_API_KEY not found in environment variables")
        
        client = anthropic.Anthropic(api_key=api_key)
        
        context_text = "\n\n".join([
            f"[Policy: {chunk['policy_name']}, Version: {chunk['policy_version']}, Page {chunk['page_number']}, Para {chunk['paragraph_number']}]\n{chunk['text']}"
            for chunk in chunks
        ])
        
        prompt = f"""You are a policy compliance engine. Your ONLY job is to answer the decision question.

DECISION QUESTION: {intent['decision_question']}
JURISDICTION: {intent['jurisdiction']}
POLICY DOMAIN: {intent['policy_domain']}

POLICY EXCERPTS (LATEST VERSIONS ONLY):
{context_text}

STRICT RULES:
1. Answer ONLY the decision question asked
2. Do NOT summarize the policy
3. Do NOT explain eligibility rules unless directly asked
4. Do NOT include historical context unless asked
5. Be concise and direct

Return ONLY valid JSON in this EXACT structure:
{{
  "primary_decision": {{
    "answer": "Direct answer to the decision question",
    "justification": "One sentence explaining why, citing the policy rule",
    "citations": [
      {{
        "policy": "Policy_Name",
        "version": "X.X",
        "page": N,
        "paragraph": N
      }}
    ]
  }},
  "supporting_context": [
    {{
      "statement": "Additional relevant information (optional)",
      "citations": [
        {{
          "policy": "Policy_Name",
          "version": "X.X",
          "page": N,
          "paragraph": N
        }}
      ]
    }}
  ]
}}

JSON:"""

        response = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=1500,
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
        
        structured_answer = json.loads(result)
        
        logger.info("Generated structured answer with primary decision and supporting context")
        return structured_answer
        
    except json.JSONDecodeError as e:
        logger.error(f"JSON parsing error: {str(e)}")
        logger.error(f"Raw response: {result}")
        
        return {
            "primary_decision": {
                "answer": "Unable to generate structured response",
                "justification": "System error in response formatting",
                "citations": []
            },
            "supporting_context": []
        }
        
    except Exception as e:
        logger.error(f"Error generating answer: {str(e)}")
        raise