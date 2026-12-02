
from pathlib import Path
from collections import defaultdict
from PIL import Image
import imagehash
import shutil
import random

SOURCE_DIR = Path("deduplicated_dataset")
OUTPUT_DIR = Path("split_dataset_v3")

CLASSES = ["Fresh", "Mild", "Rotten"]
SPLITS = ["train", "validation", "test"]

RATIOS = {
    "train": 0.70,
    "validation": 0.15,
    "test": 0.15
}

random.seed(42)

if OUTPUT_DIR.exists():
    raise FileExistsError(
        f"{OUTPUT_DIR} already exists. "
        "Choose a new output folder rather than overwriting it."
    )

for class_name in CLASSES:

    source_folder = SOURCE_DIR / class_name

    groups = defaultdict(list)

    print(f"\nProcessing {class_name}...")

    for image_path in source_folder.iterdir():

        if not image_path.is_file():
            continue

        if image_path.suffix.lower() not in [".png", ".jpg", ".jpeg"]:
            continue

        try:
            with Image.open(image_path) as img:
                img_hash = str(
                    imagehash.phash(img.convert("RGB"))
                )

            groups[img_hash].append(image_path)

        except Exception as error:
            print("Could not read:", image_path, error)

    group_items = list(groups.items())

    random.shuffle(group_items)
    group_items.sort(
        key=lambda item: len(item[1]),
        reverse=True
    )

    total_images = sum(
        len(images) for _, images in group_items
    )

    targets = {
        split: total_images * RATIOS[split]
        for split in SPLITS
    }

    assigned = {
        split: []
        for split in SPLITS
    }

    current_counts = {
        split: 0
        for split in SPLITS
    }

    for img_hash, images in group_items:

        group_size = len(images)

        best_split = None
        best_score = float("inf")

        for split in SPLITS:

            score = 0

            for candidate in SPLITS:

                proposed_count = current_counts[candidate]

                if candidate == split:
                    proposed_count += group_size

                difference = proposed_count - targets[candidate]

                score += (
                    difference ** 2
                    / max(targets[candidate], 1)
                )

            if score < best_score:
                best_score = score
                best_split = split

        assigned[best_split].append(images)

        current_counts[best_split] += group_size

    for split in SPLITS:

        destination = (
            OUTPUT_DIR / split / class_name
        )

        destination.mkdir(
            parents=True,
            exist_ok=True
        )

        for group in assigned[split]:

            for image_path in group:

                shutil.copy2(
                    image_path,
                    destination / image_path.name
                )

        print(
            f"{split}: {current_counts[split]} images, "
            f"{len(assigned[split])} groups"
        )

    print("Total images:", total_images)
    print("Total pHash groups:", len(group_items))

print("\nGroup-aware dataset created successfully!")
