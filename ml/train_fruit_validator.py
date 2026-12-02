
from pathlib import Path
import copy
import time

import torch
import torch.nn as nn
import torch.optim as optim

from torch.utils.data import DataLoader
from torchvision import datasets, transforms

from fruit_validator_model import (
    create_fruit_validator,
    CLASSES,
    IMAGE_SIZE,
    DEVICE
)


BASE_DIR = Path(__file__).resolve().parent.parent

DATASET_DIR = BASE_DIR / "fruit_validator_dataset" / "binary_dataset"
MODEL_DIR = BASE_DIR / "ml" / "saved_model"

MODEL_PATH = MODEL_DIR / "fruit_validator_v1.pth"

EPOCHS = 10
BATCH_SIZE = 32
LEARNING_RATE = 0.0005

NUM_WORKERS = 0


train_transform = transforms.Compose([
    transforms.Resize((IMAGE_SIZE, IMAGE_SIZE)),
    transforms.RandomHorizontalFlip(p=0.5),
    transforms.RandomRotation(degrees=10),
    transforms.ColorJitter(
        brightness=0.15,
        contrast=0.15,
        saturation=0.10
    ),
    transforms.ToTensor(),
    transforms.Normalize(
        mean=[0.485, 0.456, 0.406],
        std=[0.229, 0.224, 0.225]
    )
])


evaluation_transform = transforms.Compose([
    transforms.Resize((IMAGE_SIZE, IMAGE_SIZE)),
    transforms.ToTensor(),
    transforms.Normalize(
        mean=[0.485, 0.456, 0.406],
        std=[0.229, 0.224, 0.225]
    )
])


def create_loaders():
    train_dataset = datasets.ImageFolder(
        DATASET_DIR / "train",
        transform=train_transform
    )

    validation_dataset = datasets.ImageFolder(
        DATASET_DIR / "validation",
        transform=evaluation_transform
    )

    if train_dataset.classes != CLASSES:
        raise ValueError(
            f"Training classes do not match: {train_dataset.classes}"
        )

    if validation_dataset.classes != CLASSES:
        raise ValueError(
            f"Validation classes do not match: "
            f"{validation_dataset.classes}"
        )

    train_loader = DataLoader(
        train_dataset,
        batch_size=BATCH_SIZE,
        shuffle=True,
        num_workers=NUM_WORKERS,
        pin_memory=DEVICE.type == "cuda"
    )

    validation_loader = DataLoader(
        validation_dataset,
        batch_size=BATCH_SIZE,
        shuffle=False,
        num_workers=NUM_WORKERS,
        pin_memory=DEVICE.type == "cuda"
    )

    print("Dataset loaded successfully!")
    print("Classes:", train_dataset.classes)
    print("Training images:", len(train_dataset))
    print("Validation images:", len(validation_dataset))

    return train_loader, validation_loader


def run_epoch(model, loader, criterion, optimizer=None):
    training = optimizer is not None

    if training:
        model.train()
    else:
        model.eval()

    total_loss = 0.0
    correct_predictions = 0
    total_images = 0

    for images, labels in loader:
        images = images.to(DEVICE)
        labels = labels.to(DEVICE)

        if training:
            optimizer.zero_grad(set_to_none=True)

        with torch.set_grad_enabled(training):
            outputs = model(images)

            loss = criterion(outputs, labels)

            if training:
                loss.backward()
                optimizer.step()

        predictions = outputs.argmax(dim=1)

        batch_size = labels.size(0)

        total_loss += loss.item() * batch_size
        correct_predictions += (
            predictions == labels
        ).sum().item()

        total_images += batch_size

    average_loss = total_loss / total_images

    accuracy = (
        correct_predictions / total_images
    ) * 100

    return average_loss, accuracy


def main():
    MODEL_DIR.mkdir(parents=True, exist_ok=True)

    if MODEL_PATH.exists():
        raise FileExistsError(
            f"Model already exists: {MODEL_PATH}\n"
            "Rename or back up the existing file before training again."
        )

    print("FRUITSCAN AI - Fruit Validator Training")
    print("---------------------------------------")
    print("Device:", DEVICE)

    if torch.cuda.is_available():
        print("GPU:", torch.cuda.get_device_name(0))

    print("Epochs:", EPOCHS)
    print("Batch size:", BATCH_SIZE)
    print("Learning rate:", LEARNING_RATE)
    print()

    train_loader, validation_loader = create_loaders()

    model = create_fruit_validator().to(DEVICE)

    criterion = nn.CrossEntropyLoss()

    optimizer = optim.AdamW(
        filter(
            lambda parameter: parameter.requires_grad,
            model.parameters()
        ),
        lr=LEARNING_RATE,
        weight_decay=0.0001
    )

    scheduler = optim.lr_scheduler.ReduceLROnPlateau(
        optimizer,
        mode="min",
        factor=0.5,
        patience=2
    )

    best_accuracy = 0.0
    best_loss = float("inf")
    best_state = None

    for epoch in range(EPOCHS):
        start_time = time.time()

        train_loss, train_accuracy = run_epoch(
            model,
            train_loader,
            criterion,
            optimizer
        )

        validation_loss, validation_accuracy = run_epoch(
            model,
            validation_loader,
            criterion
        )

        scheduler.step(validation_loss)

        elapsed_time = time.time() - start_time

        print(f"\nEpoch {epoch + 1}/{EPOCHS}")
        print(
            f"Training   - Loss: {train_loss:.4f} | "
            f"Accuracy: {train_accuracy:.2f}%"
        )
        print(
            f"Validation - Loss: {validation_loss:.4f} | "
            f"Accuracy: {validation_accuracy:.2f}%"
        )
        print(
            f"Learning rate: {optimizer.param_groups[0]['lr']:.7f}"
        )
        print(f"Time: {elapsed_time:.1f} seconds")

        if (
            validation_accuracy > best_accuracy
            or (
                validation_accuracy == best_accuracy
                and validation_loss < best_loss
            )
        ):
            best_accuracy = validation_accuracy
            best_loss = validation_loss
            best_state = copy.deepcopy(model.state_dict())

            torch.save(
                {
                    "model_state_dict": best_state,
                    "class_names": CLASSES,
                    "image_size": IMAGE_SIZE,
                    "validation_accuracy": best_accuracy,
                    "validation_loss": best_loss
                },
                MODEL_PATH
            )

            print("Best model checkpoint saved!")

    print("\nTRAINING COMPLETED")
    print("------------------")
    print(f"Best validation accuracy: {best_accuracy:.2f}%")
    print(f"Best validation loss: {best_loss:.4f}")
    print("Saved model:", MODEL_PATH)


if __name__ == "__main__":
    main()
