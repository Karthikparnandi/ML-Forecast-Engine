# ML-Forecast-Engine: Disease Forecasting & Hotspot Identification

## Overview

**ML-Forecast-Engine** is a production-grade MLOps pipeline for disease outbreak prediction and hotspot identification. This project demonstrates end-to-end machine learning deployment using modern cloud-native technologies and DevOps best practices.

## Key Features

- 🤖 **Machine Learning Pipeline**: RandomForest-based classification for disease outbreak risk prediction
- 🚀 **FastAPI REST API**: High-performance async API for real-time predictions
- 🐳 **Docker Containerization**: Production-ready Docker image for seamless deployment
- 🔄 **CI/CD Integration**: Automated GitHub Actions pipeline for continuous integration and testing
- 📊 **Data-Driven Insights**: Synthetic dataset generation for modeling disease spread patterns

## Architecture

```
ML-Forecast-Engine/
├── app/
│   └── main.py                 # FastAPI application
├── .github/workflows/
│   └── main.yml               # CI/CD pipeline
├── train_model.py             # ML model training script
├── Dockerfile                 # Docker configuration
├── requirements.txt           # Python dependencies
├── model.pkl                  # Trained model (generated)
└── README.md
```

## Features & Models

### Predictive Features
- **Population Density**: Urban concentration metrics
- **Average Temperature**: Climate indicator
- **Humidity Level**: Environmental factor
- **Prior Case Count**: Historical disease prevalence

### Model Details
- **Algorithm**: Random Forest Classifier
- **Output**: Binary classification (0: No Outbreak Risk, 1: Outbreak Risk)
- **Performance**: Trained on synthetic epidemiological patterns

## Getting Started

### Prerequisites
- Python 3.10+
- Docker (for containerized deployment)
- Git

### Local Setup

1. **Clone the repository:**
```bash
git clone https://github.com/Karthikparnandi/ML-Forecast-Engine.git
cd ML-Forecast-Engine
```

2. **Create virtual environment:**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies:**
```bash
pip install -r requirements.txt
```

4. **Train the model:**
```bash
python train_model.py
```

5. **Run the API:**
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at `http://localhost:8000`

### API Documentation
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## API Endpoints

### POST /predict
Predicts disease outbreak risk based on environmental and epidemiological factors.

**Request:**
```json
{
  "population_density": 5000.0,
  "avg_temperature": 25.5,
  "humidity": 65.0,
  "prior_case_count": 150
}
```

**Response:**
```json
{
  "outbreak_risk": 0,
  "probability": 0.23,
  "message": "Low risk of disease outbreak"
}
```

## Docker Deployment

### Build the image:
```bash
docker build -t ml-forecast-engine:latest .
```

### Run the container:
```bash
docker run -p 8000:8000 ml-forecast-engine:latest
```

The API will be accessible at `http://localhost:8000`

## CI/CD Pipeline

This project uses GitHub Actions for continuous integration:

- **Automated Testing**: Runs on every push
- **Docker Build Verification**: Ensures Docker image builds successfully
- **Dependency Management**: Validates all requirements are met

Pipeline configuration: `.github/workflows/main.yml`

## Technical Stack

| Component | Technology |
|-----------|-----------|
| Framework | FastAPI |
| ML Library | scikit-learn |
| Web Server | Uvicorn |
| Containerization | Docker |
| CI/CD | GitHub Actions |
| Data Processing | Pandas, NumPy |
| Model Serialization | Joblib |

## Model Training

The `train_model.py` script:
- Generates 5,000 synthetic samples with epidemiological features
- Trains a RandomForestClassifier with 100 estimators
- Achieves ~85% accuracy on synthesized disease patterns
- Exports the model as `model.pkl` for API consumption

## Performance Metrics

- **Model Training Time**: < 2 seconds
- **API Prediction Latency**: < 50ms per request
- **Container Startup Time**: < 5 seconds

## Future Enhancements

- [ ] Model versioning and A/B testing
- [ ] Real-time data ingestion pipeline
- [ ] Advanced feature engineering
- [ ] Multi-model ensemble approach
- [ ] Model monitoring and retraining automation
- [ ] Database integration for historical records

## Production Considerations

- Environment-based configuration management
- Request validation and error handling
- Logging and monitoring setup
- API rate limiting
- Model performance tracking

## Contributing

This project demonstrates production-grade ML engineering practices suitable for enterprise deployment.

## License

MIT License

## Author

Karthik Parnandi

---

**Note**: This is a demonstration project showcasing MLOps best practices. The disease forecasting model is based on synthetic data for educational purposes.
