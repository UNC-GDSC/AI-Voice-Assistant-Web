"""
AI Voice Assistant - Enhanced Production Application
Full integration with metrics, middleware, and configuration
"""

import os
import logging
import structlog
import time
from datetime import datetime
from typing import Dict, List, Optional
from flask import Flask, render_template, request, jsonify, Response
from flask_socketio import SocketIO, emit, disconnect
from flask_cors import CORS
from dotenv import load_dotenv

# Import custom modules
from config import Config, get_config
from middleware import add_security_headers, rate_limiter, request_logger
from metrics import metrics_collector

# Load environment variables
load_dotenv()

# Get configuration
config = get_config()

# Validate configuration
valid, error = config.validate()
if not valid:
    print(f"Configuration error: {error}")
    print("Please check your .env file and ensure all required variables are set")
    exit(1)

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
app.config.from_object(config)

# CORS Configuration
CORS(app, resources={r"/*": {"origins": config.CORS_ORIGINS}})

# Initialize SocketIO with production settings
socketio = SocketIO(
    app,
    cors_allowed_origins=config.CORS_ORIGINS,
    async_mode=config.SOCKETIO_ASYNC_MODE,
    ping_timeout=config.SOCKETIO_PING_TIMEOUT,
    ping_interval=config.SOCKETIO_PING_INTERVAL,
    max_http_buffer_size=int(config.SOCKETIO_MAX_HTTP_BUFFER_SIZE)
)

# Session storage (in production, use Redis or similar)
sessions: Dict[str, Dict] = {}

# AI Provider Configuration
AI_PROVIDER = config.AI_PROVIDER
MAX_HISTORY = config.MAX_CONVERSATION_HISTORY


class AIProvider:
    """Abstract AI provider for conversation handling"""

    def __init__(self):
        self.config = config.get_ai_config()
        self.provider = self.config['provider']

        if self.provider == 'openai':
            from openai import OpenAI
            self.client = OpenAI(api_key=self.config['api_key'])
            self.model = self.config['model']
        elif self.provider == 'anthropic':
            from anthropic import Anthropic
            self.client = Anthropic(api_key=self.config['api_key'])
            self.model = self.config['model']
        else:
            raise ValueError(f"Unsupported AI provider: {self.provider}")

        logger.info("ai_provider_initialized", provider=self.provider, model=self.model)

    def get_response(self, messages: List[Dict]) -> str:
        """Get response from AI provider with metrics tracking"""
        start_time = time.time()
        success = False

        try:
            if self.provider == 'openai':
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    max_tokens=self.config['max_tokens'],
                    temperature=self.config.get('temperature', 0.7)
                )
                result = response.choices[0].message.content
                success = True
                return result

            elif self.provider == 'anthropic':
                # Anthropic requires system message separate
                system_msg = next((m['content'] for m in messages if m['role'] == 'system'), None)
                conv_messages = [m for m in messages if m['role'] != 'system']

                response = self.client.messages.create(
                    model=self.model,
                    max_tokens=self.config['max_tokens'],
                    system=system_msg or "You are a helpful voice assistant.",
                    messages=conv_messages
                )
                result = response.content[0].text
                success = True
                return result

        except Exception as e:
            logger.error("ai_request_failed", error=str(e), provider=self.provider)
            raise
        finally:
            duration = time.time() - start_time
            metrics_collector.record_ai_request(duration, success)


# Initialize AI provider
try:
    ai_provider = AIProvider()
except Exception as e:
    logger.error("ai_provider_initialization_failed", error=str(e))
    ai_provider = None


# Middleware
@app.before_request
def before_request():
    """Log and validate request"""
    request.start_time = time.time()

    # Log request
    request_logger.log_request({
        'method': request.method,
        'path': request.path,
        'ip': request.headers.get('X-Forwarded-For', request.remote_addr),
        'user_agent': request.headers.get('User-Agent', '')
    })


@app.after_request
def after_request(response):
    """Add security headers and log response"""
    # Add security headers
    if config.ENABLE_SECURITY_HEADERS:
        response = add_security_headers(response)

    # Record request metrics
    if hasattr(request, 'start_time'):
        duration = time.time() - request.start_time
        metrics_collector.record_request(
            request.path,
            duration,
            response.status_code
        )

    return response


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
        'active_sessions': len(sessions),
        'config': config.to_dict()
    }
    return jsonify(health_status), 200


@app.route('/api/config')
def get_config_endpoint():
    """Get client configuration"""
    return jsonify({
        'ai_provider': AI_PROVIDER,
        'model': ai_provider.model if ai_provider else None,
        'max_history': MAX_HISTORY
    })


@app.route('/metrics')
def metrics():
    """Prometheus-compatible metrics endpoint"""
    if not config.ENABLE_METRICS:
        return jsonify({'error': 'Metrics disabled'}), 404

    metrics_text = metrics_collector.get_prometheus_metrics()
    return Response(metrics_text, mimetype='text/plain')


@app.route('/api/stats')
def stats():
    """Get application statistics"""
    return jsonify(metrics_collector.get_metrics())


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

    # Record connection metrics
    metrics_collector.record_websocket_connection()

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

        # Record disconnection metrics
        metrics_collector.record_websocket_disconnection()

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

        # Record message received
        metrics_collector.record_message_received()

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

        # Record message sent
        metrics_collector.record_message_sent()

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
    log_level = config.LOG_LEVEL
    logging.basicConfig(
        level=getattr(logging, log_level),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(config.LOG_FILE),
            logging.StreamHandler()
        ]
    )

    logger.info("server_starting",
               host=config.HOST,
               port=config.PORT,
               debug=config.DEBUG,
               ai_provider=AI_PROVIDER,
               config=config.to_dict())

    # Run the application
    socketio.run(
        app,
        host=config.HOST,
        port=config.PORT,
        debug=config.DEBUG,
        allow_unsafe_werkzeug=True
    )
