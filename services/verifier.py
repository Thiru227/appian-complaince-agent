import anthropic
from config import Config
import logging
import os

logger = logging.getLogger(__name__)

def verify_primary_decision(primary_decision, chunks):
    """
    CRITICAL: Verifies ONLY the primary_decision.
    Supporting context is completely ignored.
    Verification is deterministic based on citation coverage.
    """
    try:
        api_key = Config.ANTHROPIC_API_KEY or os.getenv('ANTHROPIC_API_KEY')
        if not api_key:
            raise ValueError("ANTHROPIC_API_KEY not found in environment variables")
        
        client = anthropic.Anthropic(api_key=api_key)
        
        answer = primary_decision['answer']
        justification = primary_decision['justification']
        citations = primary_decision['citations']
        
        if not citations or len(citations) == 0:
            logger.info("No citations found - marking as NOT SUPPORTED")
            return "NOT SUPPORTED"
        
        cited_chunks = []
        for citation in citations:
            for chunk in chunks:
                if (chunk['policy_name'] == citation['policy'] and
                    chunk['policy_version'] == citation['version'] and
                    chunk['page_number'] == citation['page'] and
                    chunk['paragraph_number'] == citation['paragraph']):
                    cited_chunks.append(chunk['text'])
                    break
        
        if not cited_chunks:
            logger.info("Citations do not match any retrieved chunks - marking as NOT SUPPORTED")
            return "NOT SUPPORTED"
        
        context_text = "\n\n".join(cited_chunks)
        
        prompt = f"""You are a verification agent. Verify ONLY if the primary decision is supported by the cited policy text.

PRIMARY DECISION TO VERIFY:
Answer: {answer}
Justification: {justification}

CITED POLICY TEXT:
{context_text}

VERIFICATION RULES:
1. Check if the answer and justification are directly supported by the cited text
2. Ignore any extra information in the justification
3. Focus ONLY on whether the core decision is accurate
4. Be lenient with minor phrasing differences

Respond with ONLY ONE word:
- VERIFIED: The primary decision is fully supported
- PARTIALLY_SUPPORTED: The decision is mostly correct but has unsupported claims
- NOT_SUPPORTED: The decision contradicts or is not found in the policy text

Verification:"""

        response = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=50,
            messages=[{"role": "user", "content": prompt}]
        )
        
        result = response.content[0].text.strip().upper()
        
        if "VERIFIED" in result and "PARTIALLY" not in result:
            verification = "VERIFIED"
        elif "PARTIALLY" in result:
            verification = "PARTIALLY SUPPORTED"
        else:
            verification = "NOT SUPPORTED"
        
        logger.info(f"Primary decision verification: {verification}")
        return verification
        
    except Exception as e:
        logger.error(f"Error verifying answer: {str(e)}")
        return "NOT SUPPORTED"