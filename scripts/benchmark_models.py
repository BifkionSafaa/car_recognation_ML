"""
Benchmark Script for Comparing ResNet50 vs EfficientNet-B7
Measures latency, accuracy, and memory usage

⚠️ IMPORTANT: This script requires both models to be trained first!
- ResNet50: models/car_cnn.h5
- EfficientNet-B7: models/car_cnn_efficientnet.h5

Run this script AFTER EfficientNet-B7 training is complete.
"""
import sys
from pathlib import Path
import time
import numpy as np
import logging
from typing import Dict, List, Tuple
import json

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.config import (
    CNN_MODEL_PATH, CNN_INPUT_SIZE, CNN_NUM_CLASSES,
    TEST_DIR, MODELS_DIR, CARS_TEST_ANNOS_PATH
)
from src.logger import setup_logger

# Model paths
RESNET50_MODEL_PATH = MODELS_DIR / "car_cnn.h5"
EFFICIENTNET_B7_MODEL_PATH = MODELS_DIR / "car_cnn_efficientnet.h5"
EFFICIENTNETV2_MODEL_PATH = MODELS_DIR / "car_cnn_efficientnetv2.h5"

# Input sizes
EFFICIENTNET_B7_INPUT_SIZE = (256, 256)
EFFICIENTNETV2_INPUT_SIZE = (384, 384)

logger = setup_logger(__name__)

# Try to import required libraries
try:
    import tensorflow as tf
    from tensorflow.keras.models import load_model
    TENSORFLOW_AVAILABLE = True
except ImportError:
    TENSORFLOW_AVAILABLE = False
    logger.error("TensorFlow not available. Cannot run benchmark.")

try:
    import scipy.io
    SCIPY_AVAILABLE = True
except ImportError:
    SCIPY_AVAILABLE = False
    logger.error("scipy not available. Cannot load test annotations.")

try:
    from PIL import Image
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False
    logger.error("PIL not available. Cannot process images.")


# Model paths
RESNET50_MODEL_PATH = MODELS_DIR / "car_cnn.h5"
EFFICIENTNET_B7_MODEL_PATH = MODELS_DIR / "car_cnn_efficientnet.h5"
EFFICIENTNETV2_MODEL_PATH = MODELS_DIR / "car_cnn_efficientnetv2.h5"

# Input sizes
EFFICIENTNET_B7_INPUT_SIZE = (256, 256)
EFFICIENTNETV2_INPUT_SIZE = (384, 384)


def load_test_data(num_samples: int = 100) -> List[Dict]:
    """
    Load test data from Stanford Cars dataset
    
    Args:
        num_samples: Number of test samples to load
        
    Returns:
        List of test samples with image path and class_id
    """
    if not SCIPY_AVAILABLE or not CARS_TEST_ANNOS_PATH.exists():
        logger.warning("Cannot load test annotations. Using random images.")
        test_images = list(TEST_DIR.glob("*.jpg"))[:num_samples]
        return [{"image_path": img, "class_id": None} for img in test_images]
    
    # Load annotations
    mat = scipy.io.loadmat(str(CARS_TEST_ANNOS_PATH))
    annotations = mat['annotations'][0]
    
    test_data = []
    for ann in annotations[:num_samples]:
        filename = ann['fname'][0]
        class_id = ann['class'][0, 0] - 1  # -1 car les classes commencent à 1
        image_path = TEST_DIR / filename
        
        if image_path.exists():
            test_data.append({
                "image_path": image_path,
                "class_id": class_id
            })
    
    logger.info(f"Loaded {len(test_data)} test samples")
    return test_data


def preprocess_image(image_path: Path, target_size: Tuple[int, int]) -> np.ndarray:
    """
    Preprocess image for model input
    
    Args:
        image_path: Path to image
        target_size: Target size (height, width)
        
    Returns:
        Preprocessed image array
    """
    if not PIL_AVAILABLE:
        import cv2
        img = cv2.imread(str(image_path))
        img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        img = cv2.resize(img, target_size)
    else:
        img = Image.open(image_path)
        img = img.convert('RGB')
        img = img.resize(target_size, Image.Resampling.LANCZOS)
        img = np.array(img)
    
    # Normalize
    img = img.astype(np.float32) / 255.0
    img = np.expand_dims(img, axis=0)  # Add batch dimension
    
    return img


