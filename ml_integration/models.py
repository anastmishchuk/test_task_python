from pydantic import BaseModel, Field
from typing import Dict


class TaskRequest(BaseModel):
    task_description: str = Field(
        ..., min_length=1, description="Description of the task to classify"
    )


class PredictionResponse(BaseModel):
    task_description: str
    predicted_priority: str
    confidence: float
    probabilities: Dict[str, float]


class HealthResponse(BaseModel):
    status: str
    model_loaded: bool
    timestamp: str


class TrainingResponse(BaseModel):
    message: str
    accuracy: float
    training_time: str
