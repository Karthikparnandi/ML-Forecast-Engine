"""
FastAPI Application for Disease Forecasting and Hotspot Identification
Loads the trained ML model and provides REST API endpoints for predictions
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
import joblib
import os
from typing import Dict, Any
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Disease Forecasting API",
    description="ML-Ops Pipeline for disease outbreak prediction and hotspot identification",
    version="1.0.0"
)

# Load model at startup
MODEL_PATH = "model.pkl"
model = None

@app.on_event("startup")
async def load_model():
    """Load the trained ML model on application startup"""
    global model

    if not os.path.exists(MODEL_PATH):
        logger.error(f"Model file not found at {MODEL_PATH}")
        raise RuntimeError(f"Model file not found at {MODEL_PATH}")

    try:
        model = joblib.load(MODEL_PATH)
        logger.info(f"Model loaded successfully from {MODEL_PATH}")
    except Exception as e:
        logger.error(f"Error loading model: {str(e)}")
        raise RuntimeError(f"Error loading model: {str(e)}")

# Request/Response Models
class PredictionRequest(BaseModel):
    """Input data for disease outbreak prediction"""
    population_density: float = Field(..., description="Population density (people per km²)", gt=0)
    avg_temperature: float = Field(..., description="Average temperature in Celsius")
    humidity: float = Field(..., description="Humidity level (0-100%)", ge=0, le=100)
    prior_case_count: float = Field(..., description="Prior case count", ge=0)

    class Config:
        json_schema_extra = {
            "example": {
                "population_density": 8500.0,
                "avg_temperature": 22.5,
                "humidity": 65.0,
                "prior_case_count": 150.0
            }
        }

class PredictionResponse(BaseModel):
    """Output from disease outbreak prediction"""
    outbreak_risk: int = Field(..., description="Binary classification: 0 (No Risk) or 1 (Outbreak Risk)")
    probability: float = Field(..., description="Probability of outbreak risk (0.0 to 1.0)")
    message: str = Field(..., description="Human-readable risk assessment message")

    class Config:
        json_schema_extra = {
            "example": {
                "outbreak_risk": 1,
                "probability": 0.78,
                "message": "High risk of disease outbreak detected"
            }
        }

# Health Check Endpoint
@app.get("/", tags=["Status"])
async def root():
    """Root endpoint - API status check"""
    return {
        "status": "running",
        "service": "Disease Forecasting API",
        "version": "1.0.0",
        "docs": "/docs"
    }

@app.get("/health", tags=["Status"])
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "model_loaded": model is not None
    }

# Prediction Endpoints
@app.post("/predict", response_model=PredictionResponse, tags=["Predictions"])
async def predict(request: PredictionRequest) -> PredictionResponse:
    """
    Predict disease outbreak risk based on environmental and epidemiological factors.

    **Features:**
    - **population_density**: Urban concentration metric (people/km²)
    - **avg_temperature**: Climate indicator in Celsius
    - **humidity**: Environmental moisture level (%)
    - **prior_case_count**: Historical disease prevalence count

    **Response:**
    - **outbreak_risk**: Binary classification (0=No Risk, 1=Outbreak Risk)
    - **probability**: Confidence score (0.0-1.0)
    - **message**: Risk assessment interpretation
    """

    if model is None:
        logger.error("Model not loaded")
        raise HTTPException(status_code=500, detail="Model not loaded")

    try:
        # Prepare input features in the correct order
        features = [[
            request.population_density,
            request.avg_temperature,
            request.humidity,
            request.prior_case_count
        ]]

        # Get prediction and probability
        prediction = model.predict(features)[0]
        probability = model.predict_proba(features)[0][prediction]

        # Generate risk assessment message
        if prediction == 0:
            if probability >= 0.8:
                message = "Very low risk of disease outbreak"
            else:
                message = "Low risk of disease outbreak"
        else:
            if probability >= 0.8:
                message = "High risk of disease outbreak detected"
            else:
                message = "Moderate risk of disease outbreak"

        logger.info(f"Prediction made - Risk: {prediction}, Probability: {probability:.4f}")

        return PredictionResponse(
            outbreak_risk=int(prediction),
            probability=round(probability, 4),
            message=message
        )

    except Exception as e:
        logger.error(f"Error during prediction: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Prediction error: {str(e)}")

@app.post("/predict-batch", tags=["Predictions"])
async def predict_batch(predictions: list[PredictionRequest]) -> Dict[str, Any]:
    """
    Batch prediction for multiple locations.

    **Returns:**
    - predictions: List of outbreak risk predictions
    - count: Number of predictions made
    - high_risk_count: Number of high-risk locations detected
    """

    if model is None:
        logger.error("Model not loaded")
        raise HTTPException(status_code=500, detail="Model not loaded")

    try:
        results = []
        high_risk_count = 0

        for request in predictions:
            features = [[
                request.population_density,
                request.avg_temperature,
                request.humidity,
                request.prior_case_count
            ]]

            prediction = model.predict(features)[0]
            probability = model.predict_proba(features)[0][prediction]

            if prediction == 1:
                high_risk_count += 1

            results.append({
                "outbreak_risk": int(prediction),
                "probability": round(probability, 4),
                "location_features": request.dict()
            })

        logger.info(f"Batch prediction completed - {len(predictions)} samples processed")

        return {
            "predictions": results,
            "count": len(predictions),
            "high_risk_count": high_risk_count,
            "high_risk_percentage": round((high_risk_count / len(predictions) * 100), 2) if predictions else 0
        }

    except Exception as e:
        logger.error(f"Error during batch prediction: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Batch prediction error: {str(e)}")

# Model Info Endpoint
@app.get("/model-info", tags=["Model"])
async def model_info():
    """Get information about the loaded model"""
    if model is None:
        raise HTTPException(status_code=500, detail="Model not loaded")

    return {
        "algorithm": "RandomForestClassifier",
        "features": [
            "population_density",
            "avg_temperature",
            "humidity",
            "prior_case_count"
        ],
        "classes": {
            "0": "No Outbreak Risk",
            "1": "Outbreak Risk"
        },
        "n_estimators": model.n_estimators,
        "max_depth": model.max_depth,
        "model_file": MODEL_PATH
    }

# Error handling
@app.exception_handler(ValueError)
async def value_error_handler(request, exc):
    """Handle validation errors"""
    logger.error(f"Validation error: {str(exc)}")
    return {
        "error": "Validation Error",
        "detail": str(exc)
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