def benchmark_model(
    model_path: Path,
    model_name: str,
    input_size: Tuple[int, int],
    test_data: List[Dict],
    num_warmup: int = 5
) -> Dict[str, any]:
    """
    Benchmark a single model
    
    Args:
        model_path: Path to model file
        model_name: Name of the model
        input_size: Input size for the model
        test_data: List of test samples
        num_warmup: Number of warmup runs
        
    Returns:
        Dictionary with benchmark results
    """
    if not model_path.exists():
        logger.warning(f"⚠️ Model not found: {model_path}")
        logger.warning(f"   Skipping benchmark for {model_name}")
        return None
    
    logger.info(f"\n{'='*60}")
    logger.info(f"📊 Benchmarking {model_name}")
    logger.info(f"{'='*60}")
    logger.info(f"   Model path: {model_path}")
    logger.info(f"   Input size: {input_size}")
    logger.info(f"   Test samples: {len(test_data)}")
    
    # Load model
    logger.info("   Loading model...")
    try:
        model = load_model(str(model_path))
        logger.info(f"   ✅ Model loaded successfully")
    except Exception as e:
        logger.error(f"   ❌ Failed to load model: {e}")
        return None
    
    # Warmup runs
    logger.info(f"   Warming up ({num_warmup} runs)...")
    for i in range(num_warmup):
        sample = test_data[i % len(test_data)]
        img = preprocess_image(sample["image_path"], input_size)
        _ = model.predict(img, verbose=0)
    
    # Actual benchmark
    logger.info("   Running benchmark...")
    latencies = []
    predictions = []
    correct_predictions = 0
    
    for i, sample in enumerate(test_data):
        # Preprocess
        preprocess_start = time.time()
        img = preprocess_image(sample["image_path"], input_size)
        preprocess_time = time.time() - preprocess_start
        
        # Predict
        predict_start = time.time()
        pred = model.predict(img, verbose=0)
        predict_time = time.time() - predict_start
        
        total_time = preprocess_time + predict_time
        latencies.append(total_time)
        
        # Get prediction
        pred_class = np.argmax(pred[0])
        predictions.append(pred_class)
        
        # Check accuracy if we have ground truth
        if sample["class_id"] is not None:
            if pred_class == sample["class_id"]:
                correct_predictions += 1
        
        if (i + 1) % 10 == 0:
            logger.info(f"   Processed {i + 1}/{len(test_data)} samples...")
    
    # Calculate statistics
    latencies = np.array(latencies)
    accuracy = (correct_predictions / len(test_data) * 100) if sample["class_id"] is not None else None
    
    # Get model size
    model_size_mb = model_path.stat().st_size / (1024 * 1024)
    
    results = {
        "model_name": model_name,
        "model_path": str(model_path),
        "input_size": input_size,
        "model_size_mb": model_size_mb,
        "num_samples": len(test_data),
        "latency": {
            "mean": float(np.mean(latencies)),
            "median": float(np.median(latencies)),
            "min": float(np.min(latencies)),
            "max": float(np.max(latencies)),
            "std": float(np.std(latencies)),
            "p95": float(np.percentile(latencies, 95)),
            "p99": float(np.percentile(latencies, 99))
        },
        "throughput": {
            "images_per_second": float(1.0 / np.mean(latencies)),
            "total_time": float(np.sum(latencies))
        },
        "accuracy": accuracy,
        "correct_predictions": correct_predictions if sample["class_id"] is not None else None
    }
    
    logger.info(f"\n   ✅ Benchmark completed!")
    logger.info(f"   Mean latency: {results['latency']['mean']:.3f}s")
    logger.info(f"   Throughput: {results['throughput']['images_per_second']:.2f} images/s")
    if accuracy is not None:
        logger.info(f"   Accuracy: {accuracy:.2f}%")
    
    return results


def compare_models(results: List[Dict]) -> Dict:
    """
    Compare benchmark results from multiple models
    
    Args:
        results: List of benchmark result dictionaries
        
    Returns:
        Comparison dictionary
    """
    if len(results) < 2:
        return {"error": "Need at least 2 models to compare"}
    
    comparison = {
        "models": [r["model_name"] for r in results],
        "latency_comparison": {},
        "throughput_comparison": {},
        "accuracy_comparison": {},
        "size_comparison": {}
    }
    
    # Find fastest and slowest
    mean_latencies = [r["latency"]["mean"] for r in results]
    fastest_idx = np.argmin(mean_latencies)
    slowest_idx = np.argmax(mean_latencies)
    
    comparison["latency_comparison"] = {
        "fastest": results[fastest_idx]["model_name"],
        "fastest_latency": mean_latencies[fastest_idx],
        "slowest": results[slowest_idx]["model_name"],
        "slowest_latency": mean_latencies[slowest_idx],
        "speedup": mean_latencies[slowest_idx] / mean_latencies[fastest_idx]
    }
    
    # Throughput comparison
    throughputs = [r["throughput"]["images_per_second"] for r in results]
    best_throughput_idx = np.argmax(throughputs)
    
    comparison["throughput_comparison"] = {
        "best": results[best_throughput_idx]["model_name"],
        "best_throughput": throughputs[best_throughput_idx],
        "throughputs": {r["model_name"]: t for r, t in zip(results, throughputs)}
    }
    
    # Accuracy comparison (if available)
    accuracies = [r["accuracy"] for r in results if r["accuracy"] is not None]
    if accuracies:
        accuracy_dict = {r["model_name"]: r["accuracy"] for r in results if r["accuracy"] is not None}
        best_accuracy_idx = np.argmax(accuracies)
        comparison["accuracy_comparison"] = {
            "best": results[best_accuracy_idx]["model_name"],
            "best_accuracy": accuracies[best_accuracy_idx],
            "accuracies": accuracy_dict
        }
    
    # Size comparison
    sizes = [r["model_size_mb"] for r in results]
    comparison["size_comparison"] = {
        r["model_name"]: s for r, s in zip(results, sizes)
    }
    
    return comparison


