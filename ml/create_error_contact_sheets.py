from pathlib import Path
from PIL import Image, ImageDraw

ERRORS_DIR = Path("ml/results/misclassified_v3")
OUTPUT_DIR = Path("ml/results/error_contact_sheets")

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

ERROR_GROUPS = [
    ("Fresh", "Mild"),
    ("Mild", "Fresh"),
    ("Mild", "Rotten")
]

COLUMNS = 4
CELL_WIDTH = 220
CELL_HEIGHT = 250


def create_contact_sheet(actual, predicted):
    pattern = f"*_{actual}_predicted_{predicted}_*"
    image_paths = sorted(ERRORS_DIR.glob(pattern))

    if not image_paths:
        print(f"No images found: {actual} -> {predicted}")
        return

    rows = (len(image_paths) + COLUMNS - 1) // COLUMNS

    sheet = Image.new(
        "RGB",
        (COLUMNS * CELL_WIDTH, rows * CELL_HEIGHT),
        "white"
    )

    draw = ImageDraw.Draw(sheet)

    for index, image_path in enumerate(image_paths):
        image = Image.open(image_path).convert("RGB")
        image.thumbnail((200, 200))

        x = (index % COLUMNS) * CELL_WIDTH
        y = (index // COLUMNS) * CELL_HEIGHT

        image_x = x + (CELL_WIDTH - image.width) // 2

        sheet.paste(image, (image_x, y + 5))

        draw.text(
            (x + 5, y + 210),
            image_path.name[:32],
            fill="black"
        )

    output_path = OUTPUT_DIR / f"{actual}_to_{predicted}.jpg"
    sheet.save(output_path, quality=95)

    print(f"Saved: {output_path}")
    print(f"Images: {len(image_paths)}")


for actual, predicted in ERROR_GROUPS:
    create_contact_sheet(actual, predicted)