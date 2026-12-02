from pathlib import Path
from PIL import Image, ImageDraw
import imagehash
from collections import defaultdict

DATASET_DIR = Path("split_dataset")

hash_groups = defaultdict(list)

for split in ["validation", "test"]:
    folder = DATASET_DIR / split / "Rotten"

    for path in folder.glob("*"):
        if path.suffix.lower() not in [".png", ".jpg", ".jpeg"]:
            continue

        try:
            with Image.open(path) as img:
                h = str(imagehash.phash(img))

            hash_groups[h].append((split, path))

        except Exception:
            continue

groups = []

for h, items in hash_groups.items():
    splits = {split for split, path in items}

    if "validation" in splits and "test" in splits:
        groups.append((h, items))

groups.sort(
    key=lambda group: len([
        item for item in group[1] if item[0] == "validation"
    ]) * len([
        item for item in group[1] if item[0] == "test"
    ]),
    reverse=True
)

selected = groups[:2]

cell_width = 220
cell_height = 230
columns = 4

total_images = sum(len(items) for h, items in selected)
rows = (total_images + columns - 1) // columns

sheet = Image.new(
    "RGB",
    (columns * cell_width, rows * cell_height),
    "white"
)

draw = ImageDraw.Draw(sheet)

index = 0

for group_number, (h, items) in enumerate(selected, 1):

    for split, path in items:

        with Image.open(path) as img:
            img = img.convert("RGB")
            img.thumbnail((180, 175))

        x = (index % columns) * cell_width
        y = (index // columns) * cell_height

        sheet.paste(img, (x + 15, y + 5))

        label = f"Group {group_number}: {split}"
        draw.text((x + 5, y + 185), label, fill="black")
        draw.text((x + 5, y + 202), path.name, fill="black")

        index += 1

output = Path("ml/results/hash_group_comparison.png")
output.parent.mkdir(parents=True, exist_ok=True)
sheet.save(output)

print("Images included:", total_images)
print("Saved:", output)