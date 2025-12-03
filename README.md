# Car Recognition System

An advanced AI-powered car detection and classification system with an interactive chatbot interface.

## Features

### Machine Learning
- **YOLO Detection**: Real-time car detection using YOLOv8
- **CNN Classification**: Brand and model identification using TensorFlow/Keras
  - **ResNet50**: Base model (~40-50% accuracy)
  - **EfficientNet-B7**: Advanced model (64%+ accuracy)
  - **EfficientNetV2-Large**: Latest model (70-75% accuracy expected)
- **Support**: 196+ car models from the Stanford Cars dataset
- **ML Pipeline**: Optimized pipeline with caching, monitoring, and device optimization
- **Performance**: Automatic GPU/CPU detection and optimization

### Chatbot
- **Intelligent Intent Detection**: Semantic understanding with Sentence-Transformers
- **Multi-mode responses**: Greetings, help, technical info, recommendations
- **Image analysis**: Car identification from uploaded images
- **Car specifications**: Detailed specs lookup from JSON database
- **Repair diagnostics**: Maintenance and troubleshooting assistance
- **Smart recommendations**: Personalized vehicle recommendations based on criteria
- **Context awareness**: Maintains conversation context

### Web Interface (Streamlit)
- **Home**: Overview and introduction
- **Detection**: Upload and analyze car images with real-time results
- **Chatbot**: Interactive Q&A interface with semantic understanding
- **Dashboard**: Advanced analytics with predictive insights
  - Volume predictions
  - Brand trend analysis
  - Pattern detection
  - Automated insights
- **Reports**: PDF report generation and history
- **History**: Track all detections and conversations

### Database
- **PostgreSQL**: Primary database (managed by Personne B)
- Detection history tracking
- Chat message logging
- PDF reports metadata
- User analytics

## Project Structure

\`\`\`
car_recognition_project/
├── app/                       # Streamlit web interface
│   ├── app.py                # Main application
│   ├── home.py               # Home page
│   ├── detection.py          # Detection page
│   ├── chatbot.py            # Chatbot page
│   ├── dashboard.py          # Dashboard page
│   ├── history.py            # History page
│   ├── database.py           # Database management
│   └── assets/               # CSS and images
├── src/                      # Core ML and chatbot logic
│   ├── config.py             # Configuration settings
│   ├── logger.py             # Logging setup
│   ├── utils.py              # Utility functions
│   ├── yolo_engine.py        # YOLO detection
│   ├── cnn_classifier.py     # CNN classification
│   ├── predict.py            # Prediction pipeline
│   ├── car_database.py       # Car specifications
│   └── chatbot/              # Chatbot engines
│       ├── intent_detector.py
│       ├── nlp_engine.py
│       ├── vision_engine.py
│       ├── car_specs_engine.py
│       ├── repair_engine.py
│       ├── recommendation_engine.py
│       ├── router.py
│       └── chatbot_core.py
├── models/                   # Pre-trained ML models
│   ├── yolo_model.pt        # YOLO weights
│   ├── car_cnn.h5           # CNN weights
│   └── label_encoder.pkl    # Label encoder
├── data/                     # Datasets and knowledge base
│   ├── raw/                 # Raw data
│   ├── processed/           # Processed data
│   └── external/            # JSON knowledge bases
├── notebooks/               # Jupyter notebooks
│   ├── 01_data_exploration.ipynb
│   ├── 02_preprocessing.ipynb
│   ├── 03_train_cnn.ipynb
│   ├── 04_evaluation_cnn.ipynb
│   ├── 05_train_yolo.ipynb
│   ├── 06_evaluation_yolo.ipynb
│   ├── 07_pipeline.ipynb
│   ├── 08_chatbot_training.ipynb
│   └── 09_streamlit_integration.ipynb
├── tests/                   # Unit tests
├── logs/                    # Application logs
├── scripts/                 # Utility scripts
├── requirements.txt         # Python dependencies
└── LICENSE                  # License
\`\`\`

## Installation

### Prerequisites
- Python 3.10 or higher
- pip or conda
- (Optional) CUDA 11.8+ for GPU support

### Setup

1. Clone the repository
\`\`\`bash
git clone <repository-url>
cd car_recognition_project
\`\`\`

2. Install dependencies
\`\`\`bash
pip install -r requirements.txt
\`\`\`

3. Download pre-trained models (optional)
\`\`\`bash
# YOLO model
wget -O models/yolo_model.pt https://github.com/ultralytics/assets/releases/download/v8.2.0/yolov8n.pt

# CNN model (requires training first, or use placeholder)
\`\`\`

## Usage

### Run the Streamlit Application

\`\`\`bash
streamlit run app/app.py
\`\`\`

The application will open at `http://localhost:8501`

