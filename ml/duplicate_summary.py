from pathlib import Path
from collections import defaultdict, Counter
from PIL import Image
import hashlib

DATASET_DIR = Path("split_dataset")

groups = defaultdict(list)

for split in ["train", "validation", "test"]:
    for class_name in ["Fresh", "Mild", "Rotten"]:

        folder = DATASET_DIR / split / class_name

        for path in folder.glob("*"):
            if path.suffix.lower() not in [".png", ".jpg", ".jpeg"]:
                continue

            with Image.open(path) as img:
                img = img.convert("RGB")
                image_hash = hashlib.sha256(
                    str(img.size).encode() + img.tobytes()
                ).hexdigest()

            groups[(class_name, image_hash)].append(
                (split, path.name)
            )

summary = Counter()

for (class_name, image_hash), images in groups.items():
    splits = set(split for split, name in images)

    if len(splits) > 1:
        summary[class_name] += 1

print("Cross-split duplicate groups by class:")

for class_name in ["Fresh", "Mild", "Rotten"]:
    print(f"{class_name}: {summary[class_name]}")

print("Total:", sum(summary.values()))