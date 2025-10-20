from flask import Flask, render_template, request, jsonify, send_from_directory
from flask_cors import CORS
from werkzeug.utils import secure_filename
import os
from datetime import datetime
from dotenv import load_dotenv
from bot import ChatBot
from document_analyzer import DocumentAnalyzer

# Load environment variables
load_dotenv()

app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'your-secret-key-change-in-production')
app.config['UPLOAD_FOLDER'] = os.getenv('UPLOAD_FOLDER', 'static/uploads')
app.config['MAX_CONTENT_LENGTH'] = int(os.getenv('MAX_FILE_SIZE', 16 * 1024 * 1024))  # 16MB max file size

# Initialize extensions
CORS(app)

# Initialize chatbot and document analyzer
chatbot = ChatBot()
document_analyzer = DocumentAnalyzer()

# Create upload directory if it doesn't exist
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Routes
@app.route('/')
def index():
    return render_template('index_simple.html')

@app.route('/api/chat', methods=['POST'])
def send_message():
    data = request.get_json()
    content = data.get('content', '').strip()
    
    if not content:
        return jsonify({'success': False, 'message': 'Message cannot be empty'})
    
    try:
        # Generate bot response
        bot_response = chatbot.generate_response(content)
        
        # Create response
        response_data = {
            'success': True,
            'user_message': {
                'content': content,
                'username': 'You',
                'timestamp': datetime.now().isoformat(),
                'is_bot': False,
                'message_type': 'text'
            },
            'bot_message': {
                'content': bot_response,
                'username': 'Bot',
                'timestamp': datetime.now().isoformat(),
                'is_bot': True,
                'message_type': 'text'
            }
        }
        
        return jsonify(response_data)
        
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

@app.route('/api/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({'success': False, 'message': 'No file provided'})
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'success': False, 'message': 'No file selected'})
    
    if file:
        filename = secure_filename(file.filename)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S_')
        filename = timestamp + filename
        
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(file_path)
        
        file_url = f'/api/download/{filename}'
        
        return jsonify({
            'success': True,
            'message': {
                'content': f'Uploaded file: {file.filename}',
                'file_name': file.filename,
                'username': 'You',
                'timestamp': datetime.now().isoformat(),
                'is_bot': False,
                'message_type': 'file'
            },
            'file_url': file_url
        })

@app.route('/api/download/<filename>')
def download_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

@app.route('/api/analyze/<filename>')
def analyze_document(filename):
    """Analyze an uploaded document"""
    try:
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        
        if not os.path.exists(file_path):
            return jsonify({'success': False, 'error': 'File not found'})
        
        # Analyze the document
        analysis_result = document_analyzer.analyze_document(file_path, filename)
        
        if analysis_result['success']:
            # Create a bot message with the analysis
            analysis_text = f"""
📄 **Document Analysis: {filename}**

📊 **Summary:**
{analysis_result['analysis']['summary']}

📈 **Statistics:**
• Words: {analysis_result['analysis']['word_count']:,}
• Characters: {analysis_result['analysis']['character_count']:,}
• Estimated Pages: {analysis_result['analysis']['page_estimate']}
• File Type: {analysis_result['analysis']['file_type']}

🎯 **Key Topics:**
{', '.join(analysis_result['analysis']['key_topics'][:5]) if analysis_result['analysis']['key_topics'] else 'None identified'}

😊 **Sentiment:** {analysis_result['analysis']['sentiment'].title()}
📖 **Readability:** {analysis_result['analysis']['readability'].title()}
            """.strip()
            
            return jsonify({
                'success': True,
                'analysis': analysis_result['analysis'],
                'bot_message': {
                    'content': analysis_text,
                    'username': 'Bot',
                    'timestamp': datetime.now().isoformat(),
                    'is_bot': True,
                    'message_type': 'analysis',
                    'file_name': filename
                }
            })
        else:
            return jsonify({
                'success': False,
                'error': analysis_result['error']
            })
            
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

if __name__ == '__main__':
    app.run(debug=True)
