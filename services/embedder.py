from sentence_transformers import SentenceTransformer
import logging

logger = logging.getLogger(__name__)

model = SentenceTransformer('all-MiniLM-L6-v2')

def embed_chunks(chunks):
    try:
        texts = [chunk['text'] for chunk in chunks]
        embeddings = model.encode(texts, show_progress_bar=True)
        
        logger.info(f"Generated embeddings for {len(chunks)} chunks")
        return embeddings.tolist()
        
    except Exception as e:
        logger.error(f"Error generating embeddings: {str(e)}")
        raise

def embed_query(query_text):
    try:
        embedding = model.encode([query_text])
        return embedding[0].tolist()
    except Exception as e:
        logger.error(f"Error embedding query: {str(e)}")
        raise


