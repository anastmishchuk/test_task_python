import csv
import logging
import os
from datetime import datetime
from typing import List, Dict

import requests

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

API_URL = "https://jsonplaceholder.typicode.com/users"
CSV_OUTPUT_DIR = os.getenv("CSV_OUTPUT_DIR", "./data")
REQUEST_TIMEOUT = 30


def ensure_output_directory():
    """Ensure the output directory exists"""
    os.makedirs(CSV_OUTPUT_DIR, exist_ok=True)


def fetch_users_from_api() -> List[Dict]:
    """
    Fetch users from the JSONPlaceholder API

    Returns:
        List[Dict]: List of user data dictionaries
    """
    try:
        logger.info(f"Fetching users from API: {API_URL}")
        response = requests.get(API_URL, timeout=REQUEST_TIMEOUT)
        response.raise_for_status()

        users = response.json()
        logger.info(f"Successfully fetched {len(users)} users from API")
        return users

    except requests.exceptions.RequestException as e:
        logger.error(f"Failed to fetch users from API: {e}")
        raise


def save_users_to_csv(users: List[Dict]) -> str:
    """
    Save user data to CSV file with id, name, email columns

    Args:
        users: List of user dictionaries

    Returns:
        str: Path to the created CSV file
    """
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"users_{timestamp}.csv"
    filepath = os.path.join(CSV_OUTPUT_DIR, filename)

    try:
        with open(filepath, "w", newline="", encoding="utf-8") as csvfile:
            fieldnames = ["id", "name", "email"]
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

            writer.writeheader()

            for user in users:
                writer.writerow(
                    {
                        "id": user.get("id", ""),
                        "name": user.get("name", ""),
                        "email": user.get("email", ""),
                    }
                )

        logger.info(f"Successfully saved {len(users)} users to {filepath}")
        return filepath

    except IOError as e:
        logger.error(f"Failed to write CSV file: {e}")
        raise


def run_manual():
    """Run the script manually for testing"""
    try:
        logger.info("Running manual user data fetch")
        ensure_output_directory()
        users = fetch_users_from_api()
        csv_path = save_users_to_csv(users)
        print(f"Successfully saved {len(users)} users to: {csv_path}")

    except Exception as e:
        logger.error(f"Manual run failed: {e}")
        print(f"Failed: {e}")


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1 and sys.argv[1] == "manual":
        run_manual()
    else:
        print("User Data Fetcher Script")
        print("Usage:")
        print("  python main.py manual                    - Run once manually")
        print("  celery -A celery_app worker --loglevel=info    - Start Celery worker")
        print("  celery -A celery_app beat --loglevel=info      - Start Celery scheduler")
        print(
            "The script will automatically fetch users every hour when running with Celery."
        )
