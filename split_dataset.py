
from pathlib import Path
import shutil
from sklearn.model_selection import train_test_split

SOURCE_DIR = Path("cleaned_dataset")
OUTPUT_DIR = Path("split_dataset")

CLASSES = ["Fresh", "Mild", "Rotten"]
RANDOM_STATE = 42

if not SOURCE_DIR.exists():
    raise FileNotFoundError("cleaned_dataset folder not found!")

if OUTPUT_DIR.exists() and any(OUTPUT_DIR.iterdir()):
    raise FileExistsError(
        "split_dataset already contains files. "
        "Rename or remove it before running again."
    )

image_paths = []
labels = []

for category in CLASSES:
    category_folder = SOURCE_DIR / category

    if not category_folder.exists():
        raise FileNotFoundError(f"Missing folder: {category_folder}")

    images = list(category_folder.glob("*.png"))

    if not images:
        raise ValueError(f"No PNG images found in {category}")

    for image in images:
        image_paths.append(image)
        labels.append(category)

X_train, X_temp, y_train, y_temp = train_test_split(
    image_paths,
    labels,
    test_size=0.30,
    random_state=RANDOM_STATE,
    stratify=labels
)

X_val, X_test, y_val, y_test = train_test_split(
    X_temp,
    y_temp,
    test_size=0.50,
    random_state=RANDOM_STATE,
    stratify=y_temp
)

splits = {
    "train": (X_train, y_train),
    "validation": (X_val, y_val),
    "test": (X_test, y_test)
}

for split_name, (paths, split_labels) in splits.items():
    for image_path, category in zip(paths, split_labels):
        destination_folder = OUTPUT_DIR / split_name / category
        destination_folder.mkdir(parents=True, exist_ok=True)

        shutil.copy2(
            image_path,
            destination_folder / image_path.name
        )

print("\nDataset splitting completed!")

for split_name in splits:
    print(f"\n{split_name.upper()}")

    for category in CLASSES:
        folder = OUTPUT_DIR / split_name / category
        count = len(list(folder.glob("*.png")))
        print(f"{category}: {count}")

print("\nTotal images:", len(image_paths))
