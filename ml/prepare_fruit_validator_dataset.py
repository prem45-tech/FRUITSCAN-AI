
from pathlib import Path
import random
import shutil
from PIL import Image

BASE_DIR = Path(__file__).resolve().parent.parent

FRUIT_SOURCE = BASE_DIR / "fruit_validator_dataset" / "Fruit"
NON_FRUIT_SOURCE = BASE_DIR / "downloads" / "caltech256" / "256_ObjectCategories"
OUTPUT_DIR = BASE_DIR / "fruit_validator_dataset" / "binary_dataset"

TARGET_COUNTS = {
    "train": 3506,
    "validation": 752,
    "test": 752
}

EXCLUDED_CATEGORIES = {
    "021.breadmaker",
    "026.cake",
    "035.cereal-box",
    "078.fried-egg",
    "092.grapes",
    "095.hamburger",
    "108.hot-dog",
    "115.ice-cream-cone",
    "147.mushroom",
    "196.spaghetti",
    "206.sushi",
    "221.tomato",
    "242.watermelon",
    "257.clutter"
}

VALID_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp"}

random_generator = random.Random(42)


def is_valid_image(image_path):
    try:
        with Image.open(image_path) as image:
            image.verify()
        return True
    except Exception:
        return False


def get_valid_images(folder):
    images = []

    for image_path in folder.rglob("*"):
        if (
            image_path.is_file()
            and image_path.suffix.lower() in VALID_EXTENSIONS
            and is_valid_image(image_path)
        ):
            images.append(image_path)

    return images


def main():
    print("Preparing FRUITSCAN AI binary dataset...")
    print()

    if not FRUIT_SOURCE.exists():
        raise FileNotFoundError(f"Fruit source not found: {FRUIT_SOURCE}")

    if not NON_FRUIT_SOURCE.exists():
        raise FileNotFoundError(
            f"Caltech dataset not found: {NON_FRUIT_SOURCE}"
        )

    for split in TARGET_COUNTS:
        for class_name in ("Fruit", "Non-Fruit"):
            destination = OUTPUT_DIR / split / class_name

            if not destination.exists():
                raise FileNotFoundError(
                    f"Required folder is missing: {destination}"
                )

            if any(destination.iterdir()):
                raise RuntimeError(
                    f"Destination is not empty: {destination}\n"
                    "Please do not run this script over an existing dataset."
                )

    print("Checking fruit images...")

    fruit_images = {}

    for split, target_count in TARGET_COUNTS.items():
        split_images = []

        for fruit_class in ("Fresh", "Mild", "Rotten"):
            source_folder = FRUIT_SOURCE / split / fruit_class

            if not source_folder.exists():
                raise FileNotFoundError(
                    f"Fruit class folder not found: {source_folder}"
                )

            split_images.extend(get_valid_images(source_folder))

        if len(split_images) != target_count:
            raise RuntimeError(
                f"{split}: expected {target_count} fruit images, "
                f"but found {len(split_images)} valid images."
            )

        fruit_images[split] = split_images

        print(f"{split}: {len(split_images)} fruit images verified")

    print()
    print("Preparing category-separated non-fruit splits...")

    categories = []

    for category_folder in NON_FRUIT_SOURCE.iterdir():
        if (
            category_folder.is_dir()
            and category_folder.name not in EXCLUDED_CATEGORIES
        ):
            images = [
                image_path
                for image_path in category_folder.iterdir()
                if (
                    image_path.is_file()
                    and image_path.suffix.lower() in VALID_EXTENSIONS
                )
            ]

            if images:
                categories.append((category_folder.name, images))

    random_generator.shuffle(categories)

    train_end = int(len(categories) * 0.70)
    validation_end = int(len(categories) * 0.85)

    category_splits = {
        "train": categories[:train_end],
        "validation": categories[train_end:validation_end],
        "test": categories[validation_end:]
    }

    non_fruit_images = {}

    for split, target_count in TARGET_COUNTS.items():
        candidates = []

        for category_name, images in category_splits[split]:
            valid_images = [
                image_path
                for image_path in images
                if is_valid_image(image_path)
            ]

            candidates.extend(
                (category_name, image_path)
                for image_path in valid_images
            )

        if len(candidates) < target_count:
            raise RuntimeError(
                f"Not enough valid non-fruit images for {split}. "
                f"Required: {target_count}, available: {len(candidates)}"
            )

        selected = random_generator.sample(candidates, target_count)
        non_fruit_images[split] = selected

        print(
            f"{split}: {len(category_splits[split])} categories, "
            f"{len(candidates)} valid images available, "
            f"{len(selected)} selected"
        )

    print()
    print("Copying images...")

    for split in TARGET_COUNTS:
        fruit_destination = OUTPUT_DIR / split / "Fruit"
        non_fruit_destination = OUTPUT_DIR / split / "Non-Fruit"

        for index, source_path in enumerate(fruit_images[split], start=1):
            destination_name = (
                f"fruit_{index:05d}{source_path.suffix.lower()}"
            )

            shutil.copy2(
                source_path,
                fruit_destination / destination_name
            )

        for index, (category_name, source_path) in enumerate(
            non_fruit_images[split], start=1
        ):
            destination_name = (
                f"nonfruit_{index:05d}_{category_name}"
                f"{source_path.suffix.lower()}"
            )

            shutil.copy2(
                source_path,
                non_fruit_destination / destination_name
            )

        print(f"{split} images copied successfully.")

    print()
    print("FINAL DATASET SUMMARY")
    print("---------------------")

    total_images = 0

    for split, target_count in TARGET_COUNTS.items():
        fruit_count = len(list((OUTPUT_DIR / split / "Fruit").iterdir()))
        non_fruit_count = len(
            list((OUTPUT_DIR / split / "Non-Fruit").iterdir())
        )

        total = fruit_count + non_fruit_count
        total_images += total

        print(
            f"{split}: Fruit={fruit_count}, "
            f"Non-Fruit={non_fruit_count}, Total={total}"
        )

    print()
    print("Total images:", total_images)
    print("Dataset preparation completed successfully!")


if __name__ == "__main__":
    main()
