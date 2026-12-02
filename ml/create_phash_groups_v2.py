
from pathlib import Path
from collections import defaultdict, Counter
from PIL import Image
import imagehash
import csv

DATASET_DIR = Path("split_dataset_v2")
OUTPUT_FILE = Path("ml/results/phash_groups_v2.csv")

CLASSES = ["Fresh", "Mild", "Rotten"]
SPLITS = ["train", "validation", "test"]

OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

groups = defaultdict(list)

print("Calculating image hashes...")

for class_name in CLASSES:
    for split in SPLITS:
        folder = DATASET_DIR / split / class_name

        for image_path in folder.iterdir():
            if not image_path.is_file():
                continue

            if image_path.suffix.lower() not in [".png", ".jpg", ".jpeg"]:
                continue

            try:
                with Image.open(image_path) as img:
                    img_hash = str(imagehash.phash(img.convert("RGB")))

                group_key = (class_name, img_hash)

                groups[group_key].append({
                    "split": split,
                    "path": str(image_path)
                })

            except Exception as error:
                print("Could not read:", image_path, error)

duplicate_groups = {
    key: images
    for key, images in groups.items()
    if len(images) > 1
}

cross_split_groups = {
    key: images
    for key, images in duplicate_groups.items()
    if len(set(item["split"] for item in images)) > 1
}

print("\nPHASH GROUP REPORT")

print("Total unique pHash groups:", len(groups))
print("Groups with repeated pHash:", len(duplicate_groups))
print("Groups crossing splits:", len(cross_split_groups))

for class_name in CLASSES:
    class_groups = {
        key: images
        for key, images in cross_split_groups.items()
        if key[0] == class_name
    }

    class_images = sum(len(images) for images in class_groups.values())

    print(f"\n{class_name}")
    print("Cross-split groups:", len(class_groups))
    print("Images in those groups:", class_images)

group_size_counts = Counter(
    len(images) for images in cross_split_groups.values()
)

print("\nCROSS-SPLIT GROUP SIZES")

for size in sorted(group_size_counts):
    print(f"{size} images: {group_size_counts[size]} groups")

with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as file:
    writer = csv.writer(file)

    writer.writerow([
        "Group ID",
        "Class",
        "pHash",
        "Group Size",
        "Split",
        "Cross Split",
        "Image Path"
    ])

    for group_number, (key, images) in enumerate(
        sorted(cross_split_groups.items()),
        start=1
    ):
        class_name, img_hash = key
        group_size = len(images)

        for item in images:
            writer.writerow([
                f"G{group_number:04d}",
                class_name,
                img_hash,
                group_size,
                item["split"],
                "Yes",
                item["path"]
            ])

print("\nReport saved to:", OUTPUT_FILE)
print("Grouping completed successfully!")
