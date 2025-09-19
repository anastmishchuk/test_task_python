import logging
import os
from datetime import datetime

from celery import Celery
from main import ensure_output_directory, fetch_users_from_api, save_users_to_csv

logger = logging.getLogger(__name__)

REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")

celery_app = Celery("user_fetcher")
celery_app.conf.update(
    broker_url=REDIS_URL,
    result_backend=REDIS_URL,
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    beat_schedule={
        "fetch-users-hourly": {
            "task": "celery_app.fetch_and_save_users",
            "schedule": 3600.0,  # Run every hour (3600 seconds)
        },
    },
)


@celery_app.task(bind=True, max_retries=3)
def fetch_and_save_users(self):
    """
    Celery task to fetch users from API and save to CSV

    Returns:
        dict: Task result with success status and details
    """
    try:
        logger.info("Starting user data fetch task")

        ensure_output_directory()

        users = fetch_users_from_api()

        if not users:
            logger.warning("No users fetched from API")
            return {"success": False, "message": "No users found", "users_count": 0}

        csv_path = save_users_to_csv(users)

        result = {
            "success": True,
            "message": "Users fetched and saved successfully",
            "users_count": len(users),
            "csv_path": csv_path,
            "timestamp": datetime.now().isoformat(),
        }

        logger.info(f"Task completed successfully: {result}")
        return result

    except Exception as exc:
        logger.error(f"Task failed with error: {exc}")

        if self.request.retries < self.max_retries:
            logger.info(
                f"Retrying task... (attempt {self.request.retries + 1}/{self.max_retries})"
            )
            raise self.retry(exc=exc, countdown=60)

        return {
            "success": False,
            "message": f"Task failed after {self.max_retries} retries: {str(exc)}",
            "error": str(exc),
        }