def main():
    """Main benchmark function"""
    print("\n" + "="*60)
    print("🚀 BENCHMARK: Comparaison des Modèles CNN")
    print("="*60)
    print("\n⚠️  Ce script teste tous les modèles disponibles:")
    print("   - ResNet50: models/car_cnn.h5")
    print("   - EfficientNet-B7: models/car_cnn_efficientnet.h5")
    print("   - EfficientNetV2-Large: models/car_cnn_efficientnetv2.h5")
    print("\n   Les modèles non entraînés seront ignorés.")
    print("="*60 + "\n")
    
    if not TENSORFLOW_AVAILABLE:
        logger.error("TensorFlow not available. Cannot run benchmark.")
        return
    
    # Check which models exist
    models_to_test = []
    
    if RESNET50_MODEL_PATH.exists():
        models_to_test.append({
            "path": RESNET50_MODEL_PATH,
            "name": "ResNet50",
            "input_size": CNN_INPUT_SIZE
        })
    else:
        logger.warning("⚠️ ResNet50 model not found: models/car_cnn.h5")
    
    if EFFICIENTNET_B7_MODEL_PATH.exists():
        models_to_test.append({
            "path": EFFICIENTNET_B7_MODEL_PATH,
            "name": "EfficientNet-B7",
            "input_size": EFFICIENTNET_B7_INPUT_SIZE
        })
    else:
        logger.info("ℹ️ EfficientNet-B7 not trained yet (models/car_cnn_efficientnet.h5)")
    
    if EFFICIENTNETV2_MODEL_PATH.exists():
        models_to_test.append({
            "path": EFFICIENTNETV2_MODEL_PATH,
            "name": "EfficientNetV2-Large",
            "input_size": EFFICIENTNETV2_INPUT_SIZE
        })
    else:
        logger.info("ℹ️ EfficientNetV2 not trained yet (models/car_cnn_efficientnetv2.h5)")
    
    if not models_to_test:
        logger.error("❌ No models found. Cannot run benchmark.")
        logger.error("   Please train at least one model first.")
        return
    
    logger.info(f"\n✅ Found {len(models_to_test)} model(s) to benchmark:")
    for model in models_to_test:
        logger.info(f"   - {model['name']}")
    
    # Load test data
    logger.info("\n📊 Loading test data...")
    test_data = load_test_data(num_samples=100)  # Use 100 samples for benchmark
    
    if not test_data:
        logger.error("No test data available. Cannot run benchmark.")
        return
    
    logger.info(f"✅ Loaded {len(test_data)} test samples")
    
    # Benchmark each model
    results = []
    for model_info in models_to_test:
        logger.info(f"\n🔄 Benchmarking {model_info['name']}...")
        result = benchmark_model(
            model_info["path"],
            model_info["name"],
            model_info["input_size"],
            test_data
        )
        if result:
            results.append(result)
            logger.info(f"✅ {model_info['name']} benchmark complete")
    
    if not results:
        logger.error("No benchmark results. Exiting.")
        return
    
    # Compare models
    if len(results) >= 2:
        logger.info("\n" + "="*60)
        logger.info("📊 COMPARISON RESULTS")
        logger.info("="*60)
        comparison = compare_models(results)
        
        print(f"\n🏆 Fastest Model: {comparison['latency_comparison']['fastest']}")
        print(f"   Latency: {comparison['latency_comparison']['fastest_latency']:.3f}s")
        if 'speedup' in comparison['latency_comparison']:
            print(f"   Speedup: {comparison['latency_comparison']['speedup']:.2f}x")
        
        if comparison.get('accuracy_comparison'):
            print(f"\n🎯 Most Accurate: {comparison['accuracy_comparison']['best']}")
            print(f"   Accuracy: {comparison['accuracy_comparison']['best_accuracy']:.2f}%")
        
        print(f"\n💾 Model Sizes:")
        for model_name, size in comparison['size_comparison'].items():
            print(f"   {model_name}: {size:.2f} MB")
    elif len(results) == 1:
        logger.info("\n" + "="*60)
        logger.info("📊 BENCHMARK RESULTS (Single Model)")
        logger.info("="*60)
        result = results[0]
        print(f"\n✅ Model: {result['model_name']}")
        print(f"   Average Latency: {result['latency']['mean']:.3f}s")
        print(f"   Throughput: {result['throughput']:.2f} images/sec")
        if result.get('accuracy'):
            print(f"   Accuracy: {result['accuracy']:.2f}%")
        print(f"   Model Size: {result['model_size_mb']:.2f} MB")
    
    # Save results to JSON
    output_file = MODELS_DIR / "benchmark_results.json"
    output_data = {
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "results": results,
        "comparison": compare_models(results) if len(results) >= 2 else None
    }
    
    with open(output_file, 'w') as f:
        json.dump(output_data, f, indent=2)
    
    logger.info(f"\n✅ Benchmark results saved to: {output_file}")
    logger.info("\n" + "="*60)
    logger.info("✅ BENCHMARK COMPLETE!")
    logger.info("="*60 + "\n")


if __name__ == "__main__":
    main()



Measures latency, accuracy, and memory usage

⚠️ IMPORTANT: This script requires both models to be trained first!
- ResNet50: models/car_cnn.h5
- EfficientNet-B7: models/car_cnn_efficientnet.h5

