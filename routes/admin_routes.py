from flask import Blueprint, request, jsonify
from werkzeug.utils import secure_filename
from services.pdf_loader import extract_text_from_pdf
from services.chunker import chunk_text
from services.embedder import embed_chunks
from database.mongodb import save_document_metadata
from database.chromadb_client import store_embeddings
from config import Config
import os
import logging

admin_bp = Blueprint('admin', __name__)
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in Config.ALLOWED_EXTENSIONS

@admin_bp.route('/upload', methods=['POST'])
def upload_policy():
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        policy_name = request.form.get('policy_name')
        policy_version = request.form.get('policy_version')
        description = request.form.get('description', '')
        
        if not all([file, policy_name, policy_version]):
            return jsonify({'error': 'Missing required fields'}), 400
        
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if not allowed_file(file.filename):
            return jsonify({'error': 'Invalid file type. Only PDF allowed'}), 400
        
        logger.info(f"Processing upload: {policy_name} v{policy_version}")
        
        filename = secure_filename(file.filename)
        filepath = os.path.join(Config.UPLOAD_FOLDER, filename)
        file.save(filepath)
        
        pages_text = extract_text_from_pdf(filepath)
        
        chunks = chunk_text(pages_text, policy_name, policy_version)
        
        embeddings = embed_chunks(chunks)
        
        store_embeddings(chunks, embeddings)
        
        doc_metadata = {
            'policy_name': policy_name,
            'policy_version': policy_version,
            'description': description,
            'filename': filename,
            'total_chunks': len(chunks)
        }
        save_document_metadata(doc_metadata)
        
        logger.info(f"Successfully processed {len(chunks)} chunks")
        
        return jsonify({
            'message': 'Policy uploaded successfully',
            'chunks_created': len(chunks)
        })
        
    except Exception as e:
        logger.error(f"Error uploading policy: {str(e)}")
        return jsonify({'error': str(e)}), 500

@admin_bp.route('/documents', methods=['GET'])
def list_documents():
    try:
        from database.mongodb import get_all_documents
        docs = get_all_documents()
        return jsonify({'documents': docs})
    except Exception as e:
        logger.error(f"Error listing documents: {str(e)}")
        return jsonify({'error': str(e)}), 500


