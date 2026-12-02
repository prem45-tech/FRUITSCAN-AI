from pathlib import Path
from collections import defaultdict
from PIL import Image
import imagehash

DATASET_DIR = Path("split_dataset")

hash_groups = defaultdict(
    lambda: {"validation": [], "test": []}
)

for split in ["validation", "test"]:

    folder = DATASET_DIR / split / "Rotten"

    for path in folder.glob("*"):

        if path.suffix.lower() not in [".png", ".jpg", ".jpeg"]:
            continue

        try:
            with Image.open(path) as img:
                h = str(imagehash.phash(img))

            hash_groups[h][split].append(path.name)

        except Exception:
            continue

matching_groups = []

for h, group in hash_groups.items():

    if group["validation"] and group["test"]:
        matching_groups.append((h, group))

matching_groups.sort(
    key=lambda item: len(item[1]["validation"]) *
                    len(item[1]["test"]),
    reverse=True
)

print("Total identical-hash groups:", len(matching_groups))

print("\nTop 10 groups:")

for h, group in matching_groups[:10]:

    print("\nHash:", h)
    print("Validation images:", group["validation"])
    print("Test images:", group["test"])
    print(
        "Cross-split pairs:",
        len(group["validation"]) * len(group["test"])
    )