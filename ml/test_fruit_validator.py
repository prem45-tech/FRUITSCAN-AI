
from pathlib import Path
import sys

import torch
import torch.nn.functional as F
from PIL import Image
from torchvision import transforms

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from ml.fruit_validator_model import (
    create_fruit_validator,
    CLASSES,
    IMAGE_SIZE
)

BASE_DIR = Path(__file__).resolve().parent.parent

MODEL_PATH = BASE_DIR / "ml" / "saved_model" / "fruit_validator_v1.pth"

DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")

transform = transforms.Compose([
    transforms.Resize((IMAGE_SIZE, IMAGE_SIZE)),
    transforms.ToTensor(),
    transforms.Normalize(
        mean=[0.485, 0.456, 0.406],
        std=[0.229, 0.224, 0.225]
    )
])

def main():
    image_path = input("Enter the full image path: ").strip().strip('"')

    if not Path(image_path).is_file():
        print("Image file not found.")
        return

    if not MODEL_PATH.is_file():
        print("Fruit Validator checkpoint not found.")
        return

    model = create_fruit_validator()

    checkpoint = torch.load(
        MODEL_PATH,
        map_location=DEVICE,
        weights_only=True
    )

    if checkpoint["class_names"] != CLASSES:
        raise ValueError("Checkpoint class order does not match.")

    model.load_state_dict(checkpoint["model_state_dict"])
    model.to(DEVICE)
    model.eval()

    image = Image.open(image_path).convert("RGB")
    image_tensor = transform(image).unsqueeze(0).to(DEVICE)

    with torch.inference_mode():
        outputs = model(image_tensor)
        probabilities = F.softmax(outputs, dim=1)[0]

    print("\nFruit Validator Results")
    print("-----------------------")

    for class_name, probability in zip(CLASSES, probabilities):
        print(f"{class_name}: {probability.item() * 100:.2f}%")

    predicted_index = probabilities.argmax().item()

    print("\nPredicted class:", CLASSES[predicted_index])
    print("Device:", DEVICE)


if __name__ == "__main__":
    main()

