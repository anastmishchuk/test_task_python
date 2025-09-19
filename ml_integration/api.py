from fastapi import FastAPI, HTTPException, status
from datetime import datetime
import logging

from models import TaskRequest, PredictionResponse, HealthResponse, TrainingResponse
from classifier import TaskPriorityClassifier


logger = logging.getLogger(__name__)


app = FastAPI(
    title="Task Priority Classification API",
    description="A machine learning API that predicts task priority (high/low) based on task descriptions",
    version="1.0.0",
)

classifier = TaskPriorityClassifier()


@app.on_event("startup")
async def startup_event():
    """Load model on startup if available"""
    try:
        classifier.load_model()
        logger.info("Model loaded successfully on startup")
    except FileNotFoundError:
        logger.warning("No pre-trained model found. Train a model first.")


@app.post("/predict", response_model=PredictionResponse)
async def predict_priority(request: TaskRequest):
    """
    Predict task priority based on task description.

    Returns the predicted priority (high/low) with confidence scores.
    """
    try:
        if classifier.pipeline is None:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="No model loaded. Please train or load a model first.",
            )

        result = classifier.predict(request.task_description)

        return PredictionResponse(
            task_description=request.task_description,
            predicted_priority=result["prediction"],
            confidence=result["confidence"],
            probabilities=result["probabilities"],
        )

    except Exception as e:
        logger.error(f"Prediction error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Prediction failed: {str(e)}",
        )


@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    return HealthResponse(
        status="healthy",
        model_loaded=classifier.pipeline is not None,
        timestamp=datetime.now().isoformat(),
    )


@app.post("/train", response_model=TrainingResponse)
async def train_model(csv_file: str = "example_tasks.csv"):
    """
    Train a new model using the specified CSV file.

    The CSV file should contain 'task_description' and 'priority' columns.
    """
    try:
        # Load data
        df = classifier.load_data(csv_file)

        # Train model
        accuracy = classifier.train_model(df)

        # Save model
        classifier.save_model()

        training_time = datetime.now().isoformat()

        logger.info(f"Model training completed with accuracy: {accuracy:.4f}")

        return TrainingResponse(
            message=f"Model trained successfully with accuracy {accuracy:.4f}",
            accuracy=accuracy,
            training_time=training_time,
        )

    except FileNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"CSV file '{csv_file}' not found",
        )
    except Exception as e:
        logger.error(f"Training error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Training failed: {str(e)}",
        )


@app.get("/")
async def root():
    """API documentation and information"""
    return {
        "message": "Task Priority Classification API",
        "version": "1.0.0",
        "endpoints": {
            "POST /predict": "Predict task priority",
            "GET /health": "Health check",
            "POST /train": "Train new model",
            "GET /docs": "Interactive API documentation",
            "GET /redoc": "Alternative API documentation",
        },
        "example_usage": {
            "predict": {
                "method": "POST",
                "url": "/predict",
                "body": {
                    "task_description": "Fix critical bug in authentication system"
                },
            }
        },
    }
