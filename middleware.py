"""
Security and Rate Limiting Middleware
Production-ready middleware for Flask application
"""

import time
import logging
from functools import wraps
from collections import defaultdict
from typing import Dict, Tuple
from flask import request, jsonify
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)


class RateLimiter:
    """
    In-memory rate limiter with sliding window algorithm
    For production, use Redis-based rate limiting
    """

    def __init__(self, requests_per_minute: int = 60):
        self.requests_per_minute = requests_per_minute
        self.requests: Dict[str, list] = defaultdict(list)
        self.window_size = 60  # seconds

    def is_allowed(self, identifier: str) -> Tuple[bool, int]:
        """
        Check if request is allowed for identifier
        Returns (allowed, remaining_requests)
        """
        now = time.time()
        window_start = now - self.window_size

        # Clean old requests
        self.requests[identifier] = [
            timestamp for timestamp in self.requests[identifier]
            if timestamp > window_start
        ]

        # Check if limit exceeded
        if len(self.requests[identifier]) >= self.requests_per_minute:
            return False, 0

        # Add current request
        self.requests[identifier].append(now)

        remaining = self.requests_per_minute - len(self.requests[identifier])
        return True, remaining

    def cleanup_old_entries(self):
        """Remove entries older than window size"""
        now = time.time()
        window_start = now - self.window_size

        for identifier in list(self.requests.keys()):
            self.requests[identifier] = [
                timestamp for timestamp in self.requests[identifier]
                if timestamp > window_start
            ]

            # Remove empty entries
            if not self.requests[identifier]:
                del self.requests[identifier]


# Global rate limiter instance
rate_limiter = RateLimiter(requests_per_minute=60)


def rate_limit(f):
    """Rate limiting decorator for routes"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        # Get client identifier (IP address or session ID)
        identifier = request.headers.get('X-Forwarded-For', request.remote_addr)

        # Check rate limit
        allowed, remaining = rate_limiter.is_allowed(identifier)

        if not allowed:
            logger.warning(f"Rate limit exceeded for {identifier}")
            return jsonify({
                'error': 'Rate limit exceeded',
                'message': 'Too many requests. Please try again later.'
            }), 429

        # Add rate limit headers
        response = f(*args, **kwargs)

        if hasattr(response, 'headers'):
            response.headers['X-RateLimit-Limit'] = str(rate_limiter.requests_per_minute)
            response.headers['X-RateLimit-Remaining'] = str(remaining)
            response.headers['X-RateLimit-Reset'] = str(int(time.time() + 60))

        return response

    return decorated_function


def add_security_headers(response):
    """Add security headers to response"""
    response.headers['X-Content-Type-Options'] = 'nosniff'
    response.headers['X-Frame-Options'] = 'DENY'
    response.headers['X-XSS-Protection'] = '1; mode=block'
    response.headers['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains'
    response.headers['Content-Security-Policy'] = "default-src 'self' 'unsafe-inline' 'unsafe-eval' https://cdn.socket.io; connect-src 'self' ws: wss:"
    response.headers['Referrer-Policy'] = 'strict-origin-when-cross-origin'
    response.headers['Permissions-Policy'] = 'microphone=(self), geolocation=(), camera=()'

    return response


def validate_api_key():
    """Validate API key if required"""
    # This is a placeholder for API key validation
    # Implement based on your authentication strategy
    api_key = request.headers.get('X-API-Key')

    # For now, we don't require API keys for the web interface
    # But this can be enabled for API endpoints

    return True


class RequestLogger:
    """Log requests for monitoring and debugging"""

    def __init__(self):
        self.request_count = 0
        self.error_count = 0
        self.start_time = time.time()

    def log_request(self, request_data: dict):
        """Log incoming request"""
        self.request_count += 1

        logger.info(
            "request_received",
            extra={
                'method': request_data.get('method'),
                'path': request_data.get('path'),
                'ip': request_data.get('ip'),
                'user_agent': request_data.get('user_agent'),
                'request_number': self.request_count
            }
        )

    def log_error(self, error_data: dict):
        """Log error"""
        self.error_count += 1

        logger.error(
            "request_error",
            extra={
                'error': error_data.get('error'),
                'path': error_data.get('path'),
                'ip': error_data.get('ip'),
                'error_number': self.error_count
            }
        )

    def get_stats(self) -> dict:
        """Get current statistics"""
        uptime = time.time() - self.start_time

        return {
            'total_requests': self.request_count,
            'total_errors': self.error_count,
            'error_rate': self.error_count / max(self.request_count, 1),
            'uptime_seconds': uptime,
            'requests_per_second': self.request_count / max(uptime, 1)
        }


# Global request logger instance
request_logger = RequestLogger()