Run this script AFTER EfficientNet-B7 training is complete.
"""
import sys
from pathlib import Path
import time
import numpy as np
import logging
from typing import Dict, List, Tuple
import json

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.config import (
    CNN_MODEL_PATH, CNN_INPUT_SIZE, CNN_NUM_CLASSES,
    TEST_DIR, MODELS_DIR, CARS_TEST_ANNOS_PATH
)
from src.logger import setup_logger

# Model paths
RESNET50_MODEL_PATH = MODELS_DIR / "car_cnn.h5"
EFFICIENTNET_B7_MODEL_PATH = MODELS_DIR / "car_cnn_efficientnet.h5"
EFFICIENTNETV2_MODEL_PATH = MODELS_DIR / "car_cnn_efficientnetv2.h5"

# Input sizes
EFFICIENTNET_B7_INPUT_SIZE = (256, 256)
EFFICIENTNETV2_INPUT_SIZE = (384, 384)

logger = setup_logger(__name__)

# Try to import required libraries
try:
    import tensorflow as tf
    from tensorflow.keras.models import load_model
    TENSORFLOW_AVAILABLE = True
except ImportError:
    TENSORFLOW_AVAILABLE = False
    logger.error("TensorFlow not available. Cannot run benchmark.")

try:
    import scipy.io
    SCIPY_AVAILABLE = True
except ImportError:
    SCIPY_AVAILABLE = False
    logger.error("scipy not available. Cannot load test annotations.")

try:
    from PIL import Image
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False
    logger.error("PIL not available. Cannot process images.")


# Model paths
RESNET50_MODEL_PATH = MODELS_DIR / "car_cnn.h5"
EFFICIENTNET_B7_MODEL_PATH = MODELS_DIR / "car_cnn_efficientnet.h5"
EFFICIENTNETV2_MODEL_PATH = MODELS_DIR / "car_cnn_efficientnetv2.h5"

# Input sizes
EFFICIENTNET_B7_INPUT_SIZE = (256, 256)
EFFICIENTNETV2_INPUT_SIZE = (384, 384)


def load_test_data(num_samples: int = 100) -> List[Dict]:
    """
    Load test data from Stanford Cars dataset
    
    Args:
        num_samples: Number of test samples to load
        
    Returns:
        List of test samples with image path and class_id
    """
    if not SCIPY_AVAILABLE or not CARS_TEST_ANNOS_PATH.exists():
        logger.warning("Cannot load test annotations. Using random images.")
        test_images = list(TEST_DIR.glob("*.jpg"))[:num_samples]
        return [{"image_path": img, "class_id": None} for img in test_images]
    
    # Load annotations
    mat = scipy.io.loadmat(str(CARS_TEST_ANNOS_PATH))
    annotations = mat['annotations'][0]
    
    test_data = []
    for ann in annotations[:num_samples]:
        filename = ann['fname'][0]
        class_id = ann['class'][0, 0] - 1  # -1 car les classes commencent à 1
        image_path = TEST_DIR / filename
        
        if image_path.exists():
            test_data.append({
                "image_path": image_path,
                "class_id": class_id
            })
    
    logger.info(f"Loaded {len(test_data)} test samples")
    return test_data


def preprocess_image(image_path: Path, target_size: Tuple[int, int]) -> np.ndarray:
    """
    Preprocess image for model input
    
    Args:
        image_path: Path to image
        target_size: Target size (height, width)
        
    Returns:
        Preprocessed image array
    """
    if not PIL_AVAILABLE:
        import cv2
        img = cv2.imread(str(image_path))
        img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        img = cv2.resize(img, target_size)
    else:
        img = Image.open(image_path)
        img = img.convert('RGB')
        img = img.resize(target_size, Image.Resampling.LANCZOS)
        img = np.array(img)
    
    # Normalize
    img = img.astype(np.float32) / 255.0
    img = np.expand_dims(img, axis=0)  # Add batch dimension
    
    return img


def benchmark_model(
    model_path: Path,
    model_name: str,
    input_size: Tuple[int, int],
    test_data: List[Dict],
    num_warmup: int = 5
) -> Dict[str, any]:
    """
    Benchmark a single model
    
    Args:
        model_path: Path to model file
        model_name: Name of the model
        input_size: Input size for the model
        test_data: List of test samples
        num_warmup: Number of warmup runs
        
    Returns:
        Dictionary with benchmark results
    """
    if not model_path.exists():
        logger.warning(f"⚠️ Model not found: {model_path}")
        logger.warning(f"   Skipping benchmark for {model_name}")
        return None
    
    logger.info(f"\n{'='*60}")
    logger.info(f"📊 Benchmarking {model_name}")
    logger.info(f"{'='*60}")
    logger.info(f"   Model path: {model_path}")
    logger.info(f"   Input size: {input_size}")
    logger.info(f"   Test samples: {len(test_data)}")
    
    # Load model
    logger.info("   Loading model...")
    try:
        model = load_model(str(model_path))
        logger.info(f"   ✅ Model loaded successfully")
    except Exception as e:
        logger.error(f"   ❌ Failed to load model: {e}")
        return None
    
    # Warmup runs
    logger.info(f"   Warming up ({num_warmup} runs)...")
    for i in range(num_warmup):
        sample = test_data[i % len(test_data)]
        img = preprocess_image(sample["image_path"], input_size)
        _ = model.predict(img, verbose=0)
    
    # Actual benchmark
    logger.info("   Running benchmark...")
    latencies = []
    predictions = []
    correct_predictions = 0
    
    for i, sample in enumerate(test_data):
        # Preprocess
        preprocess_start = time.time()
        img = preprocess_image(sample["image_path"], input_size)
        preprocess_time = time.time() - preprocess_start
        
        # Predict
        predict_start = time.time()
        pred = model.predict(img, verbose=0)
        predict_time = time.time() - predict_start
        
        total_time = preprocess_time + predict_time
        latencies.append(total_time)
        
        # Get prediction
        pred_class = np.argmax(pred[0])
        predictions.append(pred_class)
        
        # Check accuracy if we have ground truth
        if sample["class_id"] is not None:
            if pred_class == sample["class_id"]:
                correct_predictions += 1
        
        if (i + 1) % 10 == 0:
            logger.info(f"   Processed {i + 1}/{len(test_data)} samples...")
    
    # Calculate statistics
    latencies = np.array(latencies)
    accuracy = (correct_predictions / len(test_data) * 100) if sample["class_id"] is not None else None
    
    # Get model size
    model_size_mb = model_path.stat().st_size / (1024 * 1024)
    
    results = {
        "model_name": model_name,
        "model_path": str(model_path),
        "input_size": input_size,
        "model_size_mb": model_size_mb,
        "num_samples": len(test_data),
        "latency": {
            "mean": float(np.mean(latencies)),
            "median": float(np.median(latencies)),
            "min": float(np.min(latencies)),
            "max": float(np.max(latencies)),
            "std": float(np.std(latencies)),
            "p95": float(np.percentile(latencies, 95)),
            "p99": float(np.percentile(latencies, 99))
        },
        "throughput": {
            "images_per_second": float(1.0 / np.mean(latencies)),
            "total_time": float(np.sum(latencies))
        },
        "accuracy": accuracy,
        "correct_predictions": correct_predictions if sample["class_id"] is not None else None
    }
    
    logger.info(f"\n   ✅ Benchmark completed!")
    logger.info(f"   Mean latency: {results['latency']['mean']:.3f}s")
    logger.info(f"   Throughput: {results['throughput']['images_per_second']:.2f} images/s")
    if accuracy is not None:
        logger.info(f"   Accuracy: {accuracy:.2f}%")
    
    return results


def compare_models(results: List[Dict]) -> Dict:
    """
    Compare benchmark results from multiple models
    
    Args:
        results: List of benchmark result dictionaries
        
    Returns:
        Comparison dictionary
    """
    if len(results) < 2:
        return {"error": "Need at least 2 models to compare"}
    
    comparison = {
        "models": [r["model_name"] for r in results],
        "latency_comparison": {},
        "throughput_comparison": {},
        "accuracy_comparison": {},
        "size_comparison": {}
    }
    
    # Find fastest and slowest
    mean_latencies = [r["latency"]["mean"] for r in results]
    fastest_idx = np.argmin(mean_latencies)
    slowest_idx = np.argmax(mean_latencies)
    
    comparison["latency_comparison"] = {
        "fastest": results[fastest_idx]["model_name"],
        "fastest_latency": mean_latencies[fastest_idx],
        "slowest": results[slowest_idx]["model_name"],
        "slowest_latency": mean_latencies[slowest_idx],
        "speedup": mean_latencies[slowest_idx] / mean_latencies[fastest_idx]
    }
    
    # Throughput comparison
    throughputs = [r["throughput"]["images_per_second"] for r in results]
    best_throughput_idx = np.argmax(throughputs)
    
    comparison["throughput_comparison"] = {
        "best": results[best_throughput_idx]["model_name"],
        "best_throughput": throughputs[best_throughput_idx],
        "throughputs": {r["model_name"]: t for r, t in zip(results, throughputs)}
    }
    
    # Accuracy comparison (if available)
    accuracies = [r["accuracy"] for r in results if r["accuracy"] is not None]
    if accuracies:
        accuracy_dict = {r["model_name"]: r["accuracy"] for r in results if r["accuracy"] is not None}
        best_accuracy_idx = np.argmax(accuracies)
        comparison["accuracy_comparison"] = {
            "best": results[best_accuracy_idx]["model_name"],
            "best_accuracy": accuracies[best_accuracy_idx],
            "accuracies": accuracy_dict
        }
    
    # Size comparison
    sizes = [r["model_size_mb"] for r in results]
    comparison["size_comparison"] = {
        r["model_name"]: s for r, s in zip(results, sizes)
    }
    
    return comparison


def main():
    """Main benchmark function"""
    print("\n" + "="*60)
    print("🚀 BENCHMARK: Comparaison des Modèles CNN")
    print("="*60)
    print("\n⚠️  Ce script teste tous les modèles disponibles:")
    print("   - ResNet50: models/car_cnn.h5")
    print("   - EfficientNet-B7: models/car_cnn_efficientnet.h5")
    print("   - EfficientNetV2-Large: models/car_cnn_efficientnetv2.h5")
    print("\n   Les modèles non entraînés seront ignorés.")
    print("="*60 + "\n")
    
    if not TENSORFLOW_AVAILABLE:
        logger.error("TensorFlow not available. Cannot run benchmark.")
        return
    
    # Check which models exist
    models_to_test = []
    
    if RESNET50_MODEL_PATH.exists():
        models_to_test.append({
            "path": RESNET50_MODEL_PATH,
            "name": "ResNet50",
            "input_size": CNN_INPUT_SIZE
        })
    else:
        logger.warning("⚠️ ResNet50 model not found: models/car_cnn.h5")
    
    if EFFICIENTNET_B7_MODEL_PATH.exists():
        models_to_test.append({
            "path": EFFICIENTNET_B7_MODEL_PATH,
            "name": "EfficientNet-B7",
            "input_size": EFFICIENTNET_B7_INPUT_SIZE
        })
    else:
        logger.info("ℹ️ EfficientNet-B7 not trained yet (models/car_cnn_efficientnet.h5)")
    
    if EFFICIENTNETV2_MODEL_PATH.exists():
        models_to_test.append({
            "path": EFFICIENTNETV2_MODEL_PATH,
            "name": "EfficientNetV2-Large",
            "input_size": EFFICIENTNETV2_INPUT_SIZE
        })
    else:
        logger.info("ℹ️ EfficientNetV2 not trained yet (models/car_cnn_efficientnetv2.h5)")
    
    if not models_to_test:
        logger.error("❌ No models found. Cannot run benchmark.")
        logger.error("   Please train at least one model first.")
        return
    
    logger.info(f"\n✅ Found {len(models_to_test)} model(s) to benchmark:")
    for model in models_to_test:
        logger.info(f"   - {model['name']}")
    
    # Load test data
    logger.info("\n📊 Loading test data...")
    test_data = load_test_data(num_samples=100)  # Use 100 samples for benchmark
    
    if not test_data:
        logger.error("No test data available. Cannot run benchmark.")
        return
    
    logger.info(f"✅ Loaded {len(test_data)} test samples")
    
    # Benchmark each model
    results = []
    for model_info in models_to_test:
        logger.info(f"\n🔄 Benchmarking {model_info['name']}...")
        result = benchmark_model(
            model_info["path"],
            model_info["name"],
            model_info["input_size"],
            test_data
        )
        if result:
            results.append(result)
            logger.info(f"✅ {model_info['name']} benchmark complete")
    
    if not results:
        logger.error("No benchmark results. Exiting.")
        return
    
    # Compare models
    if len(results) >= 2:
        logger.info("\n" + "="*60)
        logger.info("📊 COMPARISON RESULTS")
        logger.info("="*60)
        comparison = compare_models(results)
        
        print(f"\n🏆 Fastest Model: {comparison['latency_comparison']['fastest']}")
        print(f"   Latency: {comparison['latency_comparison']['fastest_latency']:.3f}s")
        if 'speedup' in comparison['latency_comparison']:
            print(f"   Speedup: {comparison['latency_comparison']['speedup']:.2f}x")
        
        if comparison.get('accuracy_comparison'):
            print(f"\n🎯 Most Accurate: {comparison['accuracy_comparison']['best']}")
            print(f"   Accuracy: {comparison['accuracy_comparison']['best_accuracy']:.2f}%")
        
        print(f"\n💾 Model Sizes:")
        for model_name, size in comparison['size_comparison'].items():
            print(f"   {model_name}: {size:.2f} MB")
    elif len(results) == 1:
        logger.info("\n" + "="*60)
        logger.info("📊 BENCHMARK RESULTS (Single Model)")
        logger.info("="*60)
        result = results[0]
        print(f"\n✅ Model: {result['model_name']}")
        print(f"   Average Latency: {result['latency']['mean']:.3f}s")
        print(f"   Throughput: {result['throughput']:.2f} images/sec")
        if result.get('accuracy'):
            print(f"   Accuracy: {result['accuracy']:.2f}%")
        print(f"   Model Size: {result['model_size_mb']:.2f} MB")
    
    # Save results to JSON
    output_file = MODELS_DIR / "benchmark_results.json"
    output_data = {
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "results": results,
        "comparison": compare_models(results) if len(results) >= 2 else None
    }
    
    with open(output_file, 'w') as f:
        json.dump(output_data, f, indent=2)
    
    logger.info(f"\n✅ Benchmark results saved to: {output_file}")
    logger.info("\n" + "="*60)
    logger.info("✅ BENCHMARK COMPLETE!")
    logger.info("="*60 + "\n")


if __name__ == "__main__":
    main()



Measures latency, accuracy, and memory usage

⚠️ IMPORTANT: This script requires both models to be trained first!
- ResNet50: models/car_cnn.h5
- EfficientNet-B7: models/car_cnn_efficientnet.h5

Run this script AFTER EfficientNet-B7 training is complete.
"""
import sys
from pathlib import Path
import time
import numpy as np
import logging
from typing import Dict, List, Tuple
import json

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.config import (
    CNN_MODEL_PATH, CNN_INPUT_SIZE, CNN_NUM_CLASSES,
    TEST_DIR, MODELS_DIR, CARS_TEST_ANNOS_PATH
)
from src.logger import setup_logger

