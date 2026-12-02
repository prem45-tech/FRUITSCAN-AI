from pathlib import Path
from collections import defaultdict
from PIL import Image
import hashlib

DATASET_DIR = Path("split_dataset")
SPLITS = ["train", "validation", "test"]

image_groups = defaultdict(list)

for split in SPLITS:
    folder = DATASET_DIR / split

    for path in folder.rglob("*"):

        if path.suffix.lower() not in [".png", ".jpg", ".jpeg"]:
            continue

        try:
            with Image.open(path) as img:
                img = img.convert("RGB")
                image_data = img.tobytes()

                image_hash = hashlib.sha256(
                    str(img.size).encode() + image_data
                ).hexdigest()

            image_groups[image_hash].append((split, path))

        except Exception as error:
            print("Error:", path, error)

duplicate_groups = []

for image_hash, images in image_groups.items():
    splits = set(split for split, path in images)

    if len(splits) > 1:
        duplicate_groups.append(images)

print("Cross-split exact pixel duplicate groups:",
      len(duplicate_groups))

for group in duplicate_groups:
    print("\nDuplicate group:")

    for split, path in group:
        print(split, "->", path)