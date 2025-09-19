import argparse
import uvicorn
from utils import create_example_csv, setup_logging
from classifier import TaskPriorityClassifier
from api import app


logger = setup_logging()


def main():
    """Main function to handle command line operations"""
    parser = argparse.ArgumentParser(
        description="Task Priority Classification System with FastAPI"
    )
    parser.add_argument(
        "--csv-file",
        default="example_tasks.csv",
        help="Path to CSV file with training data",
    )
    parser.add_argument(
        "--model-file",
        default="task_priority_model.pkl",
        help="Path to save/load model file",
    )
    parser.add_argument("--train", action="store_true", help="Train a new model")
    parser.add_argument(
        "--create-example", action="store_true", help="Create example CSV file"
    )
    parser.add_argument("--host", default="127.0.0.1", help="API host address")
    parser.add_argument("--port", type=int, default=8000, help="API port number")
    parser.add_argument(
        "--reload", action="store_true", help="Enable auto-reload for development"
    )

    args = parser.parse_args()

    classifier = TaskPriorityClassifier()

    if args.create_example:
        create_example_csv(args.csv_file)
        if not args.train:
            print("Example CSV created. Use --train to train a model.")

    if args.train:
        logger.info("Starting model training...")

        df = classifier.load_data(args.csv_file)

        accuracy = classifier.train_model(df)

        classifier.save_model(args.model_file)

        logger.info(f"Training completed with accuracy: {accuracy:.4f}")
        print(f"Model saved to {args.model_file}")

    logger.info(f"Starting FastAPI server on {args.host}:{args.port}")
    logger.info(f"Interactive docs available at: http://{args.host}:{args.port}/docs")
    logger.info(f"Alternative docs at: http://{args.host}:{args.port}/redoc")

    uvicorn.run(app, host=args.host, port=args.port, reload=args.reload)


if __name__ == "__main__":
    main()
