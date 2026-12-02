from pathlib import Path
from collections import defaultdict
from PIL import Image
import hashlib
import shutil

SOURCE_DIR = Path("cleaned_dataset")
OUTPUT_DIR = Path("deduplicated_dataset")

classes = ["Fresh", "Mild", "Rotten"]

OUTPUT_DIR.mkdir(exist_ok=True)

for class_name in classes:
    source_folder = SOURCE_DIR / class_name
    output_folder = OUTPUT_DIR / class_name

    output_folder.mkdir(exist_ok=True)

    image_groups = defaultdict(list)

    for image_path in source_folder.iterdir():
        if not image_path.is_file():
            continue

        if image_path.suffix.lower() not in [".png", ".jpg", ".jpeg"]:
            continue

        with Image.open(image_path) as img:
            img = img.convert("RGB")

            image_hash = hashlib.sha256(
                str(img.size).encode() + img.tobytes()
            ).hexdigest()

        image_groups[image_hash].append(image_path)

    kept = 0
    removed = 0

    for images in image_groups.values():
        selected_image = images[0]

        shutil.copy2(
            selected_image,
            output_folder / selected_image.name
        )

        kept += 1
        removed += len(images) - 1

    print(f"\n{class_name}")
    print("Images kept:", kept)
    print("Duplicates skipped:", removed)

print("\nDeduplicated dataset created successfully!")