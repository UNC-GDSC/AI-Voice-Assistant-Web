"""
AI Voice Assistant - Main Application
Production-ready Flask server with WebSocket support and AI integration
"""

import os
import logging
import structlog
from datetime import datetime
from typing import Dict, List, Optional
from flask import Flask, render_template, request, jsonify
from flask_socketio import SocketIO, emit, disconnect
from flask_cors import CORS
from dotenv import load_dotenv
import secrets

# Load environment variables
load_dotenv()

# Configure structured logging
structlog.configure(
    processors=[
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.add_log_level,
        structlog.processors.JSONRenderer()
    ]
)
logger = structlog.get_logger()

# Initialize Flask app
app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', secrets.token_hex(32))
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max request size

# CORS Configuration
cors_origins = os.getenv('CORS_ORIGINS', '*').split(',')
CORS(app, resources={r"/*": {"origins": cors_origins}})

# Initialize SocketIO with production settings
socketio = SocketIO(
    app,
    cors_allowed_origins=cors_origins,
    async_mode='eventlet',
    ping_timeout=60,
    ping_interval=25,
    max_http_buffer_size=1e6
)

# Session storage (in production, use Redis or similar)
sessions: Dict[str, Dict] = {}

# AI Provider Configuration
AI_PROVIDER = os.getenv('AI_PROVIDER', 'openai').lower()
MAX_HISTORY = int(os.getenv('MAX_CONVERSATION_HISTORY', '20'))


class AIProvider:
    """Abstract AI provider for conversation handling"""

    def __init__(self):
        self.provider = AI_PROVIDER

        if self.provider == 'openai':
            from openai import OpenAI
            self.client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
            self.model = os.getenv('OPENAI_MODEL', 'gpt-4o-mini')
        elif self.provider == 'anthropic':
            from anthropic import Anthropic
            self.client = Anthropic(api_key=os.getenv('ANTHROPIC_API_KEY'))
            self.model = os.getenv('ANTHROPIC_MODEL', 'claude-3-5-sonnet-20241022')
        else:
            raise ValueError(f"Unsupported AI provider: {self.provider}")

        logger.info("ai_provider_initialized", provider=self.provider, model=self.model)

    def get_response(self, messages: List[Dict], max_tokens: int = 1000) -> str:
        """Get response from AI provider"""
        try:
            if self.provider == 'openai':
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    max_tokens=max_tokens,
                    temperature=0.7
                )
                return response.choices[0].message.content

            elif self.provider == 'anthropic':
                # Anthropic requires system message separate
                system_msg = next((m['content'] for m in messages if m['role'] == 'system'), None)
                conv_messages = [m for m in messages if m['role'] != 'system']

                response = self.client.messages.create(
                    model=self.model,
                    max_tokens=max_tokens,
                    system=system_msg or "You are a helpful voice assistant.",
                    messages=conv_messages
                )
                return response.content[0].text

        except Exception as e:
            logger.error("ai_request_failed", error=str(e), provider=self.provider)
            raise


# Initialize AI provider
try:
    ai_provider = AIProvider()
except Exception as e:
    logger.error("ai_provider_initialization_failed", error=str(e))
    ai_provider = None


# Routes
@app.route('/')
def index():
    """Serve the main application page"""
    return render_template('index.html')


@app.route('/health')
def health():
    """Health check endpoint for monitoring"""
    health_status = {
        'status': 'healthy',
        'timestamp': datetime.utcnow().isoformat(),
        'ai_provider': AI_PROVIDER,
        'ai_available': ai_provider is not None,
        'active_sessions': len(sessions)
    }
    return jsonify(health_status), 200


@app.route('/api/config')
def get_config():
    """Get client configuration"""
    return jsonify({
        'ai_provider': AI_PROVIDER,
        'model': ai_provider.model if ai_provider else None,
        'max_history': MAX_HISTORY
    })


