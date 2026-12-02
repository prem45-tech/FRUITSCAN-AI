
from pathlib import Path
from PIL import Image, ImageDraw
import csv
import math

CSV_FILE = Path("ml/results/near_duplicate_candidates_v2.csv")
OUTPUT_FILE = Path("ml/results/phash_distance_0_sample.png")

MAX_PAIRS = 20
THUMBNAIL_SIZE = (180, 180)

selected_pairs = []

with open(CSV_FILE, newline="", encoding="utf-8") as file:
    reader = csv.DictReader(file)

    for row in reader:
        if int(row["pHash Distance"]) == 0:
            selected_pairs.append(row)

        if len(selected_pairs) >= MAX_PAIRS:
            break

if not selected_pairs:
    print("No distance-0 matches found.")
    raise SystemExit

cell_width = 400
cell_height = 230

columns = 2
rows = math.ceil(len(selected_pairs) / columns)

sheet = Image.new(
    "RGB",
    (columns * cell_width, rows * cell_height),
    "white"
)

draw = ImageDraw.Draw(sheet)

for index, pair in enumerate(selected_pairs):
    image_a = Image.open(pair["Image A"]).convert("RGB")
    image_b = Image.open(pair["Image B"]).convert("RGB")

    image_a.thumbnail(THUMBNAIL_SIZE)
    image_b.thumbnail(THUMBNAIL_SIZE)

    x = (index % columns) * cell_width
    y = (index // columns) * cell_height

    sheet.paste(image_a, (x, y + 35))
    sheet.paste(image_b, (x + 200, y + 35))

    draw.text(
        (x + 5, y + 5),
        f'{pair["Class"]} | {pair["Split A"]} vs {pair["Split B"]}',
        fill="black"
    )

    draw.text(
        (x + 5, y + 215),
        f'Pair {index + 1}',
        fill="black"
    )

sheet.save(OUTPUT_FILE)

print("Contact sheet saved:", OUTPUT_FILE)
print("Pairs displayed:", len(selected_pairs))
