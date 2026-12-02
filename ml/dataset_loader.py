
from pathlib import Path
from torch.utils.data import DataLoader
from torchvision import datasets, transforms

DATASET_DIR = Path("split_dataset_v3")

BATCH_SIZE = 32
IMAGE_SIZE = 224

classes = ["Fresh", "Mild", "Rotten"]

train_transforms = transforms.Compose([
    transforms.RandomHorizontalFlip(),
    transforms.RandomRotation(10),
    transforms.Resize((IMAGE_SIZE, IMAGE_SIZE)),
    transforms.ToTensor(),
    transforms.Normalize(
        mean=[0.485, 0.456, 0.406],
        std=[0.229, 0.224, 0.225]
    )
])

evaluation_transforms = transforms.Compose([
    transforms.Resize((IMAGE_SIZE, IMAGE_SIZE)),
    transforms.ToTensor(),
    transforms.Normalize(
        mean=[0.485, 0.456, 0.406],
        std=[0.229, 0.224, 0.225]
    )
])

train_dataset = datasets.ImageFolder(
    DATASET_DIR / "train",
    transform=train_transforms
)

validation_dataset = datasets.ImageFolder(
    DATASET_DIR / "validation",
    transform=evaluation_transforms
)

test_dataset = datasets.ImageFolder(
    DATASET_DIR / "test",
    transform=evaluation_transforms
)

if train_dataset.classes != classes:
    raise ValueError(f"Unexpected training classes: {train_dataset.classes}")

if validation_dataset.classes != classes:
    raise ValueError("Validation classes do not match training classes.")

if test_dataset.classes != classes:
    raise ValueError("Test classes do not match training classes.")

train_loader = DataLoader(
    train_dataset,
    batch_size=BATCH_SIZE,
    shuffle=True,
    num_workers=0
)

validation_loader = DataLoader(
    validation_dataset,
    batch_size=BATCH_SIZE,
    shuffle=False,
    num_workers=0
)

test_loader = DataLoader(
    test_dataset,
    batch_size=BATCH_SIZE,
    shuffle=False,
    num_workers=0
)

if __name__ == "__main__":
    print("Dataset loaded successfully!")
    print("Classes:", train_dataset.classes)
    print("Training images:", len(train_dataset))
    print("Validation images:", len(validation_dataset))
    print("Testing images:", len(test_dataset))

    images, labels = next(iter(train_loader))

    print("Image batch shape:", images.shape)
    print("Label batch shape:", labels.shape)
