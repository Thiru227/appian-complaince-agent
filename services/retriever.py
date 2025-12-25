from database.chromadb_client import query_embeddingsfrom services.embedder import embed_query
from config import Config
import logging

logger = logging.getLogger(__name__)

def generate_semantic_query(intent):
    """
    Generates semantic query from extracted intent.
    Uses the decision question directly for better retrieval.
    """
    decision_question = intent.get('decision_question', '')
    jurisdiction = intent.get('jurisdiction', '')
    policy_domain = intent.get('policy_domain', '')
    
    query = f"{decision_question} {jurisdiction} {policy_domain}"
    
    logger.info(f"Generated semantic query: {query}")
    return query

def retrieve_relevant_chunks(intent):
    """
    Retrieves relevant policy chunks based on intent.
    Note: Policy version filtering happens in policy_resolver, not here.
    """
    try:
        logger.info(f"Retrieving chunks for intent: {intent}")
        
        semantic_query = generate_semantic_query(intent)
        
        query_embedding = embed_query(semantic_query)
        
        results = query_embeddings(query_embedding, Config.TOP_K_RESULTS)
        
        chunks = []
        for i in range(len(results['ids'][0])):
            chunk = {
                'text': results['documents'][0][i],
                'policy_name': results['metadatas'][0][i]['policy_name'],
                'policy_version': results['metadatas'][0][i]['policy_version'],
                'page_number': results['metadatas'][0][i]['page_number'],
                'paragraph_number': results['metadatas'][0][i]['paragraph_number']
            }
            chunks.append(chunk)
        
        logger.info(f"Retrieved {len(chunks)} relevant chunks (before version filtering)")
        return chunks
        
    except Exception as e:
        logger.error(f"Error retrieving chunks: {str(e)}")
        rais