from config import Config
import logging
import uuid

logger = logging.getLogger(__name__)

def chunk_text(pages_text, policy_name, policy_version):
    chunks = []
    chunk_size = Config.CHUNK_SIZE
    overlap = Config.CHUNK_OVERLAP
    
    for page_data in pages_text:
        page_num = page_data['page_number']
        text = page_data['text']
        
        words = text.split()
        
        paragraph_num = 1
        start = 0
        
        while start < len(words):
            end = start + chunk_size
            chunk_words = words[start:end]
            chunk_text = ' '.join(chunk_words)
            
            if chunk_text.strip():
                chunk_id = str(uuid.uuid4())
                
                chunks.append({
                    'id': chunk_id,
                    'text': chunk_text,
                    'policy_name': policy_name,
                    'policy_version': policy_version,
                    'page_number': page_num,
                    'paragraph_number': paragraph_num
                })
                
                paragraph_num += 1
            
            start = end - overlap
    
    logger.info(f"Created {len(chunks)} chunks from {len(pages_text)} pages")
    return chunks


