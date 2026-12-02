from pathlib import Path
from collections import defaultdict
from PIL import Image
import hashlib

DATASET_DIR = Path("cleaned_dataset")
image_groups = defaultdict(list)

for class_folder in DATASET_DIR.iterdir():
    if not class_folder.is_dir():
        continue

    class_name = class_folder.name

    for image_path in class_folder.iterdir():
        if not image_path.is_file():
            continue

        if image_path.suffix.lower() not in [".png", ".jpg", ".jpeg"]:
            continue

        try:
            with Image.open(image_path) as img:
                img = img.convert("RGB")
                image_hash = hashlib.sha256(
                    str(img.size).encode() + img.tobytes()
                ).hexdigest()

            image_groups[image_hash].append(
                (class_name, image_path)
            )

        except Exception as error:
            print("Error:", image_path, error)

print("\nSOURCE DATASET DUPLICATE REPORT")

total_duplicate_groups = 0
total_extra_images = 0

for class_name in ["Fresh", "Mild", "Rotten"]:
    groups = [
        images for images in image_groups.values()
        if len(images) > 1
        and all(item[0] == class_name for item in images)
    ]

    extra_images = sum(len(group) - 1 for group in groups)

    total_duplicate_groups += len(groups)
    total_extra_images += extra_images

    print(f"\n{class_name}")
    print("Duplicate groups:", len(groups))
    print("Extra duplicate images:", extra_images)

cross_class = [
    images for images in image_groups.values()
    if len(set(item[0] for item in images)) > 1
]

print("\nCROSS-CLASS DUPLICATE GROUPS:", len(cross_class))
print("\nTOTAL DUPLICATE GROUPS:", total_duplicate_groups)
print("TOTAL EXTRA IMAGES:", total_extra_images)