# WebSocket Event Handlers
@socketio.on('connect')
def handle_connect():
    """Handle client connection"""
    session_id = request.sid
    sessions[session_id] = {
        'connected_at': datetime.utcnow().isoformat(),
        'conversation_history': [
            {
                'role': 'system',
                'content': 'You are a helpful, friendly voice assistant. Keep your responses concise and conversational, suitable for speech. Avoid using markdown formatting or special characters in your responses.'
            }
        ],
        'message_count': 0
    }

    logger.info("client_connected", session_id=session_id)
    emit('connected', {'session_id': session_id, 'status': 'connected'})


@socketio.on('disconnect')
def handle_disconnect():
    """Handle client disconnection"""
    session_id = request.sid
    if session_id in sessions:
        logger.info("client_disconnected",
                   session_id=session_id,
                   message_count=sessions[session_id]['message_count'])
        del sessions[session_id]


@socketio.on('user_message')
def handle_message(data):
    """Handle incoming user message"""
    session_id = request.sid

    if session_id not in sessions:
        emit('error', {'message': 'Session not found'})
        return

    try:
        user_message = data.get('message', '').strip()

        if not user_message:
            emit('error', {'message': 'Empty message received'})
            return

        if not ai_provider:
            emit('error', {'message': 'AI provider not available'})
            return

        # Log incoming message
        logger.info("user_message_received",
                   session_id=session_id,
                   message_length=len(user_message))

        # Add user message to conversation history
        session = sessions[session_id]
        session['conversation_history'].append({
            'role': 'user',
            'content': user_message
        })
        session['message_count'] += 1

        # Trim history if too long
        if len(session['conversation_history']) > MAX_HISTORY:
            # Keep system message and recent messages
            system_msg = session['conversation_history'][0]
            recent_messages = session['conversation_history'][-(MAX_HISTORY-1):]
            session['conversation_history'] = [system_msg] + recent_messages

        # Get AI response
        emit('assistant_thinking', {'status': 'processing'})

        ai_response = ai_provider.get_response(session['conversation_history'])

        # Add assistant response to history
        session['conversation_history'].append({
            'role': 'assistant',
            'content': ai_response
        })

        # Send response back to client
        emit('assistant_response', {
            'message': ai_response,
            'timestamp': datetime.utcnow().isoformat()
        })

        logger.info("assistant_response_sent",
                   session_id=session_id,
                   response_length=len(ai_response))

    except Exception as e:
        logger.error("message_handling_error",
                    session_id=session_id,
                    error=str(e))
        emit('error', {'message': 'Failed to process message. Please try again.'})


@socketio.on('clear_history')
def handle_clear_history():
    """Clear conversation history for the session"""
    session_id = request.sid

    if session_id in sessions:
        sessions[session_id]['conversation_history'] = [
            sessions[session_id]['conversation_history'][0]  # Keep system message
        ]
        sessions[session_id]['message_count'] = 0

        emit('history_cleared', {'status': 'success'})
        logger.info("history_cleared", session_id=session_id)


@socketio.on('ping')
def handle_ping():
    """Handle ping for connection keep-alive"""
    emit('pong', {'timestamp': datetime.utcnow().isoformat()})


# Error Handlers
@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Not found'}), 404


@app.errorhandler(500)
def internal_error(error):
    logger.error("internal_server_error", error=str(error))
    return jsonify({'error': 'Internal server error'}), 500


@socketio.on_error_default
def default_error_handler(e):
    """Handle WebSocket errors"""
    logger.error("websocket_error", error=str(e), session_id=request.sid)
    emit('error', {'message': 'An error occurred. Please refresh and try again.'})


if __name__ == '__main__':
    # Setup logging directory
    os.makedirs('logs', exist_ok=True)

    # Configure file logging
    log_level = os.getenv('LOG_LEVEL', 'INFO')
    logging.basicConfig(
        level=getattr(logging, log_level),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(os.getenv('LOG_FILE', 'logs/app.log')),
            logging.StreamHandler()
        ]
    )

    # Get configuration
    host = os.getenv('HOST', '0.0.0.0')
    port = int(os.getenv('PORT', 5000))
    debug = os.getenv('FLASK_DEBUG', 'False').lower() == 'true'

    logger.info("server_starting",
               host=host,
               port=port,
               debug=debug,
               ai_provider=AI_PROVIDER)

    # Run the application
    socketio.run(app, host=host, port=port, debug=debug, allow_unsafe_werkzeug=True)
