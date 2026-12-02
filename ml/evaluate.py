
import torch
from pathlib import Path
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix
)

from dataset_loader import test_loader
from model import create_model, DEVICE, CLASSES


MODEL_PATH = Path("ml/saved_model/best_model_v3.pth")


def evaluate():
    if not MODEL_PATH.exists():
        raise FileNotFoundError("Trained model checkpoint not found!")

    checkpoint = torch.load(
        MODEL_PATH,
        map_location=DEVICE,
        weights_only=True
    )

    model = create_model()
    model.load_state_dict(checkpoint["model_state_dict"])
    model = model.to(DEVICE)
    model.eval()

    actual_labels = []
    predicted_labels = []

    with torch.no_grad():
        for images, labels in test_loader:
            images = images.to(DEVICE)

            outputs = model(images)
            predictions = outputs.argmax(dim=1)

            actual_labels.extend(labels.numpy())
            predicted_labels.extend(predictions.cpu().numpy())

    accuracy = accuracy_score(
        actual_labels,
        predicted_labels
    )

    print("\nFRUITSCAN AI TEST RESULTS")
    print("-------------------------")
    print(f"Test images: {len(actual_labels)}")
    print(f"Test Accuracy: {accuracy * 100:.2f}%")

    print("\nClassification Report:")
    print(classification_report(
        actual_labels,
        predicted_labels,
        labels=list(range(len(CLASSES))),
        target_names=CLASSES,
        digits=4,
        zero_division=0
    ))

    print("Confusion Matrix:")
    print(confusion_matrix(
        actual_labels,
        predicted_labels,
        labels=list(range(len(CLASSES)))
    ))


if __name__ == "__main__":
    evaluate()

