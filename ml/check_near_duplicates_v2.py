
from pathlib import Path
from collections import defaultdict, Counter
from PIL import Image
import imagehash
import csv

DATASET_DIR = Path("split_dataset_v2")
OUTPUT_FILE = Path("ml/results/near_duplicate_candidates_v2.csv")

CLASSES = ["Fresh", "Mild", "Rotten"]
SPLITS = ["train", "validation", "test"]
THRESHOLD = 2

OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

hashes = defaultdict(list)

print("Calculating perceptual hashes...")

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
                    img_hash = imagehash.phash(img.convert("RGB"))

                hashes[class_name].append(
                    (split, str(image_path), img_hash)
                )

            except Exception as error:
                print("Could not read:", image_path, error)

print("\nComparing images across splits...")

candidates = []

for class_name, images in hashes.items():
    for i in range(len(images)):
        split_a, path_a, hash_a = images[i]

        for j in range(i + 1, len(images)):
            split_b, path_b, hash_b = images[j]

            if split_a == split_b:
                continue

            distance = hash_a - hash_b

            if distance <= THRESHOLD:
                candidates.append([
                    class_name,
                    split_a,
                    path_a,
                    split_b,
                    path_b,
                    distance
                ])

distance_counts = Counter(row[5] for row in candidates)

print("\nMATCHES BY PHASH DISTANCE")

for distance in sorted(distance_counts):
    print(f"Distance {distance}: {distance_counts[distance]} pairs")

with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as file:
    writer = csv.writer(file)

    writer.writerow([
        "Class",
        "Split A",
        "Image A",
        "Split B",
        "Image B",
        "pHash Distance"
    ])

    writer.writerows(candidates)

print("\nNEAR-DUPLICATE SCREENING RESULTS")

for class_name in CLASSES:
    count = sum(1 for row in candidates if row[0] == class_name)
    print(f"{class_name}: {count} matching pairs")

print("\nTotal matching pairs:", len(candidates))
print("Threshold:", THRESHOLD)
print("Report saved to:", OUTPUT_FILE)
