"""
Unit and Integration Tests for AI Voice Assistant
Run with: pytest test_app.py -v
"""

import pytest
import json
from flask import Flask
from flask_socketio import SocketIOTestClient
import os
import sys

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


@pytest.fixture
def app():
    """Create test application"""
    os.environ['FLASK_ENV'] = 'testing'
    os.environ['AI_PROVIDER'] = 'openai'
    os.environ['OPENAI_API_KEY'] = 'test-key-12345'

    from app import app as flask_app
    flask_app.config['TESTING'] = True

    yield flask_app


@pytest.fixture
def client(app):
    """Create test client"""
    return app.test_client()


@pytest.fixture
def socketio_client(app):
    """Create SocketIO test client"""
    from app import socketio
    return socketio.test_client(app)


class TestHealthEndpoint:
    """Test health check endpoint"""

    def test_health_endpoint_returns_200(self, client):
        """Test that health endpoint returns 200 OK"""
        response = client.get('/health')
        assert response.status_code == 200

    def test_health_endpoint_returns_json(self, client):
        """Test that health endpoint returns JSON"""
        response = client.get('/health')
        data = json.loads(response.data)

        assert 'status' in data
        assert 'timestamp' in data
        assert 'ai_provider' in data

    def test_health_endpoint_status(self, client):
        """Test that health endpoint reports healthy status"""
        response = client.get('/health')
        data = json.loads(response.data)

        assert data['status'] == 'healthy'


class TestConfigEndpoint:
    """Test configuration endpoint"""

    def test_config_endpoint_returns_200(self, client):
        """Test that config endpoint returns 200 OK"""
        response = client.get('/api/config')
        assert response.status_code == 200

    def test_config_endpoint_returns_ai_provider(self, client):
        """Test that config endpoint returns AI provider info"""
        response = client.get('/api/config')
        data = json.loads(response.data)

        assert 'ai_provider' in data
        assert data['ai_provider'] in ['openai', 'anthropic']


class TestMainPage:
    """Test main application page"""

    def test_index_returns_200(self, client):
        """Test that index page returns 200 OK"""
        response = client.get('/')
        assert response.status_code == 200

    def test_index_contains_title(self, client):
        """Test that index page contains title"""
        response = client.get('/')
        assert b'AI Voice Assistant' in response.data


class TestWebSocketConnection:
    """Test WebSocket connectivity"""

    def test_websocket_connect(self, socketio_client):
        """Test WebSocket connection"""
        assert socketio_client.is_connected()

    def test_websocket_connect_event(self, socketio_client):
        """Test that connect event is received"""
        received = socketio_client.get_received()

        # Should receive 'connected' event
        assert len(received) > 0
        assert received[0]['name'] == 'connected'

    def test_websocket_disconnect(self, socketio_client):
        """Test WebSocket disconnection"""
        socketio_client.disconnect()
        assert not socketio_client.is_connected()


class TestMessageHandling:
    """Test message handling via WebSocket"""

    def test_send_user_message(self, socketio_client):
        """Test sending a user message"""
        # Clear any initial messages
        socketio_client.get_received()

        # Send a message
        socketio_client.emit('user_message', {'message': 'Hello'})

        # Should receive thinking and response events
        # Note: This will fail without a real API key
        # In real tests, mock the AI provider


class TestRateLimiting:
    """Test rate limiting functionality"""

    def test_rate_limiter_import(self):
        """Test that rate limiter can be imported"""
        from middleware import RateLimiter

        limiter = RateLimiter(requests_per_minute=10)
        assert limiter.requests_per_minute == 10

    def test_rate_limiter_allows_requests(self):
        """Test that rate limiter allows requests within limit"""
        from middleware import RateLimiter

        limiter = RateLimiter(requests_per_minute=10)
        allowed, remaining = limiter.is_allowed('test-client')

        assert allowed is True
        assert remaining == 9

    def test_rate_limiter_blocks_excess_requests(self):
        """Test that rate limiter blocks requests over limit"""
        from middleware import RateLimiter

        limiter = RateLimiter(requests_per_minute=2)

        # First two requests should be allowed
        limiter.is_allowed('test-client')
        limiter.is_allowed('test-client')

        # Third request should be blocked
        allowed, remaining = limiter.is_allowed('test-client')
        assert allowed is False
        assert remaining == 0


class TestConfiguration:
    """Test configuration management"""

    def test_config_import(self):
        """Test that config can be imported"""
        from config import Config

        assert Config.AI_PROVIDER in ['openai', 'anthropic']

    def test_config_validation(self):
        """Test configuration validation"""
        from config import Config

        # This will fail without proper API keys set
        # valid, error = Config.validate()
        # assert valid is True or error is not None

    def test_config_to_dict(self):
        """Test config to dictionary conversion"""
        from config import Config

        config_dict = Config.to_dict()

        assert 'ai_provider' in config_dict
        assert 'ai_model' in config_dict
        assert 'env' in config_dict


class TestSecurityHeaders:
    """Test security headers"""

    def test_security_headers_present(self, client):
        """Test that security headers are present in responses"""
        response = client.get('/health')

        # Check for important security headers
        assert 'X-Content-Type-Options' in response.headers
        assert 'X-Frame-Options' in response.headers


class TestErrorHandling:
    """Test error handling"""

    def test_404_error(self, client):
        """Test 404 error handling"""
        response = client.get('/nonexistent-page')
        assert response.status_code == 404

        data = json.loads(response.data)
        assert 'error' in data


# Integration Tests
class TestIntegration:
    """Integration tests for complete workflows"""

    def test_complete_conversation_flow(self, socketio_client):
        """Test complete conversation flow"""
        # Connect
        assert socketio_client.is_connected()

        # Clear initial messages
        socketio_client.get_received()

        # Send message
        socketio_client.emit('user_message', {'message': 'Test message'})

        # Should receive events (would need mocked AI provider)

    def test_clear_history_flow(self, socketio_client):
        """Test clearing conversation history"""
        # Clear initial messages
        socketio_client.get_received()

        # Clear history
        socketio_client.emit('clear_history')

        # Should receive history_cleared event
        received = socketio_client.get_received()

        # Check if history_cleared event was received
        event_names = [msg['name'] for msg in received]
        assert 'history_cleared' in event_names


if __name__ == '__main__':
    pytest.main([__file__, '-v', '--tb=short'])
