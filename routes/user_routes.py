from flask import Blueprint, request, jsonify
from services.conversational_extractor import extract_context_from_natural_language
from services.intent_extractor import extract_intent
from services.retriever import retrieve_relevant_chunks
from services.policy_resolver import resolve_latest_versions
from services.generator import generate_structured_answer
from services.verifier import verify_primary_decision
import logging

user_bp = Blueprint('user', __name__)
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@user_bp.route('/query', methods=['POST'])
def query_case():
    """
    Redesigned RAG pipeline with proper separation of concerns:
    1. Intent Extraction
    2. Retrieval
    3. Policy Resolution (latest version only)
    4. Structured Generation
    5. Primary Decision Verification
    """
    try:
        data = request.json
        claim_type = data.get('claim_type', '')
        state = data.get('state', '')
        policy_category = data.get('policy_category', '')
        
        if not all([claim_type, state, policy_category]):
            return jsonify({'error': 'Missing required fields'}), 400
        
        logger.info(f"Processing query: {claim_type}, {state}, {policy_category}")
        
        case_context = {
            'claim_type': claim_type,
            'state': state,
            'policy_category': policy_category
        }
        
        logger.info("STEP 1: Extracting intent")
        intent = extract_intent(case_context)
        
        logger.info("STEP 2: Retrieving relevant chunks")
        chunks = retrieve_relevant_chunks(intent)
        
        if not chunks:
            return jsonify({
                'primary_decision': {
                    'answer': 'No verifiable policy information found for this case context.',
                    'justification': 'No relevant policy documents retrieved.',
                    'citations': []
                },
                'supporting_context': [],
                'verification': 'NOT SUPPORTED'
            })
        
        logger.info("STEP 3: Resolving to latest policy versions only")
        filtered_chunks = resolve_latest_versions(chunks)
        
        if not filtered_chunks:
            logger.warning("All chunks filtered out - no latest versions found")
            return jsonify({
                'primary_decision': {
                    'answer': 'No current policy information available.',
                    'justification': 'Only outdated policy versions found.',
                    'citations': []
                },
                'supporting_context': [],
                'verification': 'NOT SUPPORTED'
            })
        
        logger.info("STEP 4: Generating structured answer")
        structured_answer = generate_structured_answer(filtered_chunks, intent)
        
        logger.info("STEP 5: Verifying primary decision only")
        verification = verify_primary_decision(
            structured_answer['primary_decision'],
            filtered_chunks
        )
        
        return jsonify({
            'primary_decision': structured_answer['primary_decision'],
            'supporting_context': structured_answer.get('supporting_context', []),
            'verification': verification,
            'intent': intent
        })
        
    except Exception as e:
        logger.error(f"Error processing query: {str(e)}")
        return jsonify({'error': str(e)}), 500

@user_bp.route('/chat', methods=['POST'])
def chat_query():
    """
    CONVERSATIONAL MODE: Natural language interface.
    Automatically extracts case context from user's natural language query.
    """
    try:
        data = request.json
        user_message = data.get('message', '')
        
        if not user_message:
            return jsonify({'error': 'Message is required'}), 400
        
        logger.info(f"Processing conversational query: {user_message}")
        
        logger.info("STEP 0: Extracting context from natural language")
        case_context = extract_context_from_natural_language(user_message)
        
        # Validate context structure
        if not isinstance(case_context, dict):
            logger.error(f"Invalid context structure: {case_context}")
            return jsonify({'error': 'Failed to extract context from message'}), 500
        
        if 'claim_type' not in case_context or 'state' not in case_context or 'policy_category' not in case_context:
            logger.error(f"Missing required fields in context: {case_context}")
            return jsonify({'error': 'Failed to extract complete context from message'}), 500
        
        logger.info(f"Extracted context: {case_context}")
        
        logger.info("STEP 1: Extracting intent")
        intent = extract_intent(case_context)
        
        logger.info("STEP 2: Retrieving relevant chunks")
        chunks = retrieve_relevant_chunks(intent)
        
        if not chunks:
            return jsonify({
                'primary_decision': {
                    'answer': 'No verifiable policy information found for this query.',
                    'justification': 'No relevant policy documents retrieved.',
                    'citations': []
                },
                'supporting_context': [],
                'verification': 'NOT SUPPORTED',
                'extracted_context': case_context
            })
        
        logger.info("STEP 3: Resolving to latest policy versions only")
        filtered_chunks = resolve_latest_versions(chunks)
        
        if not filtered_chunks:
            logger.warning("All chunks filtered out - no latest versions found")
            return jsonify({
                'primary_decision': {
                    'answer': 'No current policy information available.',
                    'justification': 'Only outdated policy versions found.',
                    'citations': []
                },
                'supporting_context': [],
                'verification': 'NOT SUPPORTED',
                'extracted_context': case_context
            })
        
        logger.info("STEP 4: Generating structured answer")
        structured_answer = generate_structured_answer(filtered_chunks, intent)
        
        logger.info("STEP 5: Verifying primary decision only")
        verification = verify_primary_decision(
            structured_answer['primary_decision'],
            filtered_chunks
        )
        
        return jsonify({
            'primary_decision': structured_answer['primary_decision'],
            'supporting_context': structured_answer.get('supporting_context', []),
            'verification': verification,
            'intent': intent,
            'extracted_context': case_context,
            'user_message': user_message
        })
        
    except Exception as e:
        logger.error(f"Error processing chat query: {str(e)}")
        return jsonify({'error': str(e)}), 500