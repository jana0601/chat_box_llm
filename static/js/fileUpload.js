// File upload functionality
document.addEventListener('DOMContentLoaded', function() {
    const fileBtn = document.getElementById('fileBtn');
    const fileUploadArea = document.getElementById('fileUploadArea');
    const fileDropZone = document.getElementById('fileDropZone');
    const fileInput = document.getElementById('fileInput');
    const chatMessages = document.getElementById('chatMessages');

    // Toggle file upload area
    fileBtn.addEventListener('click', function() {
        fileUploadArea.classList.toggle('active');
    });

    // File input change
    fileInput.addEventListener('change', handleFileSelect);

    // Drag and drop functionality
    fileDropZone.addEventListener('dragover', function(e) {
        e.preventDefault();
        fileDropZone.classList.add('drag-over');
    });

    fileDropZone.addEventListener('dragleave', function(e) {
        e.preventDefault();
        fileDropZone.classList.remove('drag-over');
    });

    fileDropZone.addEventListener('drop', function(e) {
        e.preventDefault();
        fileDropZone.classList.remove('drag-over');
        
        const files = e.dataTransfer.files;
        handleFiles(files);
    });

    // Click to upload
    fileDropZone.addEventListener('click', function() {
        fileInput.click();
    });

    // Close file upload area when clicking outside
    document.addEventListener('click', function(e) {
        if (!fileUploadArea.contains(e.target) && !fileBtn.contains(e.target)) {
            fileUploadArea.classList.remove('active');
        }
    });

    function handleFileSelect(e) {
        const files = e.target.files;
        handleFiles(files);
    }

    function handleFiles(files) {
        Array.from(files).forEach(file => {
            if (validateFile(file)) {
                uploadFile(file);
            }
        });
        
        // Reset file input
        fileInput.value = '';
        fileUploadArea.classList.remove('active');
    }

    function validateFile(file) {
        const maxSize = 16 * 1024 * 1024; // 16MB
        const allowedTypes = [
            'image/jpeg', 'image/png', 'image/gif', 'image/webp',
            'application/pdf', 'text/plain', 'application/msword',
            'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
            'application/vnd.ms-excel',
            'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            'application/zip', 'application/x-rar-compressed'
        ];

        if (file.size > maxSize) {
            showError(`File "${file.name}" is too large. Maximum size is 16MB.`);
            return false;
        }

        if (!allowedTypes.includes(file.type)) {
            showError(`File type "${file.type}" is not supported.`);
            return false;
        }

        return true;
    }

    async function uploadFile(file) {
        const formData = new FormData();
        formData.append('file', file);

        // Show upload progress
        const progressDiv = createProgressDiv(file.name);
        chatMessages.appendChild(progressDiv);
        scrollToBottom();

        try {
            const response = await fetch('/api/upload', {
                method: 'POST',
                body: formData
            });

            const data = await response.json();

            if (data.success) {
                // Remove progress div
                progressDiv.remove();
                
                // Add file message to chat
                addFileMessageToChat(data.message, data.file_url);
            } else {
                progressDiv.remove();
                showError('Failed to upload file: ' + data.message);
            }
        } catch (error) {
            progressDiv.remove();
            showError('An error occurred while uploading the file.');
        }
    }

    function createProgressDiv(fileName) {
        const progressDiv = document.createElement('div');
        progressDiv.className = 'upload-progress';
        progressDiv.innerHTML = `
            <div class="progress-content">
                <div class="progress-icon">📤</div>
                <div class="progress-info">
                    <div class="progress-text">Uploading ${fileName}...</div>
                    <div class="progress-bar">
                        <div class="progress-fill"></div>
                    </div>
                </div>
            </div>
        `;
        return progressDiv;
    }

    function addFileMessageToChat(message, fileUrl) {
        const messageDiv = document.createElement('div');
        messageDiv.className = 'message user-message';
        
        const timestamp = new Date(message.timestamp).toLocaleTimeString();
        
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
                        <div class="file-actions">
                            <a href="${fileUrl}" class="download-link" download>Download</a>
                            <button class="analyze-btn" onclick="analyzeDocument('${message.file_name}')">📊 Analyze</button>
                        </div>
                    </div>
                </div>
            </div>
        `;
        
        chatMessages.appendChild(messageDiv);
        scrollToBottom();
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

    function scrollToBottom() {
        const chatMessages = document.getElementById('chatMessages');
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }
});

// Global function for document analysis
async function analyzeDocument(filename) {
    const chatMessages = document.getElementById('chatMessages');
    
    // Show analysis progress
    const progressDiv = document.createElement('div');
    progressDiv.className = 'analysis-progress';
    progressDiv.innerHTML = `
        <div class="progress-content">
            <div class="progress-icon">🔍</div>
            <div class="progress-info">
                <div class="progress-text">Analyzing ${filename}...</div>
                <div class="progress-bar">
                    <div class="progress-fill"></div>
                </div>
            </div>
        </div>
    `;
    chatMessages.appendChild(progressDiv);
    scrollToBottom();
    
    try {
        const response = await fetch(`/api/analyze/${filename}`);
        const data = await response.json();
        
        // Remove progress div
        progressDiv.remove();
        
        if (data.success) {
            // Add analysis message to chat
            addAnalysisMessageToChat(data.bot_message);
        } else {
            showError('Failed to analyze document: ' + data.error);
        }
    } catch (error) {
        progressDiv.remove();
        showError('An error occurred while analyzing the document.');
    }
}

function addAnalysisMessageToChat(message) {
    const chatMessages = document.getElementById('chatMessages');
    const messageDiv = document.createElement('div');
    messageDiv.className = 'message bot-message';
    
    const timestamp = new Date(message.timestamp).toLocaleTimeString();
    
    messageDiv.innerHTML = `
        <div class="message-content">
            <div class="message-header">
                <span class="username">${message.username}</span>
                <span class="timestamp">${timestamp}</span>
            </div>
            <div class="message-text analysis-text">${message.content}</div>
        </div>
    `;
    
    chatMessages.appendChild(messageDiv);
    scrollToBottom();
}
