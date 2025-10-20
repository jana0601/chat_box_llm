# Chat Box LLM

A modern, responsive chatbot interface built with Flask backend and vanilla JavaScript frontend, featuring AI-powered conversations with MicroLlama integration.

![Chat Box Interface](interface.jpg)

## Overview

Chat Box LLM is a full-featured web application that provides an intelligent chat interface powered by local AI models. It offers both authenticated and simplified versions, making it perfect for personal use or integration into larger systems.

## Features

- **User Authentication**: Login and registration with secure password hashing
- **Real-time Chat**: Interactive chat interface with message bubbles
- **MicroLlama AI**: Powered by MicroLlama (300M parameters) for intelligent responses
- **File Sharing**: Upload and download files with drag-and-drop support
- **Document Analysis**: AI-powered analysis of uploaded documents (PDF, DOCX, TXT)
- **Rich Text Support**: Emoji picker and typing indicators
- **Message History**: Persistent storage of all conversations
- **Responsive Design**: Mobile-friendly interface that works on all devices
- **Modern UI**: Beautiful gradient design with smooth animations

## Tech Stack

- **Backend**: Python Flask with SQLAlchemy ORM
- **Frontend**: HTML5, CSS3, JavaScript (ES6+)
- **Database**: SQLite for development
- **AI Model**: MicroLlama (300M parameters) via Transformers
- **Authentication**: Flask-Login for session management
- **File Handling**: Werkzeug for secure file uploads

## Installation

1. Clone the repository:
```bash
git clone https://github.com/jana0601/chat_box_llm.git
cd chat_box_llm
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Run the application:

**Option A: Full-featured version with authentication**
```bash
python app.py
```

**Option B: Simplified version without authentication**
```bash
python app_simple.py
```

4. Open your browser and navigate to `http://localhost:5000`

## Usage

1. **Register/Login**: Create a new account or login with existing credentials
2. **Start Chatting**: Type messages in the input area and press Enter to send
3. **Add Emojis**: Click the emoji button to add emojis to your messages
4. **Share Files**: Click the attachment button or drag-and-drop files to share
5. **View History**: All your conversations are automatically saved

## File Structure

```
chat_box/
├── app.py                 # Main Flask application
├── models.py              # Database models
├── bot.py                 # Chatbot logic
├── requirements.txt       # Python dependencies
├── templates/
│   ├── index.html        # Main chat interface
│   └── login.html        # Authentication page
├── static/
│   ├── css/
│   │   └── style.css     # Main stylesheet
│   ├── js/
│   │   ├── chat.js       # Chat functionality
│   │   ├── auth.js       # Authentication logic
│   │   └── fileUpload.js # File upload handling
│   └── uploads/          # File storage directory
└── instance/
    └── chat.db           # SQLite database
```

## API Endpoints

- `POST /login` - User login
- `POST /register` - User registration
- `GET /logout` - User logout
- `POST /api/chat` - Send message to bot
- `GET /api/messages` - Retrieve message history
- `POST /api/upload` - Upload file
- `GET /api/download/<filename>` - Download file
- `POST /api/typing` - Typing indicator status

## Customization

### AI Model Configuration
Edit `.env` file to configure MicroLlama:
- Set `USE_LOCAL_MODEL=true` to enable MicroLlama
- Set `LOCAL_MODEL_NAME=keeeeenw/MicroLlama` for the model
- Add `REPLICATE_API_TOKEN` for cloud-based alternatives

### Styling
Modify `static/css/style.css` to change:
- Color scheme
- Layout dimensions
- Animation effects
- Mobile responsiveness

### Database
The application uses SQLite by default. To use PostgreSQL or MySQL:
1. Update `SQLALCHEMY_DATABASE_URI` in `app.py`
2. Install appropriate database driver
3. Update `requirements.txt`

## Security Features

- Password hashing with Werkzeug
- Secure file upload validation
- CSRF protection with Flask-WTF (can be added)
- Input sanitization and validation
- File type and size restrictions

## Browser Support

- Chrome 60+
- Firefox 55+
- Safari 12+
- Edge 79+

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

This project is open source and available under the MIT License.