# Model paths
RESNET50_MODEL_PATH = MODELS_DIR / "car_cnn.h5"
EFFICIENTNET_B7_MODEL_PATH = MODELS_DIR / "car_cnn_efficientnet.h5"
EFFICIENTNETV2_MODEL_PATH = MODELS_DIR / "car_cnn_efficientnetv2.h5"

# Input sizes
EFFICIENTNET_B7_INPUT_SIZE = (256, 256)
EFFICIENTNETV2_INPUT_SIZE = (384, 384)

logger = setup_logger(__name__)

# Try to import required libraries
try:
    import tensorflow as tf
    from tensorflow.keras.models import load_model
    TENSORFLOW_AVAILABLE = True
except ImportError:
    TENSORFLOW_AVAILABLE = False
    logger.error("TensorFlow not available. Cannot run benchmark.")

try:
    import scipy.io
    SCIPY_AVAILABLE = True
except ImportError:
    SCIPY_AVAILABLE = False
    logger.error("scipy not available. Cannot load test annotations.")

try:
    from PIL import Image
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False
    logger.error("PIL not available. Cannot process images.")


# Model paths
RESNET50_MODEL_PATH = MODELS_DIR / "car_cnn.h5"
EFFICIENTNET_B7_MODEL_PATH = MODELS_DIR / "car_cnn_efficientnet.h5"
EFFICIENTNETV2_MODEL_PATH = MODELS_DIR / "car_cnn_efficientnetv2.h5"

