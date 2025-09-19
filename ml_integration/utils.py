import pandas as pd
import logging


logger = logging.getLogger(__name__)


def create_example_csv(filename: str = "example_tasks.csv"):
    """Create example CSV file for testing"""
    example_data = [
        ("Fix login bug on website", "high"),
        ("Update user profile page", "low"),
        ("Implement new API endpoint", "high"),
        ("Refactor old code", "low"),
        ("Write unit tests for API", "high"),
        ("Clean up temporary files", "low"),
        ("Optimize database queries", "high"),
        ("Update documentation", "low"),
        ("Fix critical security vulnerability", "high"),
        ("Reorganize project folders", "low"),
        ("Implement user authentication", "high"),
        ("Update README file", "low"),
        ("Debug production issue", "high"),
        ("Cleanup unused imports", "low"),
        ("Implement data validation", "high"),
        ("Format code style", "low"),
        ("Fix memory leak", "high"),
        ("Update comments", "low"),
        ("Implement error handling", "high"),
        ("Rename variables", "low"),
        ("Setup CI/CD pipeline", "high"),
        ("Update package versions", "low"),
        ("Implement caching mechanism", "high"),
        ("Organize imports", "low"),
        ("Fix performance bottleneck", "high"),
    ]

    df = pd.DataFrame(example_data, columns=["task_description", "priority"])
    df.to_csv(filename, index=False)
    logger.info(f"Created {filename} with sample data")


def setup_logging():
    """Setup logging configuration"""
    logging.basicConfig(level=logging.INFO)
    return logging.getLogger(__name__)
