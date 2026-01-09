"""
Performance Monitor for ML Pipeline
Tracks latency, throughput, and resource usage
"""
import time
import logging
from typing import Dict, Any, List, Optional
from collections import deque
import statistics

logger = logging.getLogger(__name__)


class PerformanceMonitor:
    """
    Monitors performance metrics for ML pipeline
    Tracks latency, throughput, and resource usage
    """
    
    def __init__(self, enabled: bool = True, history_size: int = 100):
        """
        Initialize performance monitor
        
        Args:
            enabled: Whether monitoring is enabled
            history_size: Number of recent measurements to keep
        """
        self.enabled = enabled
        self.history_size = history_size
        
        # Latency tracking
        self.latencies: deque = deque(maxlen=history_size)
        self.yolo_latencies: deque = deque(maxlen=history_size)
        self.cnn_latencies: deque = deque(maxlen=history_size)
        
        # Throughput tracking
        self.request_count = 0
        self.start_time = time.time()
        
        # Error tracking
        self.error_count = 0
        
        logger.info(f"PerformanceMonitor initialized (enabled={enabled})")
    
    def start_timer(self) -> float:
        """
        Start a timer
        
        Returns:
            Current timestamp
        """
        return time.time()
    
    def end_timer(self, start_time: float, component: Optional[str] = None) -> float:
        """
        End a timer and record latency
        
        Args:
            start_time: Start timestamp from start_timer()
            component: Component name ('yolo', 'cnn', or None for total)
        
        Returns:
            Elapsed time in seconds
        """
        elapsed = time.time() - start_time
        
        if not self.enabled:
            return elapsed
        
        # Record latency
        self.latencies.append(elapsed)
        
        # Record component-specific latency
        if component == "yolo":
            self.yolo_latencies.append(elapsed)
        elif component == "cnn":
            self.cnn_latencies.append(elapsed)
        
        return elapsed
    
    def record_request(self) -> None:
        """Record a new request"""
        if self.enabled:
            self.request_count += 1
    
    def record_error(self) -> None:
        """Record an error"""
        if self.enabled:
            self.error_count += 1
    
    def get_latency_stats(self, component: Optional[str] = None) -> Dict[str, float]:
        """
        Get latency statistics
        
        Args:
            component: Component name ('yolo', 'cnn', or None for total)
        
        Returns:
            Dictionary with latency statistics
        """
        if component == "yolo":
            latencies = list(self.yolo_latencies)
        elif component == "cnn":
            latencies = list(self.cnn_latencies)
        else:
            latencies = list(self.latencies)
        
        if not latencies:
            return {
                "count": 0,
                "mean": 0.0,
                "median": 0.0,
                "min": 0.0,
                "max": 0.0,
                "std": 0.0
            }
        
        return {
            "count": len(latencies),
            "mean": statistics.mean(latencies),
            "median": statistics.median(latencies),
            "min": min(latencies),
            "max": max(latencies),
            "std": statistics.stdev(latencies) if len(latencies) > 1 else 0.0
        }
    
    def get_throughput(self) -> Dict[str, Any]:
        """
        Get throughput statistics
        
        Returns:
            Dictionary with throughput statistics
        """
        elapsed_time = time.time() - self.start_time
        requests_per_second = self.request_count / elapsed_time if elapsed_time > 0 else 0
        
        return {
            "total_requests": self.request_count,
            "elapsed_time": elapsed_time,
            "requests_per_second": requests_per_second,
            "error_count": self.error_count,
            "error_rate": (self.error_count / self.request_count * 100) if self.request_count > 0 else 0
        }
    
    def get_summary(self) -> Dict[str, Any]:
        """
        Get complete performance summary
        
        Returns:
            Dictionary with all performance metrics
        """
        throughput = self.get_throughput()
        latency_stats = self.get_latency_stats()
        
        summary = {
            "enabled": self.enabled,
            "latency": {
                "total": latency_stats,
                "yolo": self.get_latency_stats("yolo"),
                "cnn": self.get_latency_stats("cnn")
            },
            "throughput": throughput,
            "total_requests": self.request_count,
            "error_count": self.error_count
        }
        
        # Add computed metrics
        if latency_stats["count"] > 0:
            summary["avg_latency"] = latency_stats["mean"]
            summary["throughput"] = throughput.get("requests_per_second", 0)
        
        return summary
    
    def reset(self) -> None:
        """Reset all metrics"""
        self.latencies.clear()
        self.yolo_latencies.clear()
        self.cnn_latencies.clear()
        self.request_count = 0
        self.error_count = 0
        self.start_time = time.time()
        logger.info("PerformanceMonitor reset")










        self.start_time = time.time()
        logger.info("PerformanceMonitor reset")










        self.start_time = time.time()
        logger.info("PerformanceMonitor reset")









