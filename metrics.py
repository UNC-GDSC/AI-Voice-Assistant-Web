"""
Metrics and Monitoring Module
Prometheus-compatible metrics for production monitoring
"""

import time
import psutil
import threading
from typing import Dict
from collections import defaultdict
from datetime import datetime


class MetricsCollector:
    """
    Collect and expose application metrics
    """

    def __init__(self):
        self.start_time = time.time()

        # Request metrics
        self.total_requests = 0
        self.total_errors = 0
        self.requests_by_endpoint = defaultdict(int)
        self.errors_by_endpoint = defaultdict(int)

        # WebSocket metrics
        self.active_connections = 0
        self.total_connections = 0
        self.total_messages_sent = 0
        self.total_messages_received = 0

        # AI metrics
        self.ai_requests = 0
        self.ai_errors = 0
        self.ai_response_times = []

        # System metrics
        self.lock = threading.Lock()

    def record_request(self, endpoint: str, duration: float, status_code: int):
        """Record HTTP request"""
        with self.lock:
            self.total_requests += 1
            self.requests_by_endpoint[endpoint] += 1

            if status_code >= 400:
                self.total_errors += 1
                self.errors_by_endpoint[endpoint] += 1

    def record_websocket_connection(self):
        """Record new WebSocket connection"""
        with self.lock:
            self.active_connections += 1
            self.total_connections += 1

    def record_websocket_disconnection(self):
        """Record WebSocket disconnection"""
        with self.lock:
            self.active_connections = max(0, self.active_connections - 1)

    def record_message_sent(self):
        """Record message sent"""
        with self.lock:
            self.total_messages_sent += 1

    def record_message_received(self):
        """Record message received"""
        with self.lock:
            self.total_messages_received += 1

    def record_ai_request(self, duration: float, success: bool):
        """Record AI API request"""
        with self.lock:
            self.ai_requests += 1
            if not success:
                self.ai_errors += 1

            self.ai_response_times.append(duration)

            # Keep only last 1000 response times
            if len(self.ai_response_times) > 1000:
                self.ai_response_times = self.ai_response_times[-1000:]

    def get_system_metrics(self) -> Dict:
        """Get system resource metrics"""
        try:
            cpu_percent = psutil.cpu_percent(interval=0.1)
            memory = psutil.virtual_memory()
            disk = psutil.disk_usage('/')

            return {
                'cpu_usage_percent': cpu_percent,
                'memory_usage_percent': memory.percent,
                'memory_available_mb': memory.available / (1024 * 1024),
                'disk_usage_percent': disk.percent,
                'disk_free_gb': disk.free / (1024 * 1024 * 1024)
            }
        except Exception as e:
            return {
                'error': str(e)
            }

    def get_metrics(self) -> Dict:
        """Get all metrics"""
        uptime = time.time() - self.start_time

        with self.lock:
            avg_response_time = (
                sum(self.ai_response_times) / len(self.ai_response_times)
                if self.ai_response_times else 0
            )

            metrics = {
                # Application info
                'uptime_seconds': uptime,
                'timestamp': datetime.utcnow().isoformat(),

                # Request metrics
                'total_requests': self.total_requests,
                'total_errors': self.total_errors,
                'error_rate': self.total_errors / max(self.total_requests, 1),
                'requests_per_second': self.total_requests / max(uptime, 1),

                # WebSocket metrics
                'active_connections': self.active_connections,
                'total_connections': self.total_connections,
                'total_messages_sent': self.total_messages_sent,
                'total_messages_received': self.total_messages_received,

                # AI metrics
                'ai_requests': self.ai_requests,
                'ai_errors': self.ai_errors,
                'ai_error_rate': self.ai_errors / max(self.ai_requests, 1),
                'ai_avg_response_time': avg_response_time,

                # Top endpoints
                'top_endpoints': dict(
                    sorted(
                        self.requests_by_endpoint.items(),
                        key=lambda x: x[1],
                        reverse=True
                    )[:10]
                ),

                # System metrics
                'system': self.get_system_metrics()
            }

        return metrics

    def get_prometheus_metrics(self) -> str:
        """
        Get metrics in Prometheus format
        """
        metrics = self.get_metrics()

        lines = [
            "# HELP app_uptime_seconds Application uptime in seconds",
            "# TYPE app_uptime_seconds gauge",
            f"app_uptime_seconds {metrics['uptime_seconds']}",
            "",
            "# HELP app_total_requests Total number of HTTP requests",
            "# TYPE app_total_requests counter",
            f"app_total_requests {metrics['total_requests']}",
            "",
            "# HELP app_total_errors Total number of errors",
            "# TYPE app_total_errors counter",
            f"app_total_errors {metrics['total_errors']}",
            "",
            "# HELP app_active_connections Active WebSocket connections",
            "# TYPE app_active_connections gauge",
            f"app_active_connections {metrics['active_connections']}",
            "",
            "# HELP app_total_messages_sent Total messages sent",
            "# TYPE app_total_messages_sent counter",
            f"app_total_messages_sent {metrics['total_messages_sent']}",
            "",
            "# HELP app_total_messages_received Total messages received",
            "# TYPE app_total_messages_received counter",
            f"app_total_messages_received {metrics['total_messages_received']}",
            "",
            "# HELP app_ai_requests Total AI API requests",
            "# TYPE app_ai_requests counter",
            f"app_ai_requests {metrics['ai_requests']}",
            "",
            "# HELP app_ai_errors Total AI API errors",
            "# TYPE app_ai_errors counter",
            f"app_ai_errors {metrics['ai_errors']}",
            "",
            "# HELP app_ai_avg_response_time Average AI response time",
            "# TYPE app_ai_avg_response_time gauge",
            f"app_ai_avg_response_time {metrics['ai_avg_response_time']}",
            "",
        ]

        # System metrics
        system = metrics['system']
        if 'error' not in system:
            lines.extend([
                "# HELP system_cpu_usage_percent CPU usage percentage",
                "# TYPE system_cpu_usage_percent gauge",
                f"system_cpu_usage_percent {system['cpu_usage_percent']}",
                "",
                "# HELP system_memory_usage_percent Memory usage percentage",
                "# TYPE system_memory_usage_percent gauge",
                f"system_memory_usage_percent {system['memory_usage_percent']}",
                "",
                "# HELP system_disk_usage_percent Disk usage percentage",
                "# TYPE system_disk_usage_percent gauge",
                f"system_disk_usage_percent {system['disk_usage_percent']}",
                "",
            ])

        return "\n".join(lines)

    def reset_metrics(self):
        """Reset all metrics (for testing)"""
        with self.lock:
            self.total_requests = 0
            self.total_errors = 0
            self.requests_by_endpoint.clear()
            self.errors_by_endpoint.clear()
            self.ai_requests = 0
            self.ai_errors = 0
            self.ai_response_times.clear()


# Global metrics collector
metrics_collector = MetricsCollector()
