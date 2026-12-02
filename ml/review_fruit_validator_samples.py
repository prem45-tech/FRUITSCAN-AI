
from pathlib import Path
import random
from PIL import Image, ImageDraw, ImageFont

BASE_DIR = Path(__file__).resolve().parent.parent
DATASET_DIR = BASE_DIR / "fruit_validator_dataset" / "binary_dataset"
OUTPUT_DIR = BASE_DIR / "ml" / "results"

SPLITS = ["train", "validation", "test"]
SAMPLE_SIZE = 24
COLUMNS = 4
CELL_WIDTH = 220
CELL_HEIGHT = 190

random_generator = random.Random(42)


def create_contact_sheet(split):
    source = DATASET_DIR / split / "Non-Fruit"

    images = list(source.glob("*"))

    if not images:
        print(f"No images found in {split}")
        return

    selected = random_generator.sample(
        images,
        min(SAMPLE_SIZE, len(images))
    )

    rows = (len(selected) + COLUMNS - 1) // COLUMNS

    sheet = Image.new(
        "RGB",
        (COLUMNS * CELL_WIDTH, rows * CELL_HEIGHT),
        "white"
    )

    draw = ImageDraw.Draw(sheet)

    for index, image_path in enumerate(selected):
        x = (index % COLUMNS) * CELL_WIDTH
        y = (index // COLUMNS) * CELL_HEIGHT

        try:
            with Image.open(image_path) as image:
                image = image.convert("RGB")
                image.thumbnail((CELL_WIDTH - 20, 145))

                image_x = x + (CELL_WIDTH - image.width) // 2
                image_y = y + 5

                sheet.paste(image, (image_x, image_y))

            category = image_path.stem.split("_", 2)[-1]

            draw.text(
                (x + 8, y + 155),
                category[:30],
                fill="black"
            )

        except Exception:
            draw.text(
                (x + 8, y + 20),
                "Unable to display image",
                fill="red"
            )

    output_path = OUTPUT_DIR / f"fruit_validator_review_{split}.jpg"

    sheet.save(output_path, quality=90)

    print(f"{split}: {output_path}")


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    for split in SPLITS:
        create_contact_sheet(split)

    print("\nReview sheets created successfully!")


if __name__ == "__main__":
    main()
