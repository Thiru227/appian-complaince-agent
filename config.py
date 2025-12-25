
import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    UPLOAD_FOLDER = 'uploads'
    MAX_CONTENT_LENGTH = 50 * 1024 * 1024
    ALLOWED_EXTENSIONS = {'pdf'}
    
    MONGODB_URI = os.environ.get('MONGODB_URI') or 'mongodb+srv://praveensah2608_db_user:praveen_harini@cluster0.lilts6y.mongodb.net/?appName=Cluster0'
    MONGODB_DB = 'rag_policy_db'
    
    CHROMA_PERSIST_DIR = 'chroma_db'
    CHROMA_COLLECTION = 'policy_documents'
    
    ANTHROPIC_API_KEY = os.environ.get('ANTHROPIC_API_KEY')
    
    CHUNK_SIZE = 250
    CHUNK_OVERLAP = 50
    TOP_K_RESULTS = 5