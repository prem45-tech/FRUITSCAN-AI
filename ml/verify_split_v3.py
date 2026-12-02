
from pathlib import Path
from collections import defaultdict
from PIL import Image
import imagehash

DATASET_DIR = Path("split_dataset_v3")

SPLITS = ["train", "validation", "test"]
CLASSES = ["Fresh", "Mild", "Rotten"]

groups = defaultdict(list)

print("Checking pHash groups across splits...")

for class_name in CLASSES:
    for split in SPLITS:

        folder = DATASET_DIR / split / class_name

        for image_path in folder.iterdir():

            if not image_path.is_file():
                continue

            if image_path.suffix.lower() not in [
                ".png", ".jpg", ".jpeg"
            ]:
                continue

            try:
                with Image.open(image_path) as img:
                    img_hash = str(
                        imagehash.phash(img.convert("RGB"))
                    )

                groups[(class_name, img_hash)].append(
                    (split, image_path)
                )

            except Exception as error:
                print("Could not read:", image_path, error)

cross_split_groups = []

for key, images in groups.items():

    splits_found = set(
        split for split, path in images
    )

    if len(splits_found) > 1:
        cross_split_groups.append((key, images))

print("\nV3 DUPLICATE VERIFICATION")

print("Total pHash groups:", len(groups))
print("Cross-split duplicate groups:", len(cross_split_groups))

for class_name in CLASSES:

    count = sum(
        1 for key, images in cross_split_groups
        if key[0] == class_name
    )

    print(f"{class_name}: {count}")

if len(cross_split_groups) == 0:
    print("\nSUCCESS: No identical pHash groups cross splits.")
else:
    print("\nWARNING: Some pHash groups cross splits.")
