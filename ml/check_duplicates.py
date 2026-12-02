import hashlib
from pathlib import Path
from collections import defaultdict

DATASET_DIR = Path("split_dataset")

splits = ["train", "validation", "test"]

hash_groups = defaultdict(list)

for split in splits:
    split_path = DATASET_DIR / split

    for image_path in split_path.rglob("*"):
        if not image_path.is_file():
            continue

        if image_path.suffix.lower() not in [".png", ".jpg", ".jpeg"]:
            continue

        with open(image_path, "rb") as file:
            image_hash = hashlib.sha256(file.read()).hexdigest()

        hash_groups[image_hash].append(
            (split, str(image_path))
        )

cross_split_duplicates = []

for image_hash, images in hash_groups.items():
    image_splits = set(split for split, path in images)

    if len(image_splits) > 1:
        cross_split_duplicates.append(images)

print("Cross-split exact duplicate groups:",
      len(cross_split_duplicates))

for group in cross_split_duplicates:
    print("\nDuplicate group:")

    for split, path in group:
        print(split, "->", path)