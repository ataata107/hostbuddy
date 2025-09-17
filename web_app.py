"""
Agentic Merchant Chatbot - Web Interface
A Flask web application using LangChain agents with tools
"""

from flask import Flask, render_template, request, jsonify, session
from flask_cors import CORS
from chatbot import AgenticChatbotFactory
from config import Config
import uuid
import os

app = Flask(__name__)
app.secret_key = os.urandom(24)
CORS(app)

# Store chatbot instances per session
chatbots = {}

def get_chatbot(merchant_type: str = None):
    """Get or create an agentic chatbot instance for the current session"""
    session_id = session.get('session_id')
    if not session_id:
        session_id = str(uuid.uuid4())
        session['session_id'] = session_id
    
    if session_id not in chatbots:
        try:
            chatbots[session_id] = AgenticChatbotFactory.create_chatbot(merchant_type)
        except Exception as e:
            return None, str(e)
    
    return chatbots[session_id], None

@app.route('/')
def index():
    """Main page"""
    return render_template('index.html')

@app.route('/api/chat', methods=['POST'])
def chat():
    """Handle chat messages"""
    try:
        data = request.get_json()
        message = data.get('message', '').strip()
        merchant_type = data.get('merchant_type')
        
        if not message:
            return jsonify({'error': 'Message is required'}), 400
        
        # Get chatbot instance
        chatbot, error = get_chatbot(merchant_type)
        if error:
            return jsonify({'error': f'Failed to initialize chatbot: {error}'}), 500
        
        # Process the message
        response = chatbot.chat(message)
        
        return jsonify({
            'response': response,
            'merchant_type': merchant_type or Config.DEFAULT_MERCHANT_TYPE
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/tools', methods=['GET'])
def get_tools():
    """Get available tools"""
    try:
        merchant_type = request.args.get('merchant_type')
        chatbot, error = get_chatbot(merchant_type)
        if error:
            return jsonify({'error': f'Failed to initialize chatbot: {error}'}), 500
        
        tools = chatbot.get_available_tools()
        return jsonify({'tools': tools})
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/history', methods=['GET'])
def get_history():
    """Get conversation history"""
    try:
        merchant_type = request.args.get('merchant_type')
        chatbot, error = get_chatbot(merchant_type)
        if error:
            return jsonify({'error': f'Failed to initialize chatbot: {error}'}), 500
        
        history = chatbot.get_conversation_history()
        return jsonify({'history': history})
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/clear', methods=['POST'])
def clear_history():
    """Clear conversation history"""
    try:
        session_id = session.get('session_id')
        if session_id and session_id in chatbots:
            chatbots[session_id].clear_history()
        
        return jsonify({'status': 'success'})
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    try:
        Config.validate_config()
        return jsonify({'status': 'healthy', 'merchant_types': ['square', 'paypal']})
    except Exception as e:
        return jsonify({'status': 'unhealthy', 'error': str(e)}), 500

def create_html_template():
    """Create the HTML template for the agentic web interface"""
    html_content = '''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Agentic Merchant Chatbot</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            display: flex;
            justify-content: center;
            align-items: center;
        }
        
        .container {
            background: white;
            border-radius: 20px;
            box-shadow: 0 20px 40px rgba(0,0,0,0.1);
            width: 90%;
            max-width: 900px;
            height: 700px;
            display: flex;
            flex-direction: column;
            overflow: hidden;
        }
        
        .header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 20px;
            text-align: center;
        }
        
        .header h1 {
            font-size: 24px;
            margin-bottom: 10px;
        }
        
        .header .subtitle {
            font-size: 14px;
            opacity: 0.9;
            margin-bottom: 15px;
        }
        
        .merchant-selector {
            display: flex;
            gap: 10px;
            justify-content: center;
            margin-top: 10px;
        }
        
        .merchant-btn {
            background: rgba(255,255,255,0.2);
            border: 2px solid rgba(255,255,255,0.3);
            color: white;
            padding: 8px 16px;
            border-radius: 20px;
            cursor: pointer;
            transition: all 0.3s ease;
        }
        
        .merchant-btn.active {
            background: rgba(255,255,255,0.3);
            border-color: white;
        }
        
        .chat-container {
            flex: 1;
            display: flex;
            flex-direction: column;
            padding: 20px;
        }
        
        .chat-messages {
            flex: 1;
            overflow-y: auto;
            border: 1px solid #e0e0e0;
            border-radius: 10px;
            padding: 15px;
            margin-bottom: 15px;
            background: #f9f9f9;
        }
        
        .message {
            margin-bottom: 15px;
            padding: 10px 15px;
            border-radius: 15px;
            max-width: 80%;
            word-wrap: break-word;
        }
        
        .user-message {
            background: #667eea;
            color: white;
            margin-left: auto;
            text-align: right;
        }
        
        .bot-message {
            background: white;
            border: 1px solid #e0e0e0;
            margin-right: auto;
        }
        
        .tool-usage {
            background: #e3f2fd;
            border: 1px solid #bbdefb;
            color: #1976d2;
            font-size: 12px;
            padding: 5px 10px;
            border-radius: 10px;
            margin: 5px 0;
            font-style: italic;
        }
        
        .input-container {
            display: flex;
            gap: 10px;
        }
        
        .message-input {
            flex: 1;
            padding: 12px 15px;
            border: 2px solid #e0e0e0;
            border-radius: 25px;
            font-size: 14px;
            outline: none;
            transition: border-color 0.3s ease;
        }
        
        .message-input:focus {
            border-color: #667eea;
        }
        
        .send-btn {
            background: #667eea;
            color: white;
            border: none;
            padding: 12px 20px;
            border-radius: 25px;
            cursor: pointer;
            font-weight: bold;
            transition: background 0.3s ease;
        }
        
        .send-btn:hover {
            background: #5a6fd8;
        }
        
        .send-btn:disabled {
            background: #ccc;
            cursor: not-allowed;
        }
        
        .loading {
            display: none;
            text-align: center;
            color: #666;
            font-style: italic;
        }
        
        .error {
            background: #ffebee;
            color: #c62828;
            border: 1px solid #ffcdd2;
        }
        
        .tools-info {
            background: #f5f5f5;
            border: 1px solid #e0e0e0;
            border-radius: 10px;
            padding: 10px;
            margin-bottom: 15px;
            font-size: 12px;
            color: #666;
        }
        
        .clear-btn {
            background: #ff5722;
            color: white;
            border: none;
            padding: 8px 16px;
            border-radius: 15px;
            cursor: pointer;
            font-size: 12px;
            margin-left: 10px;
        }
        
        .clear-btn:hover {
            background: #e64a19;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🤖 Agentic Merchant Chatbot</h1>
            <div class="subtitle">Powered by LangChain with intelligent tools</div>
            <div class="merchant-selector">
                <button class="merchant-btn active" data-merchant="square">Square</button>
                <button class="merchant-btn" data-merchant="paypal">PayPal</button>
            </div>
        </div>
        
        <div class="chat-container">
            <div class="tools-info">
                <strong>🛠️ Available Tools:</strong> search_catalog, list_catalog, get_item_price, get_catalog_stats
                <button class="clear-btn" onclick="clearHistory()">Clear History</button>
            </div>
            
            <div class="chat-messages" id="chatMessages">
                <div class="message bot-message">
                    👋 Welcome! I'm an intelligent agent with tools to help you find information about our menu items. 
                    Try asking: "How much is the burrito?" or "What do you have?"
                </div>
            </div>
            
            <div class="loading" id="loading">🤖 Agent is thinking and using tools...</div>
            
            <div class="input-container">
                <input type="text" class="message-input" id="messageInput" 
                       placeholder="Ask about our menu items..." 
                       onkeypress="handleKeyPress(event)">
                <button class="send-btn" id="sendBtn" onclick="sendMessage()">Send</button>
            </div>
        </div>
    </div>

    <script>
        let currentMerchant = 'square';
        
        // Merchant selection
        document.querySelectorAll('.merchant-btn').forEach(btn => {
            btn.addEventListener('click', () => {
                document.querySelectorAll('.merchant-btn').forEach(b => b.classList.remove('active'));
                btn.classList.add('active');
                currentMerchant = btn.dataset.merchant;
                
                // Add a message about merchant change
                addMessage(`Switched to ${currentMerchant.toUpperCase()} merchant`, 'bot');
            });
        });
        
        function handleKeyPress(event) {
            if (event.key === 'Enter') {
                sendMessage();
            }
        }
        
        function addMessage(text, sender, toolInfo = null) {
            const chatMessages = document.getElementById('chatMessages');
            const messageDiv = document.createElement('div');
            messageDiv.className = `message ${sender}-message`;
            messageDiv.textContent = text;
            chatMessages.appendChild(messageDiv);
            
            // Add tool usage info if provided
            if (toolInfo) {
                const toolDiv = document.createElement('div');
                toolDiv.className = 'tool-usage';
                toolDiv.textContent = `🔧 Used tool: ${toolInfo}`;
                chatMessages.appendChild(toolDiv);
            }
            
            chatMessages.scrollTop = chatMessages.scrollHeight;
        }
        
        function showLoading() {
            document.getElementById('loading').style.display = 'block';
        }
        
        function hideLoading() {
            document.getElementById('loading').style.display = 'none';
        }
        
        async function sendMessage() {
            const messageInput = document.getElementById('messageInput');
            const sendBtn = document.getElementById('sendBtn');
            const message = messageInput.value.trim();
            
            if (!message) return;
            
            // Add user message
            addMessage(message, 'user');
            messageInput.value = '';
            
            // Disable input and show loading
            messageInput.disabled = true;
            sendBtn.disabled = true;
            showLoading();
            
            try {
                const response = await fetch('/api/chat', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({
                        message: message,
                        merchant_type: currentMerchant
                    })
                });
                
                const data = await response.json();
                
                if (response.ok) {
                    addMessage(data.response, 'bot');
                } else {
                    addMessage(`Error: ${data.error}`, 'error');
                }
                
            } catch (error) {
                addMessage(`Error: ${error.message}`, 'error');
            } finally {
                // Re-enable input
                messageInput.disabled = false;
                sendBtn.disabled = false;
                hideLoading();
                messageInput.focus();
            }
        }
        
        async function clearHistory() {
            try {
                await fetch('/api/clear', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    }
                });
                
                // Clear the chat messages
                const chatMessages = document.getElementById('chatMessages');
                chatMessages.innerHTML = '<div class="message bot-message">👋 History cleared! How can I help you?</div>';
                
            } catch (error) {
                console.error('Error clearing history:', error);
            }
        }
        
        // Focus on input when page loads
        document.getElementById('messageInput').focus();
    </script>
</body>
</html>'''
    
    with open('templates/index.html', 'w') as f:
        f.write(html_content)

if __name__ == '__main__':
    # Create templates directory if it doesn't exist
    os.makedirs('templates', exist_ok=True)
    
    # Create the HTML template
    create_html_template()
    
    print("🌐 Starting Agentic Merchant Chatbot Web Interface...")
    print("📱 Open your browser and go to: http://localhost:5002")
    app.run(debug=True, host='0.0.0.0', port=5002)