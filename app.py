from flask import Flask, render_template, request, jsonify, redirect, url_for, flash, send_from_directory
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from flask_cors import CORS
from werkzeug.utils import secure_filename
import os
import time
from datetime import datetime
import threading
from dotenv import load_dotenv

from models import db, User, Session, Message
from bot import ChatBot
from document_analyzer import DocumentAnalyzer

# Load environment variables
load_dotenv()

app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'your-secret-key-change-in-production')
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'sqlite:///chat.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = os.getenv('UPLOAD_FOLDER', 'static/uploads')
app.config['MAX_CONTENT_LENGTH'] = int(os.getenv('MAX_FILE_SIZE', 16 * 1024 * 1024))  # 16MB max file size

# Initialize extensions
db.init_app(app)
CORS(app)

# Setup login manager
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# Initialize chatbot and document analyzer
chatbot = ChatBot()
document_analyzer = DocumentAnalyzer()

# Create upload directory if it doesn't exist
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs('instance', exist_ok=True)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Routes
@app.route('/')
def index():
    if current_user.is_authenticated:
        return render_template('index_simple.html')
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        data = request.get_json()
        username = data.get('username')
        password = data.get('password')
        
        user = User.query.filter_by(username=username).first()
        
        if user and user.check_password(password):
            login_user(user)
            return jsonify({'success': True, 'message': 'Login successful'})
        else:
            return jsonify({'success': False, 'message': 'Invalid username or password'})
    
    return render_template('login.html')

@app.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    
    if User.query.filter_by(username=username).first():
        return jsonify({'success': False, 'message': 'Username already exists'})
    
    user = User(username=username)
    user.set_password(password)
    
    db.session.add(user)
    db.session.commit()
    
    login_user(user)
    return jsonify({'success': True, 'message': 'Registration successful'})

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

# API Routes
@app.route('/api/chat', methods=['POST'])
@login_required
def send_message():
    data = request.get_json()
    content = data.get('content', '').strip()
    
    if not content:
        return jsonify({'success': False, 'message': 'Message cannot be empty'})
    
    # Get or create current session
    session = Session.query.filter_by(user_id=current_user.id).order_by(Session.started_at.desc()).first()
    if not session:
        session = Session(user_id=current_user.id)
        db.session.add(session)
        db.session.commit()
    
    # Save user message
    user_message = Message(
        user_id=current_user.id,
        session_id=session.id,
        content=content,
        message_type='text',
        is_bot=False
    )
    db.session.add(user_message)
    db.session.commit()
    
    # Generate bot response
    bot_response = chatbot.generate_response(content)
    
    # Save bot message
    bot_message = Message(
        user_id=current_user.id,
        session_id=session.id,
        content=bot_response,
        message_type='text',
        is_bot=True
    )
    db.session.add(bot_message)
    db.session.commit()
    
    return jsonify({
        'success': True,
        'user_message': user_message.to_dict(),
        'bot_message': bot_message.to_dict()
    })

@app.route('/api/messages')
@login_required
def get_messages():
    session_id = request.args.get('session_id')
    
    if session_id:
        messages = Message.query.filter_by(session_id=session_id).order_by(Message.timestamp.asc()).all()
    else:
        # Get latest session messages
        latest_session = Session.query.filter_by(user_id=current_user.id).order_by(Session.started_at.desc()).first()
        if latest_session:
            messages = Message.query.filter_by(session_id=latest_session.id).order_by(Message.timestamp.asc()).all()
        else:
            messages = []
    
    return jsonify([message.to_dict() for message in messages])

@app.route('/api/upload', methods=['POST'])
@login_required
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
        
        # Get or create current session
        session = Session.query.filter_by(user_id=current_user.id).order_by(Session.started_at.desc()).first()
        if not session:
            session = Session(user_id=current_user.id)
            db.session.add(session)
            db.session.commit()
        
        # Save file message
        message = Message(
            user_id=current_user.id,
            session_id=session.id,
            content=f"Shared file: {file.filename}",
            message_type='file',
            file_path=filename,
            file_name=file.filename,
            is_bot=False
        )
        db.session.add(message)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': message.to_dict(),
            'file_url': url_for('download_file', filename=filename)
        })

@app.route('/api/download/<filename>')
@login_required
def download_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

@app.route('/api/typing', methods=['POST'])
@login_required
def typing_indicator():
    data = request.get_json()
    is_typing = data.get('is_typing', False)
    
    # In a real application, you might want to broadcast this to other users
    # For now, we'll just return success
    return jsonify({'success': True, 'is_typing': is_typing})

@app.route('/api/analyze/<filename>')
@login_required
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
            
            # Save the analysis as a bot message
            bot_message = Message(
                content=analysis_text,
                is_bot=True,
                session_id=current_user.id,
                message_type='analysis',
                file_name=filename
            )
            db.session.add(bot_message)
            db.session.commit()
            
            return jsonify({
                'success': True,
                'analysis': analysis_result['analysis'],
                'bot_message': bot_message.to_dict()
            })
        else:
            return jsonify({
                'success': False,
                'error': analysis_result['error']
            })
            
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
