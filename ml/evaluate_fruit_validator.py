
from pathlib import Path

import torch
import torch.nn as nn

from torch.utils.data import DataLoader
from torchvision import datasets, transforms

from fruit_validator_model import (
    create_fruit_validator,
    CLASSES,
    IMAGE_SIZE,
    DEVICE
)


BASE_DIR = Path(__file__).resolve().parent.parent

TEST_DIR = (
    BASE_DIR
    / "fruit_validator_dataset"
    / "binary_dataset"
    / "test"
)

MODEL_PATH = (
    BASE_DIR
    / "ml"
    / "saved_model"
    / "fruit_validator_v1.pth"
)

BATCH_SIZE = 32


def main():
    print("FRUITSCAN AI - Fruit Validator Evaluation")
    print("-----------------------------------------")
    print("Device:", DEVICE)

    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            f"Model checkpoint not found: {MODEL_PATH}"
        )

    transform = transforms.Compose([
        transforms.Resize((IMAGE_SIZE, IMAGE_SIZE)),
        transforms.ToTensor(),
        transforms.Normalize(
            mean=[0.485, 0.456, 0.406],
            std=[0.229, 0.224, 0.225]
        )
    ])

    test_dataset = datasets.ImageFolder(
        TEST_DIR,
        transform=transform
    )

    if test_dataset.classes != CLASSES:
        raise ValueError(
            f"Test classes do not match: {test_dataset.classes}"
        )

    test_loader = DataLoader(
        test_dataset,
        batch_size=BATCH_SIZE,
        shuffle=False,
        num_workers=0,
        pin_memory=DEVICE.type == "cuda"
    )

    checkpoint = torch.load(
        MODEL_PATH,
        map_location=DEVICE,
        weights_only=True
    )

    if checkpoint["class_names"] != CLASSES:
        raise ValueError("Checkpoint classes do not match.")

    model = create_fruit_validator()

    model.load_state_dict(checkpoint["model_state_dict"])
    model = model.to(DEVICE)
    model.eval()

    criterion = nn.CrossEntropyLoss()

    confusion = [
        [0 for _ in CLASSES]
        for _ in CLASSES
    ]

    total_loss = 0.0
    total_images = 0
    correct = 0

    with torch.no_grad():
        for images, labels in test_loader:
            images = images.to(DEVICE)
            labels = labels.to(DEVICE)

            outputs = model(images)
            loss = criterion(outputs, labels)

            predictions = outputs.argmax(dim=1)

            batch_size = labels.size(0)

            total_loss += loss.item() * batch_size
            total_images += batch_size

            correct += (
                predictions == labels
            ).sum().item()

            for actual, predicted in zip(
                labels.cpu().tolist(),
                predictions.cpu().tolist()
            ):
                confusion[actual][predicted] += 1

    accuracy = (correct / total_images) * 100
    average_loss = total_loss / total_images

    print("\nTEST RESULTS")
    print("------------")
    print("Test images:", total_images)
    print(f"Test loss: {average_loss:.6f}")
    print(f"Test accuracy: {accuracy:.2f}%")

    print("\nCONFUSION MATRIX")
    print("----------------")
    print("Rows = Actual, Columns = Predicted")
    print(f"{'':15}", end="")

    for class_name in CLASSES:
        print(f"{class_name:15}", end="")

    print()

    for index, row in enumerate(confusion):
        print(f"{CLASSES[index]:15}", end="")

        for value in row:
            print(f"{value:<15}", end="")

        print()

    print("\nCLASSIFICATION REPORT")
    print("---------------------")

    for index, class_name in enumerate(CLASSES):
        true_positive = confusion[index][index]

        false_positive = sum(
            confusion[row][index]
            for row in range(len(CLASSES))
            if row != index
        )

        false_negative = sum(confusion[index]) - true_positive

        precision = (
            true_positive / (true_positive + false_positive)
            if true_positive + false_positive > 0
            else 0.0
        )

        recall = (
            true_positive / (true_positive + false_negative)
            if true_positive + false_negative > 0
            else 0.0
        )

        f1_score = (
            2 * precision * recall / (precision + recall)
            if precision + recall > 0
            else 0.0
        )

        print(f"\n{class_name}")
        print(f"Precision: {precision * 100:.2f}%")
        print(f"Recall:    {recall * 100:.2f}%")
        print(f"F1-score:  {f1_score * 100:.2f}%")

    print("\nEvaluation completed successfully!")


if __name__ == "__main__":
    main()
