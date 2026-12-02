from pathlib import Path
from sklearn.model_selection import train_test_split
import shutil

SOURCE_DIR = Path("deduplicated_dataset")
OUTPUT_DIR = Path("split_dataset_v2")

CLASSES = ["Fresh", "Mild", "Rotten"]

for class_name in CLASSES:
    image_paths = list((SOURCE_DIR / class_name).glob("*"))

    train_images, temp_images = train_test_split(
        image_paths,
        test_size=0.30,
        random_state=42
    )

    validation_images, test_images = train_test_split(
        temp_images,
        test_size=0.50,
        random_state=42
    )

    splits = {
        "train": train_images,
        "validation": validation_images,
        "test": test_images
    }

    for split_name, images in splits.items():
        destination = OUTPUT_DIR / split_name / class_name
        destination.mkdir(parents=True, exist_ok=True)

        for image_path in images:
            shutil.copy2(
                image_path,
                destination / image_path.name
            )

        print(
            f"{class_name} - {split_name}: {len(images)} images"
        )

print("\nNew dataset split created successfully!")