
import csv
import shutil
import torch

from pathlib import Path
from dataset_loader import test_loader, test_dataset
from model import create_model, DEVICE, CLASSES



MODEL_PATH = Path("ml/saved_model/best_model_v3.pth")
RESULTS_DIR = Path("ml/results")
ERRORS_DIR = RESULTS_DIR / "misclassified_v3"

RESULTS_DIR.mkdir(parents=True, exist_ok=True)
ERRORS_DIR.mkdir(parents=True, exist_ok=True)


def inspect_errors():
    checkpoint = torch.load(
        MODEL_PATH,
        map_location=DEVICE,
        weights_only=True
    )

    model = create_model()
    model.load_state_dict(checkpoint["model_state_dict"])
    model = model.to(DEVICE)
    model.eval()

    results = []
    sample_index = 0

    with torch.no_grad():
        for images, labels in test_loader:
            images = images.to(DEVICE)

            outputs = model(images)
            probabilities = torch.softmax(outputs, dim=1)

            confidences, predictions = probabilities.max(dim=1)

            for i in range(len(labels)):
                actual_index = labels[i].item()
                predicted_index = predictions[i].item()

                image_path = Path(
                    test_dataset.samples[sample_index][0]
                )

                actual_class = CLASSES[actual_index]
                predicted_class = CLASSES[predicted_index]

                predicted_confidence = confidences[i].item() * 100
                actual_confidence = (
                    probabilities[i][actual_index].item() * 100
                )

                results.append({
                    "image": str(image_path),
                    "actual": actual_class,
                    "predicted": predicted_class,
                    "predicted_confidence": round(
                        predicted_confidence, 2
                    ),
                    "actual_class_probability": round(
                        actual_confidence, 2
                    )
                })

                if actual_index != predicted_index:
                    destination = (
                        ERRORS_DIR /
                        f"{sample_index}_{actual_class}_predicted_{predicted_class}_{image_path.name}"
                    )

                    shutil.copy2(image_path, destination)

                sample_index += 1

    csv_path = RESULTS_DIR / "test_predictions.csv"

    with open(csv_path, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=[
                "image",
                "actual",
                "predicted",
                "predicted_confidence",
                "actual_class_probability"
            ]
        )

        writer.writeheader()
        writer.writerows(results)

    errors = [
        result for result in results
        if result["actual"] != result["predicted"]
    ]

    print("\nERROR INSPECTION COMPLETED")
    print("--------------------------")
    print("Total test images:", len(results))
    print("Correct predictions:", len(results) - len(errors))
    print("Misclassified images:", len(errors))

    print("\nMISCLASSIFIED IMAGES:")

    for error in errors:
        print("\nImage:", error["image"])
        print("Actual:", error["actual"])
        print("Predicted:", error["predicted"])
        print(
            "Predicted confidence:",
            f'{error["predicted_confidence"]:.2f}%'
        )
        print(
            "Actual class probability:",
            f'{error["actual_class_probability"]:.2f}%'
        )

    print("\nAll predictions saved to:", csv_path)
    print("Misclassified images copied to:", ERRORS_DIR)


if __name__ == "__main__":
    inspect_errors()