# Input sizes
EFFICIENTNET_B7_INPUT_SIZE = (256, 256)
EFFICIENTNETV2_INPUT_SIZE = (384, 384)


def load_test_data(num_samples: int = 100) -> List[Dict]:
    """
    Load test data from Stanford Cars dataset
    
    Args:
        num_samples: Number of test samples to load
        
    Returns:
        List of test samples with image path and class_id
    """
    if not SCIPY_AVAILABLE or not CARS_TEST_ANNOS_PATH.exists():
        logger.warning("Cannot load test annotations. Using random images.")
        test_images = list(TEST_DIR.glob("*.jpg"))[:num_samples]
        return [{"image_path": img, "class_id": None} for img in test_images]
    
    # Load annotations
    mat = scipy.io.loadmat(str(CARS_TEST_ANNOS_PATH))
    annotations = mat['annotations'][0]
    
    test_data = []
    for ann in annotations[:num_samples]:
        filename = ann['fname'][0]
        class_id = ann['class'][0, 0] - 1  # -1 car les classes commencent à 1
        image_path = TEST_DIR / filename
        
        if image_path.exists():
            test_data.append({
                "image_path": image_path,
                "class_id": class_id
            })
    
    logger.info(f"Loaded {len(test_data)} test samples")
    return test_data


