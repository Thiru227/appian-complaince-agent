import PyPDF2
import logging

logger = logging.getLogger(__name__)

def extract_text_from_pdf(filepath):
    pages_text = []
    
    try:
        with open(filepath, 'rb') as file:
            reader = PyPDF2.PdfReader(file)
            total_pages = len(reader.pages)
            
            logger.info(f"Extracting text from {total_pages} pages")
            
            for page_num in range(total_pages):
                page = reader.pages[page_num]
                text = page.extract_text()
                
                pages_text.append({
                    'page_number': page_num + 1,
                    'text': text
                })
        
        return pages_text
        
    except Exception as e:
        logger.error(f"Error extracting PDF text: {str(e)}")
        raise


