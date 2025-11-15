# Usage Guide

## Quick Start

### 1. Run the Web Application

\`\`\`bash
streamlit run app/app.py
\`\`\`

Visit: http://localhost:8501

### 2. Upload an Image

- Go to the "Detection" page
- Click "Upload a car image"
- Select a JPG, PNG, or BMP image
- View detection and classification results

### 3. Use the Chatbot

- Navigate to the "Chatbot" page
- Ask questions about cars, specifications, or repairs
- The chatbot will provide relevant information

## Pages Overview

### Home Page
Overview and introduction to the system. Lists key features and quick start guide.

### Detection Page
**Upload and analyze car images**

Features:
- Single or batch image upload
- Real-time YOLO detection
- CNN classification results
- Confidence scores
- Drawing with bounding boxes

Example:
\`\`\`
1. Upload car.jpg
2. System detects car(s) in image
3. Each car identified with brand, model, confidence
4. Results saved to database automatically
\`\`\`

### Chatbot Page
**Interactive question-answering system**

Supported queries:
- "Tell me about Toyota Corolla"
- "My BMW won't start"
- "What are fuel-efficient cars?"
- "Repair costs for transmission?"

The chatbot can:
- Analyze uploaded images
- Provide car specifications
- Diagnose mechanical issues
- Make personalized recommendations

### Dashboard Page
**Analytics and statistics**

Shows:
- Total number of detections
- Unique brands and models detected
- Average detection confidence
- Brand distribution charts
- Recent detection history

### History Page
**View past activity**

Two tabs:
- **Detection History**: All uploaded images and results
- **Chat History**: All chatbot conversations with timestamps

## Python API Usage

### Detection Pipeline

\`\`\`python
from src.predict import PredictionPipeline
from pathlib import Path

# Initialize pipeline
pipeline = PredictionPipeline()

# Predict from file
result = pipeline.predict_image(Path('car.jpg'))

if result['success']:
    print(f"Found {result['num_cars']} cars")
    for detection in result['detections']:
        classification = detection['classification']
        print(f"{classification['brand']} {classification['model']}")
\`\`\`

### Chatbot

\`\`\`python
from src.chatbot.chatbot_core import CarRecognitionChatbot

# Initialize chatbot
chatbot = CarRecognitionChatbot()

# Process message
response = chatbot.process_message(
    "What are the specs for a BMW M440i?"
)

print(response['response'])
print(f"Intent: {response['intent']}")
\`\`\`

### Database

\`\`\`python
from app.database import DatabaseManager

# Initialize database
db = DatabaseManager()

# Get detection history
detections = db.get_detection_history(limit=10)

for det_id, image_name, brand, model, conf, timestamp in detections:
    print(f"{brand} {model} - {conf:.0%} confidence")

# Get chat history
chats = db.get_chat_history(limit=5)

for user_msg, bot_msg, intent, timestamp in chats:
    print(f"User: {user_msg}")
    print(f"Bot: {bot_msg}")
\`\`\`

## Jupyter Notebooks

### Data Exploration
\`\`\`bash
jupyter notebook notebooks/01_data_exploration.ipynb
\`\`\`

Explore the Stanford Cars dataset statistics and class distribution.

### Preprocessing
\`\`\`bash
jupyter notebook notebooks/02_preprocessing.ipynb
\`\`\`

Learn about image resizing, normalization, and augmentation.

### CNN Training
\`\`\`bash
jupyter notebook notebooks/03_train_cnn.ipynb
\`\`\`

Train a CNN model for car classification (100+ epochs recommended).

### YOLO Training
\`\`\`bash
jupyter notebook notebooks/05_train_yolo.ipynb
\`\`\`

Train a YOLO model for car detection.

### Pipeline Testing
\`\`\\`\`\`bash
jupyter notebook notebooks/07_pipeline.ipynb
\`\`\`

Test the complete end-to-end detection and classification pipeline.

### Chatbot Training
\`\`\`bash
jupyter notebook notebooks/08_chatbot_training.ipynb
\`\`\`

Test and evaluate the chatbot's NLP capabilities.

## Advanced Configuration

### Using GPU

Edit `src/config.py`:

\`\`\`python
YOLO_DEVICE = "cuda"  # Use GPU
CNN_BATCH_SIZE = 64   # Larger batch for GPU
\`\`\`

### Custom Database

For MySQL:

\`\`\`python
# In src/config.py
DATABASE_TYPE = "mysql"
MYSQL_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "your_password",
    "database": "car_recognition"
}
\`\`\`

### Model Paths

\`\`\`python
# In src/config.py
YOLO_MODEL_PATH = Path("path/to/custom/yolo.pt")
CNN_MODEL_PATH = Path("path/to/custom/cnn.h5")
\`\`\`

### Confidence Thresholds

\`\`\`python
# In src/config.py
YOLO_CONFIDENCE_THRESHOLD = 0.6  # Lower for more detections
\`\`\`

## Batch Processing

Process multiple images:

\`\`\`python
from pathlib import Path
from src.predict import PredictionPipeline

pipeline = PredictionPipeline()
image_dir = Path("data/test_images")

for image_path in image_dir.glob("*.jpg"):
    result = pipeline.predict_image(image_path)
    if result['success']:
        for det in result['detections']:
            classification = det['classification']
            print(f"{image_path.name}: {classification['brand']}")
\`\`\`

## API Deployment (Optional)

Deploy as REST API using FastAPI:

\`\`\`bash
# Create app.py with FastAPI routes
# Run with:
uvicorn app:app --host 0.0.0.0 --port 8000
\`\`\`

Example API:

\`\`\`bash
curl -X POST http://localhost:8000/predict \\
  -F "file=@car.jpg"
\`\`\`

## Performance Tips

1. **GPU Acceleration**: Use CUDA for 10x faster inference
2. **Batch Processing**: Process multiple images together
3. **Model Quantization**: Use INT8 models for faster inference
4. **Caching**: Cache results for identical inputs
5. **Reduce Input Size**: Use 416x416 instead of 640x640

## Troubleshooting

### Slow Detection

- Check if GPU is being used: `nvidia-smi`
- Reduce `YOLO_INPUT_SIZE` to 416
- Enable GPU in config: `YOLO_DEVICE = "cuda"`

### High Memory Usage

- Reduce `CNN_BATCH_SIZE`
- Reduce `YOLO_INPUT_SIZE`
- Process images one at a time

### Low Accuracy

- Ensure models are properly trained
- Check image quality and lighting
- Adjust confidence thresholds
\`\`\`
