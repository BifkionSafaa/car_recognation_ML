# Installation Guide

## System Requirements

- **OS**: Windows, macOS, or Linux
- **Python**: 3.10 or higher
- **RAM**: 8GB minimum (16GB recommended)
- **Storage**: 10GB minimum (30GB with models)
- **GPU**: NVIDIA GPU with CUDA 11.8+ (optional, recommended)

## Step 1: Clone Repository

\`\`\`bash
git clone https://github.com/yourusername/car-recognition.git
cd car-recognition-project
\`\`\`

## Step 2: Create Virtual Environment

### Using venv (recommended)

\`\`\`bash
# Create virtual environment
python -m venv venv

# Activate it
# On Windows:
venv\\Scripts\\activate
# On macOS/Linux:
source venv/bin/activate
\`\`\`

### Using conda

\`\`\`bash
conda create -n car-recognition python=3.10
conda activate car-recognition
\`\`\`

## Step 3: Install Dependencies

\`\`\`bash
pip install -r requirements.txt
\`\`\`

### GPU Support (Optional)

For NVIDIA GPU acceleration:

\`\`\`bash
# Install CUDA toolkit
conda install pytorch::pytorch torchvision torchaudio pytorch-cuda=11.8 -c pytorch -c nvidia

# Or use pip
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
\`\`\`

## Step 4: Download Pre-trained Models

\`\`\`bash
python scripts/download_models.py
\`\`\`

Or manually:

\`\`\`bash
# Download YOLO model
mkdir -p models
wget -O models/yolo_model.pt \\
  https://github.com/ultralytics/assets/releases/download/v8.2.0/yolov8n.pt

# For CNN model, train using notebooks/03_train_cnn.ipynb
\`\`\`

## Step 5: Initialize Database

\`\`\`bash
python -c "from app.database import DatabaseManager; DatabaseManager()"
\`\`\`

## Step 6: Run Application

\`\`\`bash
streamlit run app/app.py
\`\`\`

The application will open at: `http://localhost:8501`

## Troubleshooting

### Issue: ModuleNotFoundError

\`\`\`bash
# Ensure virtual environment is activated
source venv/bin/activate  # macOS/Linux
venv\\Scripts\\activate      # Windows

# Reinstall requirements
pip install --upgrade pip
pip install -r requirements.txt
\`\`\`

### Issue: CUDA/GPU Not Detected

\`\`\`python
# Edit src/config.py
YOLO_DEVICE = "cpu"  # Use CPU instead
\`\`\`

### Issue: Out of Memory

\`\`\`python
# Edit src/config.py to reduce model size
YOLO_INPUT_SIZE = 416          # Reduce from 640
CNN_BATCH_SIZE = 16            # Reduce from 32
\`\`\`

### Issue: Port 8501 Already in Use

\`\`\`bash
streamlit run app/app.py --server.port 8502
\`\`\`

## Development Setup

For development and testing:

\`\`\`bash
# Install dev dependencies
pip install -e ".[dev]"

# Run tests
pytest tests/

# Format code
black src/ app/ tests/

# Lint code
flake8 src/ app/ tests/
\`\`\`

## Next Steps

1. Read the [README.md](../README.md)
2. Check [USAGE.md](./USAGE.md) for detailed usage instructions
3. Review [API_REFERENCE.md](./API_REFERENCE.md) for API documentation
4. Run Jupyter notebooks for ML training
\`\`\`
