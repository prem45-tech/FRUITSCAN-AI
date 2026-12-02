from pathlib import Path
from collections import defaultdict
from PIL import Image
import hashlib

DATASET_DIR = Path("split_dataset_v2")
SPLITS = ["train", "validation", "test"]

image_groups = defaultdict(list)

for split in SPLITS:
    split_path = DATASET_DIR / split

    for image_path in split_path.rglob("*"):
        if not image_path.is_file():
            continue

        if image_path.suffix.lower() not in [".png", ".jpg", ".jpeg"]:
            continue

        with Image.open(image_path) as img:
            img = img.convert("RGB")

            image_hash = hashlib.sha256(
                str(img.size).encode() + img.tobytes()
            ).hexdigest()

        image_groups[image_hash].append(
            (split, image_path)
        )

duplicate_groups = []

for images in image_groups.values():
    splits_found = set(split for split, path in images)

    if len(splits_found) > 1:
        duplicate_groups.append(images)

print("EXACT PIXEL DUPLICATE CHECK")
print("Cross-split duplicate groups:", len(duplicate_groups))

if len(duplicate_groups) == 0:
    print("SUCCESS: No exact pixel duplicates across splits.")
else:
    print("WARNING: Cross-split duplicates found.")

    for group in duplicate_groups:
        print("\nDuplicate group:")
        for split, path in group:
            print(split, "->", path)