def preprocess_image(image_path: Path, target_size: Tuple[int, int]) -> np.ndarray:
    """
    Preprocess image for model input
    
    Args:
        image_path: Path to image
        target_size: Target size (height, width)
        
    Returns:
        Preprocessed image array
    """
    if not PIL_AVAILABLE:
        import cv2
        img = cv2.imread(str(image_path))
        img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        img = cv2.resize(img, target_size)
    else:
        img = Image.open(image_path)
        img = img.convert('RGB')
        img = img.resize(target_size, Image.Resampling.LANCZOS)
        img = np.array(img)
    
    # Normalize
    img = img.astype(np.float32) / 255.0
    img = np.expand_dims(img, axis=0)  # Add batch dimension
    
    return img


def benchmark_model(
    model_path: Path,
    model_name: str,
    input_size: Tuple[int, int],
    test_data: List[Dict],
    num_warmup: int = 5
) -> Dict[str, any]:
    """
    Benchmark a single model
    
    Args:
        model_path: Path to model file
        model_name: Name of the model
        input_size: Input size for the model
        test_data: List of test samples
        num_warmup: Number of warmup runs
        
    Returns:
        Dictionary with benchmark results
    """
    if not model_path.exists():
        logger.warning(f"⚠️ Model not found: {model_path}")
        logger.warning(f"   Skipping benchmark for {model_name}")
        return None
    
    logger.info(f"\n{'='*60}")
    logger.info(f"📊 Benchmarking {model_name}")
    logger.info(f"{'='*60}")
    logger.info(f"   Model path: {model_path}")
    logger.info(f"   Input size: {input_size}")
    logger.info(f"   Test samples: {len(test_data)}")
    
    # Load model
    logger.info("   Loading model...")
    try:
        model = load_model(str(model_path))
        logger.info(f"   ✅ Model loaded successfully")
    except Exception as e:
        logger.error(f"   ❌ Failed to load model: {e}")
        return None
    
    # Warmup runs
    logger.info(f"   Warming up ({num_warmup} runs)...")
    for i in range(num_warmup):
        sample = test_data[i % len(test_data)]
        img = preprocess_image(sample["image_path"], input_size)
        _ = model.predict(img, verbose=0)
    
    # Actual benchmark
    logger.info("   Running benchmark...")
    latencies = []
    predictions = []
    correct_predictions = 0
    
    for i, sample in enumerate(test_data):
        # Preprocess
        preprocess_start = time.time()
        img = preprocess_image(sample["image_path"], input_size)
        preprocess_time = time.time() - preprocess_start
        
        # Predict
        predict_start = time.time()
        pred = model.predict(img, verbose=0)
        predict_time = time.time() - predict_start
        
        total_time = preprocess_time + predict_time
        latencies.append(total_time)
        
        # Get prediction
        pred_class = np.argmax(pred[0])
        predictions.append(pred_class)
        
        # Check accuracy if we have ground truth
        if sample["class_id"] is not None:
            if pred_class == sample["class_id"]:
                correct_predictions += 1
        
        if (i + 1) % 10 == 0:
            logger.info(f"   Processed {i + 1}/{len(test_data)} samples...")
    
    # Calculate statistics
    latencies = np.array(latencies)
    accuracy = (correct_predictions / len(test_data) * 100) if sample["class_id"] is not None else None
    
    # Get model size
    model_size_mb = model_path.stat().st_size / (1024 * 1024)
    
    results = {
        "model_name": model_name,
        "model_path": str(model_path),
        "input_size": input_size,
        "model_size_mb": model_size_mb,
        "num_samples": len(test_data),
        "latency": {
            "mean": float(np.mean(latencies)),
            "median": float(np.median(latencies)),
            "min": float(np.min(latencies)),
            "max": float(np.max(latencies)),
            "std": float(np.std(latencies)),
            "p95": float(np.percentile(latencies, 95)),
            "p99": float(np.percentile(latencies, 99))
        },
        "throughput": {
            "images_per_second": float(1.0 / np.mean(latencies)),
            "total_time": float(np.sum(latencies))
        },
        "accuracy": accuracy,
        "correct_predictions": correct_predictions if sample["class_id"] is not None else None
    }
    
    logger.info(f"\n   ✅ Benchmark completed!")
    logger.info(f"   Mean latency: {results['latency']['mean']:.3f}s")
    logger.info(f"   Throughput: {results['throughput']['images_per_second']:.2f} images/s")
    if accuracy is not None:
        logger.info(f"   Accuracy: {accuracy:.2f}%")
    
    return results


def compare_models(results: List[Dict]) -> Dict:
    """
    Compare benchmark results from multiple models
    
    Args:
        results: List of benchmark result dictionaries
        
    Returns:
        Comparison dictionary
    """
    if len(results) < 2:
        return {"error": "Need at least 2 models to compare"}
    
    comparison = {
        "models": [r["model_name"] for r in results],
        "latency_comparison": {},
        "throughput_comparison": {},
        "accuracy_comparison": {},
        "size_comparison": {}
    }
    
    # Find fastest and slowest
    mean_latencies = [r["latency"]["mean"] for r in results]
    fastest_idx = np.argmin(mean_latencies)
    slowest_idx = np.argmax(mean_latencies)
    
    comparison["latency_comparison"] = {
        "fastest": results[fastest_idx]["model_name"],
        "fastest_latency": mean_latencies[fastest_idx],
        "slowest": results[slowest_idx]["model_name"],
        "slowest_latency": mean_latencies[slowest_idx],
        "speedup": mean_latencies[slowest_idx] / mean_latencies[fastest_idx]
    }
    
    # Throughput comparison
    throughputs = [r["throughput"]["images_per_second"] for r in results]
    best_throughput_idx = np.argmax(throughputs)
    
    comparison["throughput_comparison"] = {
        "best": results[best_throughput_idx]["model_name"],
        "best_throughput": throughputs[best_throughput_idx],
        "throughputs": {r["model_name"]: t for r, t in zip(results, throughputs)}
    }
    
    # Accuracy comparison (if available)
    accuracies = [r["accuracy"] for r in results if r["accuracy"] is not None]
    if accuracies:
        accuracy_dict = {r["model_name"]: r["accuracy"] for r in results if r["accuracy"] is not None}
        best_accuracy_idx = np.argmax(accuracies)
        comparison["accuracy_comparison"] = {
            "best": results[best_accuracy_idx]["model_name"],
            "best_accuracy": accuracies[best_accuracy_idx],
            "accuracies": accuracy_dict
        }
    
    # Size comparison
    sizes = [r["model_size_mb"] for r in results]
    comparison["size_comparison"] = {
        r["model_name"]: s for r, s in zip(results, sizes)
    }
    
    return comparison


