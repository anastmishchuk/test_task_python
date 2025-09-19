import pandas as pd
import joblib
import os
import logging
from datetime import datetime
from typing import Dict
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report


logger = logging.getLogger(__name__)


class TaskPriorityClassifier:
    """Machine learning classifier for task priority prediction"""

    def __init__(self):
        self.model = None
        self.vectorizer = None
        self.pipeline = None

    def load_data(self, csv_file_path: str) -> pd.DataFrame:
        """Load and preprocess CSV data"""
        try:
            df = pd.read_csv(csv_file_path)
            logger.info(f"Loaded {len(df)} rows from {csv_file_path}")

            required_columns = ["task_description", "priority"]
            if not all(col in df.columns for col in required_columns):
                raise ValueError(f"CSV must contain columns: {required_columns}")

            df = df.dropna()
            df["task_description"] = df["task_description"].str.strip()
            df["priority"] = df["priority"].str.lower().str.strip()

            valid_priorities = ["high", "low"]
            df = df[df["priority"].isin(valid_priorities)]

            if df.empty:
                raise ValueError("No valid data found after cleaning")

            logger.info(f"Data distribution: {df['priority'].value_counts().to_dict()}")
            return df

        except Exception as e:
            logger.error(f"Error loading data: {str(e)}")
            raise

    def train_model(self, df: pd.DataFrame) -> float:
        """Train the text classification model"""
        try:
            x = df["task_description"]
            y = df["priority"]

            x_train, x_test, y_train, y_test = train_test_split(
                x, y, test_size=0.2, random_state=42, stratify=y
            )

            self.pipeline = Pipeline(
                [
                    (
                        "tfidf",
                        TfidfVectorizer(
                            max_features=5000,
                            ngram_range=(1, 2),
                            stop_words="english",
                            lowercase=True,
                        ),
                    ),
                    ("classifier", MultinomialNB(alpha=1.0)),
                ]
            )

            logger.info("Training the model...")
            self.pipeline.fit(x_train, y_train)

            # Evaluate the model
            y_pred = self.pipeline.predict(x_test)
            accuracy = accuracy_score(y_test, y_pred)

            logger.info(f"Model accuracy: {accuracy:.4f}")
            logger.info(
                f"Classification Report:\n{classification_report(y_test, y_pred)}"
            )

            return accuracy

        except Exception as e:
            logger.error(f"Error training model: {str(e)}")
            raise

    def save_model(self, model_path: str = "task_priority_model.pkl"):
        """Save the trained model to disk"""
        try:
            if self.pipeline is None:
                raise ValueError("No trained model to save")

            model_data = {
                "pipeline": self.pipeline,
                "training_time": datetime.now().isoformat(),
                "model_type": "MultinomialNB with TF-IDF",
            }

            joblib.dump(model_data, model_path)
            logger.info(f"Model saved to {model_path}")

        except Exception as e:
            logger.error(f"Error saving model: {str(e)}")
            raise

    def load_model(self, model_path: str = "task_priority_model.pkl"):
        """Load a trained model from disk"""
        try:
            if not os.path.exists(model_path):
                raise FileNotFoundError(f"Model file {model_path} not found")

            model_data = joblib.load(model_path)
            self.pipeline = model_data["pipeline"]
            logger.info(f"Model loaded from {model_path}")
            logger.info(
                f"Model trained at: {model_data.get('training_time', 'Unknown')}"
            )

        except Exception as e:
            logger.error(f"Error loading model: {str(e)}")
            raise

    def predict(self, task_description: str) -> Dict:
        """Predict priority for a single task description"""
        try:
            if self.pipeline is None:
                raise ValueError("No model loaded. Train or load a model first.")

            prediction = self.pipeline.predict([task_description])[0]
            probability = self.pipeline.predict_proba([task_description])[0]

            # Get class probabilities
            classes = self.pipeline.classes_
            prob_dict = {classes[i]: float(probability[i]) for i in range(len(classes))}

            return {
                "prediction": prediction,
                "probabilities": prob_dict,
                "confidence": float(max(probability)),
            }

        except Exception as e:
            logger.error(f"Error making prediction: {str(e)}")
            raise
