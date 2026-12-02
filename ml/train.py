
import torch
import torch.nn as nn
import torch.optim as optim

from pathlib import Path
from dataset_loader import (
    train_loader,
    validation_loader,
    train_dataset
)
from model import create_model, DEVICE, CLASSES


EPOCHS = 5
LEARNING_RATE = 0.001

MODEL_DIR = Path("ml/saved_model")
MODEL_DIR.mkdir(parents=True, exist_ok=True)

BEST_MODEL_PATH = "ml/saved_model/best_model_v3.pth"


def train_one_epoch(model, criterion, optimizer):
    model.train()
    model.features.eval()

    total_loss = 0.0
    correct = 0
    total = 0

    for images, labels in train_loader:
        images = images.to(DEVICE)
        labels = labels.to(DEVICE)

        optimizer.zero_grad()

        outputs = model(images)
        loss = criterion(outputs, labels)

        loss.backward()
        optimizer.step()

        total_loss += loss.item() * images.size(0)

        predictions = outputs.argmax(dim=1)
        correct += (predictions == labels).sum().item()
        total += labels.size(0)

    average_loss = total_loss / total
    accuracy = 100 * correct / total

    return average_loss, accuracy


def validate_model(model, criterion):
    model.eval()

    total_loss = 0.0
    correct = 0
    total = 0

    with torch.no_grad():
        for images, labels in validation_loader:
            images = images.to(DEVICE)
            labels = labels.to(DEVICE)

            outputs = model(images)
            loss = criterion(outputs, labels)

            total_loss += loss.item() * images.size(0)

            predictions = outputs.argmax(dim=1)
            correct += (predictions == labels).sum().item()
            total += labels.size(0)

    average_loss = total_loss / total
    accuracy = 100 * correct / total

    return average_loss, accuracy


def main():
    print("Starting FRUITSCAN AI training...")
    print("Device:", DEVICE)
    print("GPU:", torch.cuda.get_device_name(0))

    model = create_model()
    model = model.to(DEVICE)

    criterion = nn.CrossEntropyLoss()

    optimizer = optim.Adam(
        model.classifier.parameters(),
        lr=LEARNING_RATE
    )

    best_accuracy = 0.0

    for epoch in range(EPOCHS):
        print(f"\nEpoch {epoch + 1}/{EPOCHS}")

        train_loss, train_accuracy = train_one_epoch(
            model,
            criterion,
            optimizer
        )

        val_loss, val_accuracy = validate_model(
            model,
            criterion
        )

        print(f"Training Loss: {train_loss:.4f}")
        print(f"Training Accuracy: {train_accuracy:.2f}%")
        print(f"Validation Loss: {val_loss:.4f}")
        print(f"Validation Accuracy: {val_accuracy:.2f}%")

        if val_accuracy > best_accuracy:
            best_accuracy = val_accuracy

            torch.save({
                "epoch": epoch + 1,
                "model_state_dict": model.state_dict(),
                "class_names": CLASSES,
                "validation_accuracy": best_accuracy
            }, BEST_MODEL_PATH)

            print("Best model checkpoint saved!")

    print("\nTraining completed!")
    print(f"Best Validation Accuracy: {best_accuracy:.2f}%")
    print(f"Model saved at: {BEST_MODEL_PATH}")


if __name__ == "__main__":
    main()
