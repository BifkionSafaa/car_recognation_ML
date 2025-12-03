"""
Device Optimizer for ML Pipeline
Automatically detects and optimizes for GPU/CPU
"""
import logging
from typing import Dict, Any, Optional, List
import platform

logger = logging.getLogger(__name__)

# Try to import TensorFlow for GPU detection
try:
    import tensorflow as tf
    TENSORFLOW_AVAILABLE = True
except ImportError:
    TENSORFLOW_AVAILABLE = False

# Try to import PyTorch for GPU detection
try:
    import torch
    TORCH_AVAILABLE = True
except ImportError:
    TORCH_AVAILABLE = False


class DeviceOptimizer:
    """
    Automatically detects available hardware and optimizes ML pipeline configuration
    """
    
    def __init__(self):
        """Initialize device optimizer"""
        self.device_info = self._detect_devices()
        self.optimal_config = self._get_optimal_config()
        logger.info(f"DeviceOptimizer initialized: {self.device_info}")
    
    def _detect_devices(self) -> Dict[str, Any]:
        """
        Detect available hardware devices
        
        Returns:
            Dictionary with device information
        """
        info = {
            "cpu_count": platform.processor(),
            "platform": platform.system(),
            "gpu_available": False,
            "gpu_name": None,
            "gpu_memory": None,
            "tensorflow_gpu": False,
            "torch_gpu": False,
            "device_type": "cpu"
        }
        
        # Detect TensorFlow GPU
        if TENSORFLOW_AVAILABLE:
            try:
                gpus = tf.config.list_physical_devices('GPU')
                if gpus:
                    info["tensorflow_gpu"] = True
                    info["gpu_available"] = True
                    info["device_type"] = "gpu"
                    
                    # Get GPU details
                    try:
                        gpu_details = tf.config.experimental.get_device_details(gpus[0])
                        info["gpu_name"] = gpu_details.get('device_name', 'Unknown GPU')
                    except:
                        info["gpu_name"] = "GPU (TensorFlow)"
                    
                    # Get GPU memory
                    try:
                        for gpu in gpus:
                            tf.config.experimental.set_memory_growth(gpu, True)
                        info["gpu_memory"] = "Dynamic"
                    except:
                        pass
                    
                    logger.info(f"✅ TensorFlow GPU detected: {info['gpu_name']}")
            except Exception as e:
                logger.warning(f"Could not detect TensorFlow GPU: {e}")
        
        # Detect PyTorch GPU
        if TORCH_AVAILABLE:
            try:
                if torch.cuda.is_available():
                    info["torch_gpu"] = True
                    info["gpu_available"] = True
                    info["device_type"] = "gpu"
                    
                    if not info["gpu_name"]:
                        info["gpu_name"] = torch.cuda.get_device_name(0)
                    
                    if not info["gpu_memory"]:
                        gpu_memory = torch.cuda.get_device_properties(0).total_memory / (1024**3)
                        info["gpu_memory"] = f"{gpu_memory:.1f} GB"
                    
                    logger.info(f"✅ PyTorch GPU detected: {info['gpu_name']}")
            except Exception as e:
                logger.warning(f"Could not detect PyTorch GPU: {e}")
        
        return info
    
    def _get_optimal_config(self) -> Dict[str, Any]:
        """
        Get optimal configuration based on available hardware
        
        Returns:
            Dictionary with optimal configuration
        """
        config = {
            "device": "cpu",
            "batch_size": 8,
            "num_workers": 0,
            "prefetch_factor": 2,
            "pin_memory": False,
            "use_mixed_precision": False,
            "optimize_memory": True
        }
        
        if self.device_info["gpu_available"]:
            # GPU configuration
            config["device"] = "cuda" if TORCH_AVAILABLE else "gpu"
            config["batch_size"] = 16  # Larger batch size for GPU
            config["num_workers"] = 4  # More workers for GPU
            config["prefetch_factor"] = 4
            config["pin_memory"] = True
            config["use_mixed_precision"] = True  # Use FP16 for faster training
            config["optimize_memory"] = False  # GPU has more memory
            
            logger.info("✅ GPU configuration optimized")
        else:
            # CPU configuration
            config["device"] = "cpu"
            config["batch_size"] = 8  # Smaller batch size for CPU
            config["num_workers"] = 2  # Fewer workers for CPU
            config["prefetch_factor"] = 2
            config["pin_memory"] = False
            config["use_mixed_precision"] = False
            config["optimize_memory"] = True  # Optimize memory for CPU
            
            logger.info("✅ CPU configuration optimized")
        
        return config
    
    def get_yolo_device(self) -> str:
        """
        Get optimal device string for YOLO
        
        Returns:
            Device string ('cuda', 'mps', or 'cpu')
        """
        if self.device_info["gpu_available"]:
            if TORCH_AVAILABLE and torch.cuda.is_available():
                return "cuda"
            elif TORCH_AVAILABLE and hasattr(torch.backends, 'mps') and torch.backends.mps.is_available():
                return "mps"  # Apple Silicon
            elif TENSORFLOW_AVAILABLE:
                return "gpu"
        return "cpu"
    
    def get_tensorflow_device(self) -> str:
        """
        Get optimal device string for TensorFlow
        
        Returns:
            Device string ('/GPU:0' or '/CPU:0')
        """
        if self.device_info["gpu_available"] and TENSORFLOW_AVAILABLE:
            return "/GPU:0"
        return "/CPU:0"
    
    def configure_tensorflow(self) -> None:
        """
        Configure TensorFlow for optimal performance
        """
        if not TENSORFLOW_AVAILABLE:
            return
        
        try:
            if self.device_info["gpu_available"]:
                # Enable mixed precision for GPU
                if self.optimal_config["use_mixed_precision"]:
                    try:
                        tf.keras.mixed_precision.set_global_policy('mixed_float16')
                        logger.info("✅ Mixed precision enabled for GPU")
                    except:
                        pass
                
                # Set memory growth to avoid OOM
                gpus = tf.config.list_physical_devices('GPU')
                for gpu in gpus:
                    tf.config.experimental.set_memory_growth(gpu, True)
                    logger.info(f"✅ Memory growth enabled for GPU")
            else:
                # CPU optimizations - Enhanced for better performance
                import os
                cpu_count = os.cpu_count() or 4
                
                # Optimize threading: use 2-4 threads for intra-op, 2 for inter-op
                # This prevents thread contention on CPU
                intra_threads = min(4, max(2, cpu_count // 2))
                inter_threads = min(2, max(1, cpu_count // 4))
                
                tf.config.threading.set_intra_op_parallelism_threads(intra_threads)
                tf.config.threading.set_inter_op_parallelism_threads(inter_threads)
                
                # Disable GPU if accidentally detected
                tf.config.set_visible_devices([], 'GPU')
                
                # Enable optimizations for CPU
                try:
                    # Use optimized CPU kernels
                    os.environ['TF_ENABLE_ONEDNN_OPTS'] = '1'  # Intel optimizations if available
                except:
                    pass
                
                logger.info(f"✅ CPU threading optimized: intra={intra_threads}, inter={inter_threads}")
                logger.info(f"   CPU cores detected: {cpu_count}")
        except Exception as e:
            logger.warning(f"Could not configure TensorFlow: {e}")
    
    def get_summary(self) -> Dict[str, Any]:
        """
        Get summary of device detection and optimization
        
        Returns:
            Dictionary with device info and optimal config
        """
        return {
            "device_info": self.device_info,
            "optimal_config": self.optimal_config,
            "recommendations": self._get_recommendations()
        }
    
    def _get_recommendations(self) -> List[str]:
        """
        Get recommendations based on detected hardware
        
        Returns:
            List of recommendation strings
        """
        recommendations = []
        
        if self.device_info["gpu_available"]:
            recommendations.append("✅ GPU detected - Using GPU acceleration")
            recommendations.append("💡 Consider increasing batch size for better GPU utilization")
            if not self.optimal_config["use_mixed_precision"]:
                recommendations.append("💡 Mixed precision training can speed up training")
        else:
            recommendations.append("⚠️ No GPU detected - Using CPU (optimized configuration)")
            recommendations.append("💡 CPU optimizations applied: threading, memory management")
            recommendations.append("💡 Batch size optimized for CPU: 8 (can be reduced to 4 if OOM)")
            recommendations.append("💡 EfficientNet-B7 will be slower on CPU but still functional")
            recommendations.append("💡 Consider closing other applications to free RAM")
        
        return recommendations

