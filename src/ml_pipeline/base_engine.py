"""
Base class for all ML engines
Provides common functionality for YOLO, CNN, and future engines
"""
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
import torch
import logging
from pathlib import Path

logger = logging.getLogger(__name__)


class BaseMLEngine(ABC):
    """
    Base class for all ML engines (YOLO, CNN, etc.)
    Provides common functionality like device detection, model loading, etc.
    """
    
    def __init__(self, config: Dict[str, Any]):
        """
        Initialize base engine
        
        Args:
            config: Configuration dictionary with engine-specific settings
        """
        self.config = config
        self.device = self._detect_device()
        self.model = None
        self.model_loaded = False
        logger.info(f"BaseMLEngine initialized with device: {self.device}")
    
    def _detect_device(self) -> str:
        """
        Automatically detect and configure the optimal device (GPU/CPU)
        
        Returns:
            Device string: 'cuda', 'mps', or 'cpu'
        """
        # Check for CUDA (NVIDIA GPU)
        if torch.cuda.is_available():
            device = "cuda"
            logger.info(f"CUDA available. Using GPU: {torch.cuda.get_device_name(0)}")
        
        # Check for MPS (Apple Silicon GPU)
        elif hasattr(torch.backends, 'mps') and torch.backends.mps.is_available():
            device = "mps"
            logger.info("Apple Silicon GPU (MPS) available")
        
        # Fallback to CPU
        else:
            device = "cpu"
            logger.info("Using CPU (no GPU available)")
        
        # Override with config if specified
        if "device" in self.config:
            if self.config["device"] != "auto":
                device = self.config["device"]
                logger.info(f"Device overridden by config: {device}")
        
        return device
    
    def _optimize_for_device(self, device: str) -> None:
        """
        Optimize model for specific device
        
        Args:
            device: Target device ('cuda', 'mps', or 'cpu')
        """
        if self.model is None:
            return
        
        try:
            if device == "cuda" and hasattr(self.model, 'cuda'):
                self.model = self.model.cuda()
                logger.debug("Model moved to CUDA")
            elif device == "mps" and hasattr(self.model, 'to'):
                self.model = self.model.to(torch.device("mps"))
                logger.debug("Model moved to MPS")
            elif device == "cpu" and hasattr(self.model, 'cpu'):
                self.model = self.model.cpu()
                logger.debug("Model moved to CPU")
        except Exception as e:
            logger.warning(f"Could not optimize model for device {device}: {e}")
    
    @abstractmethod
    def load_model(self) -> bool:
        """
        Load the ML model
        Must be implemented by subclasses
        
        Returns:
            True if model loaded successfully, False otherwise
        """
        pass
    
    @abstractmethod
    def predict(self, input_data: Any) -> Dict[str, Any]:
        """
        Make a prediction
        Must be implemented by subclasses
        
        Args:
            input_data: Input data (image, array, etc.)
        
        Returns:
            Prediction results dictionary
        """
        pass
    
    def is_ready(self) -> bool:
        """
        Check if engine is ready to make predictions
        
        Returns:
            True if model is loaded and ready
        """
        return self.model_loaded and self.model is not None
    
    def get_device_info(self) -> Dict[str, Any]:
        """
        Get information about the current device
        
        Returns:
            Dictionary with device information
        """
        info = {
            "device": self.device,
            "model_loaded": self.model_loaded
        }
        
        if self.device == "cuda" and torch.cuda.is_available():
            info.update({
                "gpu_name": torch.cuda.get_device_name(0),
                "gpu_memory": {
                    "allocated": torch.cuda.memory_allocated(0) / 1024**3,  # GB
                    "reserved": torch.cuda.memory_reserved(0) / 1024**3  # GB
                }
            })
        
        return info