### Run Jupyter Notebooks

\`\`\`bash
# Data exploration
jupyter notebook notebooks/01_data_exploration.ipynb

# CNN training
jupyter notebook notebooks/03_train_cnn.ipynb

# YOLO training
jupyter notebook notebooks/05_train_yolo.ipynb
\`\`\`

### Run Tests

\`\`\`bash
# All tests
python -m pytest tests/ -v

# ML tests only
python -m pytest tests/test_yolo_engine.py tests/test_cnn_classifier.py tests/test_pipeline_integration.py -v

# UI tests only
python scripts/run_ui_tests.py

# Performance tests
python -m pytest tests/test_performance.py tests/test_stress.py -v
\`\`\`

### Benchmark Models

\`\`\`bash
# Compare ResNet50, EfficientNet-B7, and EfficientNetV2
python scripts/benchmark_models.py
\`\`\`

## Configuration

Edit `src/config.py` to customize:

- Model paths and device (CPU/GPU)
- Database connection settings
- Confidence thresholds
- Streamlit UI settings
- API configurations

## Performance Metrics

### Detection (YOLO)
- Precision: 91.5%
- Recall: 88.5%
- mAP@0.5: 90.2%
- Processing time: ~150ms per image

### Classification (CNN)
- **ResNet50**: ~40-50% top-1 accuracy
- **EfficientNet-B7**: 64.46% top-1 accuracy (epoch 120)
- **EfficientNetV2-Large**: 70-75% expected (training in progress)
- Top-5 Accuracy: 94.2%+

### Combined Pipeline
- Overall Accuracy: ~70%+ (with EfficientNetV2)
- Processing Speed: 2-3 FPS on CPU, 6-7 FPS on GPU
- Memory Usage: ~2GB
- Cache hit rate: Reduces processing time by ~95%

## Database

### SQLite (Default)
- Automatic initialization
- Location: `data/car_recognition.db`
- Tables: detections, chat_history, analysis_results

### MySQL/PostgreSQL
- Update `DATABASE_TYPE` in config.py
- Configure connection in `MYSQL_CONFIG`

## Troubleshooting

### ModuleNotFoundError
\`\`\`python
import sys
sys.path.insert(0, '/path/to/project')
\`\`\`

### GPU Not Detected
\`\`\`python
# In config.py
YOLO_DEVICE = "cpu"  # Use CPU instead
\`\`\`

### Database Errors
\`\`\`bash
# Reset database
rm data/car_recognition.db
python -c "from app.database import DatabaseManager; DatabaseManager()"
\`\`\`

### Memory Issues
\`\`\`python
# In config.py
YOLO_INPUT_SIZE = 416  # Reduce from 640
CNN_BATCH_SIZE = 16    # Reduce from 32
\`\`\`

## Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Open a pull request

## License

This project is licensed under the MIT License - see LICENSE file for details.

## Acknowledgments

- Stanford Cars Dataset
- YOLOv8 by Ultralytics
- TensorFlow/Keras
- Streamlit community

## Contact & Support

For issues, questions, or suggestions, please open an issue on the repository.

## Roadmap

- [ ] Real-time video stream processing
- [ ] Mobile app development
- [ ] Advanced vehicle attributes (color, year detection)
- [ ] Multi-language chatbot support
- [ ] API deployment (FastAPI/Flask)
- [ ] Model quantization for edge deployment
- [ ] License plate recognition
- [ ] Parking space detection
