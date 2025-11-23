"""
Configuration Management
Centralized configuration for the application
"""

import os
from typing import Optional
from dotenv import load_dotenv

load_dotenv()


class Config:
    """Base configuration"""

    # Flask Configuration
    SECRET_KEY = os.getenv('SECRET_KEY', os.urandom(32).hex())
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB

    # Server Configuration
    HOST = os.getenv('HOST', '0.0.0.0')
    PORT = int(os.getenv('PORT', 5000))
    DEBUG = os.getenv('FLASK_DEBUG', 'False').lower() == 'true'
    ENV = os.getenv('FLASK_ENV', 'production')

    # CORS Configuration
    CORS_ORIGINS = os.getenv('CORS_ORIGINS', '*').split(',')

    # AI Provider Configuration
    AI_PROVIDER = os.getenv('AI_PROVIDER', 'openai').lower()

    # OpenAI Configuration
    OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')
    OPENAI_MODEL = os.getenv('OPENAI_MODEL', 'gpt-4o-mini')
    OPENAI_MAX_TOKENS = int(os.getenv('OPENAI_MAX_TOKENS', 1000))
    OPENAI_TEMPERATURE = float(os.getenv('OPENAI_TEMPERATURE', 0.7))

    # Anthropic Configuration
    ANTHROPIC_API_KEY = os.getenv('ANTHROPIC_API_KEY')
    ANTHROPIC_MODEL = os.getenv('ANTHROPIC_MODEL', 'claude-3-5-sonnet-20241022')
    ANTHROPIC_MAX_TOKENS = int(os.getenv('ANTHROPIC_MAX_TOKENS', 1000))

    # Session Configuration
    MAX_CONVERSATION_HISTORY = int(os.getenv('MAX_CONVERSATION_HISTORY', 20))
    SESSION_TIMEOUT = int(os.getenv('SESSION_TIMEOUT', 3600))  # 1 hour

    # Rate Limiting
    RATE_LIMIT_REQUESTS = int(os.getenv('RATE_LIMIT_REQUESTS', 100))
    RATE_LIMIT_PERIOD = int(os.getenv('RATE_LIMIT_PERIOD', 60))  # seconds

    # Logging Configuration
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    LOG_FILE = os.getenv('LOG_FILE', 'logs/app.log')
    LOG_MAX_BYTES = int(os.getenv('LOG_MAX_BYTES', 10485760))  # 10MB
    LOG_BACKUP_COUNT = int(os.getenv('LOG_BACKUP_COUNT', 5))

    # WebSocket Configuration
    SOCKETIO_ASYNC_MODE = 'eventlet'
    SOCKETIO_PING_TIMEOUT = 60
    SOCKETIO_PING_INTERVAL = 25
    SOCKETIO_MAX_HTTP_BUFFER_SIZE = 1e6

    # Security Configuration
    ENABLE_RATE_LIMITING = os.getenv('ENABLE_RATE_LIMITING', 'True').lower() == 'true'
    ENABLE_SECURITY_HEADERS = os.getenv('ENABLE_SECURITY_HEADERS', 'True').lower() == 'true'
    REQUIRE_HTTPS = os.getenv('REQUIRE_HTTPS', 'False').lower() == 'true'

    # Monitoring Configuration
    ENABLE_METRICS = os.getenv('ENABLE_METRICS', 'True').lower() == 'true'
    METRICS_PORT = int(os.getenv('METRICS_PORT', 9090))

    @classmethod
    def validate(cls) -> tuple[bool, Optional[str]]:
        """Validate configuration"""

        # Check AI provider configuration
        if cls.AI_PROVIDER == 'openai':
            if not cls.OPENAI_API_KEY:
                return False, "OPENAI_API_KEY is required when using OpenAI provider"
        elif cls.AI_PROVIDER == 'anthropic':
            if not cls.ANTHROPIC_API_KEY:
                return False, "ANTHROPIC_API_KEY is required when using Anthropic provider"
        else:
            return False, f"Invalid AI_PROVIDER: {cls.AI_PROVIDER}. Must be 'openai' or 'anthropic'"

        return True, None

    @classmethod
    def get_ai_config(cls) -> dict:
        """Get AI provider configuration"""
        if cls.AI_PROVIDER == 'openai':
            return {
                'provider': 'openai',
                'api_key': cls.OPENAI_API_KEY,
                'model': cls.OPENAI_MODEL,
                'max_tokens': cls.OPENAI_MAX_TOKENS,
                'temperature': cls.OPENAI_TEMPERATURE
            }
        elif cls.AI_PROVIDER == 'anthropic':
            return {
                'provider': 'anthropic',
                'api_key': cls.ANTHROPIC_API_KEY,
                'model': cls.ANTHROPIC_MODEL,
                'max_tokens': cls.ANTHROPIC_MAX_TOKENS
            }

    @classmethod
    def to_dict(cls) -> dict:
        """Convert config to dictionary (excluding sensitive data)"""
        return {
            'env': cls.ENV,
            'debug': cls.DEBUG,
            'ai_provider': cls.AI_PROVIDER,
            'ai_model': cls.OPENAI_MODEL if cls.AI_PROVIDER == 'openai' else cls.ANTHROPIC_MODEL,
            'max_conversation_history': cls.MAX_CONVERSATION_HISTORY,
            'rate_limiting_enabled': cls.ENABLE_RATE_LIMITING,
            'security_headers_enabled': cls.ENABLE_SECURITY_HEADERS,
            'metrics_enabled': cls.ENABLE_METRICS
        }


class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    ENV = 'development'
    LOG_LEVEL = 'DEBUG'


class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    ENV = 'production'
    REQUIRE_HTTPS = True


class TestingConfig(Config):
    """Testing configuration"""
    TESTING = True
    DEBUG = True
    ENV = 'testing'


# Configuration mapping
config_by_name = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': Config
}


def get_config(config_name: Optional[str] = None) -> Config:
    """Get configuration by name"""
    if config_name is None:
        config_name = os.getenv('FLASK_ENV', 'production')

    return config_by_name.get(config_name, Config)
