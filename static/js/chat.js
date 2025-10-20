// Chat functionality
document.addEventListener('DOMContentLoaded', function() {
    console.log('Chat.js loaded - DOM Content Loaded');
    
    const messageInput = document.getElementById('messageInput');
    const sendBtn = document.getElementById('sendBtn');
    const chatMessages = document.getElementById('chatMessages');
    const typingIndicator = document.getElementById('typingIndicator');
    const emojiBtn = document.getElementById('emojiBtn');
    const emojiPicker = document.getElementById('emojiPicker');
    const logoutBtn = document.getElementById('logoutBtn');
    
    // Debug: Check if elements exist
    console.log('Message input element:', messageInput);
    console.log('Send button element:', sendBtn);
    console.log('Chat messages element:', chatMessages);
    
    if (!messageInput) {
        console.error('ERROR: messageInput element not found!');
        return;
    }
    if (!sendBtn) {
        console.error('ERROR: sendBtn element not found!');
        return;
    }
    
    // Make sure input area is visible
    const inputArea = document.querySelector('.chat-input-area');
    if (inputArea) {
        inputArea.style.display = 'block';
        inputArea.style.visibility = 'visible';
        inputArea.style.opacity = '1';
        inputArea.style.height = 'auto';
        inputArea.style.minHeight = '80px';
        inputArea.style.background = 'white';
        inputArea.style.borderTop = '1px solid #e1e5e9';
        inputArea.style.padding = '20px 30px';
        console.log('Input area made visible with forced styling');
    } else {
        console.error('ERROR: Input area element not found!');
    }
    
    // Force input container visibility
    const inputContainer = document.querySelector('.input-container');
    if (inputContainer) {
        inputContainer.style.display = 'flex';
        inputContainer.style.visibility = 'visible';
        inputContainer.style.opacity = '1';
        console.log('Input container made visible');
    }
    
    // Force message input container visibility
    const messageInputContainer = document.querySelector('.message-input-container');
    if (messageInputContainer) {
        messageInputContainer.style.display = 'flex';
        messageInputContainer.style.visibility = 'visible';
        messageInputContainer.style.opacity = '1';
        messageInputContainer.style.background = '#f8f9fa';
        messageInputContainer.style.border = '2px solid #667eea';
        messageInputContainer.style.borderRadius = '25px';
        messageInputContainer.style.padding = '8px 15px';
        messageInputContainer.style.minHeight = '50px';
        console.log('Message input container made visible');
    }
    
    // Force textarea visibility
    if (messageInput) {
        messageInput.style.display = 'block';
        messageInput.style.visibility = 'visible';
        messageInput.style.opacity = '1';
        messageInput.style.width = 'auto';
        messageInput.style.minHeight = '20px';
        console.log('Textarea made visible');
    }
    
    // Force send button visibility
    if (sendBtn) {
        sendBtn.style.display = 'block';
        sendBtn.style.visibility = 'visible';
        sendBtn.style.opacity = '1';
        sendBtn.style.background = '#007bff';
        sendBtn.style.color = 'white';
        sendBtn.style.border = 'none';
        sendBtn.style.borderRadius = '25px';
        sendBtn.style.padding = '12px 25px';
        sendBtn.style.fontSize = '1rem';
        sendBtn.style.fontWeight = 'bold';
        console.log('Send button made visible with BLUE styling');
    }
    
    // Ensure input area is properly styled
    setTimeout(() => {
        if (messageInput && sendBtn) {
            messageInput.style.background = 'transparent';
            messageInput.style.border = 'none';
            console.log('Input area styling applied');
        }
    }, 500);
    
    let isTyping = false;
    let typingTimeout;

    // Load existing messages
    loadMessages();

    // Send message on button click
    sendBtn.addEventListener('click', sendMessage);

    // Send message on Enter key (but allow Shift+Enter for new line)
    messageInput.addEventListener('keydown', function(e) {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            sendMessage();
        }
    });

    // Auto-resize textarea
    messageInput.addEventListener('input', function() {
        this.style.height = 'auto';
        this.style.height = Math.min(this.scrollHeight, 120) + 'px';
        
        // Handle typing indicator
        handleTypingIndicator();
    });

    // Emoji picker
    emojiBtn.addEventListener('click', function() {
        emojiPicker.classList.toggle('active');
    });

    // Close emoji picker when clicking outside
    document.addEventListener('click', function(e) {
        if (!emojiPicker.contains(e.target) && !emojiBtn.contains(e.target)) {
            emojiPicker.classList.remove('active');
        }
    });

    // Emoji selection
    emojiPicker.addEventListener('click', function(e) {
        if (e.target.classList.contains('emoji')) {
            const emoji = e.target.dataset.emoji;
            messageInput.value += emoji;
            messageInput.focus();
            emojiPicker.classList.remove('active');
        }
    });

    // Logout functionality
    logoutBtn.addEventListener('click', function() {
        if (confirm('Are you sure you want to logout?')) {
            window.location.href = '/logout';
        }
    });

    async function sendMessage() {
        const content = messageInput.value.trim();
        if (!content) return;

        // Clear input and reset height
        messageInput.value = '';
        messageInput.style.height = 'auto';

        // Add user message to chat immediately
        addMessageToChat({
            content: content,
            is_bot: false,
            timestamp: new Date().toISOString(),
            username: 'You'
        });

        // Show typing indicator
        showTypingIndicator();

        try {
            const response = await fetch('/api/chat', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ content: content })
            });

            const data = await response.json();

            if (data.success) {
                // Hide typing indicator
                hideTypingIndicator();

                // Add bot response to chat
                setTimeout(() => {
                    addMessageToChat(data.bot_message);
                }, 1000); // Simulate typing delay
            } else {
                hideTypingIndicator();
                showError('Failed to send message: ' + data.message);
            }
        } catch (error) {
            hideTypingIndicator();
            showError('An error occurred while sending the message.');
        }
    }

    async function loadMessages() {
        try {
            const response = await fetch('/api/messages');
            const messages = await response.json();

            // Clear welcome message
            const welcomeMessage = chatMessages.querySelector('.welcome-message');
            if (welcomeMessage) {
                welcomeMessage.remove();
            }

            // Add all messages to chat
            messages.forEach(message => {
                addMessageToChat(message);
            });

            // Scroll to bottom
            scrollToBottom();
        } catch (error) {
            console.error('Error loading messages:', error);
        }
    }

    function addMessageToChat(message) {
        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${message.is_bot ? 'bot-message' : 'user-message'}`;
        
        const timestamp = new Date(message.timestamp).toLocaleTimeString();
        
        if (message.message_type === 'file') {
            messageDiv.innerHTML = `
                <div class="message-content">
                    <div class="message-header">
                        <span class="username">${message.username}</span>
                        <span class="timestamp">${timestamp}</span>
                    </div>
                    <div class="file-message">
                        <div class="file-icon">📎</div>
                        <div class="file-info">
                            <div class="file-name">${message.file_name}</div>
                            <a href="/api/download/${message.file_path}" class="download-link" download>Download</a>
                        </div>
                    </div>
                </div>
            `;
        } else {
            messageDiv.innerHTML = `
                <div class="message-content">
                    <div class="message-header">
                        <span class="username">${message.username}</span>
                        <span class="timestamp">${timestamp}</span>
                    </div>
                    <div class="message-text">${escapeHtml(message.content)}</div>
                </div>
            `;
        }
        
        chatMessages.appendChild(messageDiv);
        scrollToBottom();
    }

    function showTypingIndicator() {
        typingIndicator.style.display = 'flex';
        scrollToBottom();
    }

    function hideTypingIndicator() {
        typingIndicator.style.display = 'none';
    }

    function handleTypingIndicator() {
        if (!isTyping) {
            isTyping = true;
            // Send typing indicator to server
            fetch('/api/typing', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ is_typing: true })
            });
        }

        clearTimeout(typingTimeout);
        typingTimeout = setTimeout(() => {
            isTyping = false;
            // Send stop typing indicator to server
            fetch('/api/typing', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ is_typing: false })
            });
        }, 1000);
    }

    function scrollToBottom() {
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }

    function showError(message) {
        const errorDiv = document.createElement('div');
        errorDiv.className = 'error-message';
        errorDiv.textContent = message;
        chatMessages.appendChild(errorDiv);
        scrollToBottom();
        
        // Remove error message after 5 seconds
        setTimeout(() => {
            errorDiv.remove();
        }, 5000);
    }

    function escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }
});
