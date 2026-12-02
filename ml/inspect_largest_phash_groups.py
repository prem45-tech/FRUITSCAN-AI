
from pathlib import Path
from PIL import Image, ImageDraw
import csv
import math

CSV_FILE = Path("ml/results/phash_groups_v2.csv")
OUTPUT_DIR = Path("ml/results/largest_phash_groups")

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

CLASSES = ["Fresh", "Mild", "Rotten"]
MAX_IMAGES = 30
THUMB_SIZE = (150, 150)

groups = {}

with open(CSV_FILE, newline="", encoding="utf-8") as file:
    reader = csv.DictReader(file)

    for row in reader:
        key = (row["Class"], row["Group ID"])
        groups.setdefault(key, []).append(row)

for class_name in CLASSES:

    class_groups = [
        (key, images)
        for key, images in groups.items()
        if key[0] == class_name
    ]

    if not class_groups:
        print("No groups found for:", class_name)
        continue

    largest_key, largest_images = max(
        class_groups,
        key=lambda item: len(item[1])
    )

    selected_images = largest_images[:MAX_IMAGES]

    columns = 5
    rows = math.ceil(len(selected_images) / columns)

    cell_width = 190
    cell_height = 190

    sheet = Image.new(
        "RGB",
        (columns * cell_width, rows * cell_height),
        "white"
    )

    draw = ImageDraw.Draw(sheet)

    for index, item in enumerate(selected_images):

        image_path = Path(item["Image Path"])

        try:
            with Image.open(image_path) as img:
                img = img.convert("RGB")
                img.thumbnail(THUMB_SIZE)

            x = (index % columns) * cell_width
            y = (index // columns) * cell_height

            sheet.paste(img, (x, y + 5))

            draw.text(
                (x + 5, y + 160),
                f'{item["Split"]} | {image_path.name}',
                fill="black"
            )

        except Exception as error:
            print("Could not open:", image_path, error)

    output_file = OUTPUT_DIR / f"{class_name}_largest_group.png"

    sheet.save(output_file)

    print(f"\n{class_name}")
    print("Group ID:", largest_key[1])
    print("Total images in group:", len(largest_images))
    print("Images displayed:", len(selected_images))
    print("Contact sheet:", output_file)

print("\nContact sheets generated successfully!")
