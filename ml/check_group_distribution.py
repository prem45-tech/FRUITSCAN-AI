
from pathlib import Path
import csv

CSV_FILE = Path("ml/results/phash_groups_v2.csv")

groups = {}

with open(CSV_FILE, newline="", encoding="utf-8") as file:
    reader = csv.DictReader(file)

    for row in reader:
        key = (row["Class"], row["Group ID"])
        groups.setdefault(key, []).append(row)

for class_name in ["Fresh", "Mild", "Rotten"]:

    class_groups = [
        (key, images)
        for key, images in groups.items()
        if key[0] == class_name
    ]

    largest_key, largest_images = max(
        class_groups,
        key=lambda item: len(item[1])
    )

    print("\n" + "=" * 40)
    print(class_name, "-", largest_key[1])
    print("Total images:", len(largest_images))

    for split in ["train", "validation", "test"]:
        split_images = [
            item for item in largest_images
            if item["Split"] == split
        ]

        print(f"\n{split}: {len(split_images)} images")

        for item in split_images[:5]:
            print(" ", Path(item["Image Path"]).name)
