# Model Training Guide

## Prerequisites

- 16GB+ RAM
- NVIDIA GPU with 8GB+ VRAM (recommended)
- Stanford Cars dataset or similar
- 2-4 hours for full training

## CNN Training

### 1. Prepare Dataset

\`\`\`bash
# Download Stanford Cars dataset
cd data/raw
wget http://imagenet.stanford.edu/internal/_cvpr16/stanford_cars.tar
tar -xf stanford_cars.tar
\`\`\`

### 2. Run Training Notebook

\`\`\`bash
jupyter notebook notebooks/03_train_cnn.ipynb
\`\`\`

### 3. Training Configuration

Edit `src/config.py`:

\`\`\`python
CNN_BATCH_SIZE = 32          # Increase for faster training
CNN_NUM_CLASSES = 196        # Stanford Cars dataset
YOLO_DEVICE = "cuda"         # Use GPU
\`\`\`

### 4. Expected Results

- Training time: 2-3 hours on GPU
- Final accuracy: 78-82%
- Model size: 200-300 MB

## YOLO Training

### 1. Prepare Dataset

\`\`\`bash
# Create YOLO format annotations
# Images in: data/images/train/, data/images/val/
# Labels in: data/labels/train/, data/labels/val/
\`\`\`

### 2. Run Training

\`\`\`bash
jupyter notebook notebooks/05_train_yolo.ipynb
\`\`\`

### 3. Expected Results

- Training time: 3-4 hours on GPU
- mAP@0.5: 90%+
- Model size: 50-100 MB

## Advanced Training

### Transfer Learning

\`\`\`python
# Use pre-trained weights
from ultralytics import YOLO

model = YOLO('yolov8m.pt')  # Medium model
results = model.train(
    data='data.yaml',
    epochs=100,
    imgsz=640,
    device=0
)
\`\`\`

### Custom Dataset

\`\`\`python
# Create custom data.yaml
path: /path/to/dataset
train: images/train
val: images/val
test: images/test

nc: 80  # number of classes
names: ['car', 'bus', 'truck']
\`\`\`

### Fine-tuning

\`\`\`python
# Fine-tune existing model
from tensorflow.keras.models import load_model

model = load_model('models/car_cnn.h5')
model.layers[-3:].trainable = True  # Only train last 3 layers

model.compile(
    optimizer=Adam(learning_rate=0.00001),
    loss='categorical_crossentropy',
    metrics=['accuracy']
)

model.fit(train_data, epochs=50)
\`\`\`

## Monitoring Training

### TensorBoard

\`\`\`bash
# Run TensorBoard
tensorboard --logdir=logs/

# Visit http://localhost:6006
\`\`\`

### Metrics to Monitor

- Training accuracy
- Validation accuracy
- Training loss
- Validation loss
- Learning rate schedule

## Model Evaluation

After training:

\`\`\`bash
jupyter notebook notebooks/04_evaluation_cnn.ipynb
jupyter notebook notebooks/06_evaluation_yolo.ipynb
\`\`\`

Expected metrics:
- CNN: 78-82% top-1 accuracy
- YOLO: 90%+ mAP@0.5

## Saving & Exporting

### Save CNN Model

\`\`\`python
model.save('models/car_cnn.h5')  # HDF5 format
model.save('models/car_cnn.keras')  # Keras format
\`\`\`

### Save YOLO Model

\`\`\`bash
# Automatic during training
# Results in: runs/detect/train/weights/best.pt
cp runs/detect/train/weights/best.pt models/yolo_model.pt
\`\`\`

## Troubleshooting

### Out of Memory

\`\`\`python
# Reduce batch size
batch_size = 8  # From 32

# Reduce image size
imgsz = 416  # From 640
\`\`\`

### Poor Accuracy

- Check data quality
- Verify annotations
- Increase training epochs
- Use data augmentation
- Check class imbalance

### Training Crashes

- Reduce batch size
- Check GPU memory
- Verify dataset format
- Check file paths
\`\`\`