def main():
    """Main benchmark function"""
    print("\n" + "="*60)
    print("🚀 BENCHMARK: Comparaison des Modèles CNN")
    print("="*60)
    print("\n⚠️  Ce script teste tous les modèles disponibles:")
    print("   - ResNet50: models/car_cnn.h5")
    print("   - EfficientNet-B7: models/car_cnn_efficientnet.h5")
    print("   - EfficientNetV2-Large: models/car_cnn_efficientnetv2.h5")
    print("\n   Les modèles non entraînés seront ignorés.")
    print("="*60 + "\n")
    
    if not TENSORFLOW_AVAILABLE:
        logger.error("TensorFlow not available. Cannot run benchmark.")
        return
    
    # Check which models exist
    models_to_test = []
    
    if RESNET50_MODEL_PATH.exists():
        models_to_test.append({
            "path": RESNET50_MODEL_PATH,
            "name": "ResNet50",
            "input_size": CNN_INPUT_SIZE
        })
    else:
        logger.warning("⚠️ ResNet50 model not found: models/car_cnn.h5")
    
    if EFFICIENTNET_B7_MODEL_PATH.exists():
        models_to_test.append({
            "path": EFFICIENTNET_B7_MODEL_PATH,
            "name": "EfficientNet-B7",
            "input_size": EFFICIENTNET_B7_INPUT_SIZE
        })
    else:
        logger.info("ℹ️ EfficientNet-B7 not trained yet (models/car_cnn_efficientnet.h5)")
    
    if EFFICIENTNETV2_MODEL_PATH.exists():
        models_to_test.append({
            "path": EFFICIENTNETV2_MODEL_PATH,
            "name": "EfficientNetV2-Large",
            "input_size": EFFICIENTNETV2_INPUT_SIZE
        })
    else:
        logger.info("ℹ️ EfficientNetV2 not trained yet (models/car_cnn_efficientnetv2.h5)")
    
    if not models_to_test:
        logger.error("❌ No models found. Cannot run benchmark.")
        logger.error("   Please train at least one model first.")
        return
    
    logger.info(f"\n✅ Found {len(models_to_test)} model(s) to benchmark:")
    for model in models_to_test:
        logger.info(f"   - {model['name']}")
    
    # Load test data
    logger.info("\n📊 Loading test data...")
    test_data = load_test_data(num_samples=100)  # Use 100 samples for benchmark
    
    if not test_data:
        logger.error("No test data available. Cannot run benchmark.")
        return
    
    logger.info(f"✅ Loaded {len(test_data)} test samples")
    
    # Benchmark each model
    results = []
    for model_info in models_to_test:
        logger.info(f"\n🔄 Benchmarking {model_info['name']}...")
        result = benchmark_model(
            model_info["path"],
            model_info["name"],
            model_info["input_size"],
            test_data
        )
        if result:
            results.append(result)
            logger.info(f"✅ {model_info['name']} benchmark complete")
    
    if not results:
        logger.error("No benchmark results. Exiting.")
        return
    
    # Compare models
    if len(results) >= 2:
        logger.info("\n" + "="*60)
        logger.info("📊 COMPARISON RESULTS")
        logger.info("="*60)
        comparison = compare_models(results)
        
        print(f"\n🏆 Fastest Model: {comparison['latency_comparison']['fastest']}")
        print(f"   Latency: {comparison['latency_comparison']['fastest_latency']:.3f}s")
        if 'speedup' in comparison['latency_comparison']:
            print(f"   Speedup: {comparison['latency_comparison']['speedup']:.2f}x")
        
        if comparison.get('accuracy_comparison'):
            print(f"\n🎯 Most Accurate: {comparison['accuracy_comparison']['best']}")
            print(f"   Accuracy: {comparison['accuracy_comparison']['best_accuracy']:.2f}%")
        
        print(f"\n💾 Model Sizes:")
        for model_name, size in comparison['size_comparison'].items():
            print(f"   {model_name}: {size:.2f} MB")
    elif len(results) == 1:
        logger.info("\n" + "="*60)
        logger.info("📊 BENCHMARK RESULTS (Single Model)")
        logger.info("="*60)
        result = results[0]
        print(f"\n✅ Model: {result['model_name']}")
        print(f"   Average Latency: {result['latency']['mean']:.3f}s")
        print(f"   Throughput: {result['throughput']:.2f} images/sec")
        if result.get('accuracy'):
            print(f"   Accuracy: {result['accuracy']:.2f}%")
        print(f"   Model Size: {result['model_size_mb']:.2f} MB")
    
    # Save results to JSON
    output_file = MODELS_DIR / "benchmark_results.json"
    output_data = {
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "results": results,
        "comparison": compare_models(results) if len(results) >= 2 else None
    }
    
    with open(output_file, 'w') as f:
        json.dump(output_data, f, indent=2)
    
    logger.info(f"\n✅ Benchmark results saved to: {output_file}")
    logger.info("\n" + "="*60)
    logger.info("✅ BENCHMARK COMPLETE!")
    logger.info("="*60 + "\n")


if __name__ == "__main__":
    main()


