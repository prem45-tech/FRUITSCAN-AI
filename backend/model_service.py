
from pathlib import Path

import torch
import torch.nn.functional as F
from torchvision import transforms

from ml.model import create_model, CLASSES as FRESHNESS_CLASSES
from ml.fruit_validator_model import (
    create_fruit_validator,
    CLASSES as VALIDATOR_CLASSES
)


BASE_DIR = Path(__file__).resolve().parent.parent

FRESHNESS_MODEL_PATH = (
    BASE_DIR / "ml" / "saved_model" / "best_model_v3.pth"
)

FRUIT_VALIDATOR_PATH = (
    BASE_DIR / "ml" / "saved_model" / "fruit_validator_v1.pth"
)

DEVICE = torch.device(
    "cuda" if torch.cuda.is_available() else "cpu"
)

IMAGE_SIZE = 224

transform = transforms.Compose([
    transforms.Resize((IMAGE_SIZE, IMAGE_SIZE)),
    transforms.ToTensor(),
    transforms.Normalize(
        mean=[0.485, 0.456, 0.406],
        std=[0.229, 0.224, 0.225]
    )
])


class NonFruitImageError(Exception):
    def __init__(self, confidence):
        self.confidence = confidence
        self.message = "The uploaded image does not appear to contain a fruit."

        super().__init__(self.message)


def load_freshness_model():
    if not FRESHNESS_MODEL_PATH.exists():
        raise FileNotFoundError(
            f"Freshness model checkpoint not found: "
            f"{FRESHNESS_MODEL_PATH}"
        )

    model = create_model()

    checkpoint = torch.load(
        FRESHNESS_MODEL_PATH,
        map_location=DEVICE,
        weights_only=True
    )

    model.load_state_dict(
        checkpoint["model_state_dict"]
    )

    if checkpoint["class_names"] != FRESHNESS_CLASSES:
        raise ValueError(
            "Freshness model checkpoint classes do not match."
        )

    model = model.to(DEVICE)
    model.eval()

    print("Freshness model loaded successfully!")
    print("Freshness classes:", FRESHNESS_CLASSES)

    return model


def load_fruit_validator():
    if not FRUIT_VALIDATOR_PATH.exists():
        raise FileNotFoundError(
            f"Fruit Validator checkpoint not found: "
            f"{FRUIT_VALIDATOR_PATH}"
        )

    model = create_fruit_validator()

    checkpoint = torch.load(
        FRUIT_VALIDATOR_PATH,
        map_location=DEVICE,
        weights_only=True
    )

    model.load_state_dict(
        checkpoint["model_state_dict"]
    )

    if checkpoint["class_names"] != VALIDATOR_CLASSES:
        raise ValueError(
            "Fruit Validator checkpoint classes do not match."
        )

    model = model.to(DEVICE)
    model.eval()

    print("Fruit Validator loaded successfully!")
    print("Validator classes:", VALIDATOR_CLASSES)

    return model


fruit_validator = load_fruit_validator()
freshness_model = load_freshness_model()

print("FRUITSCAN AI models are ready!")
print("Device:", DEVICE)


def predict_image(image):
    image = image.convert("RGB")

    image_tensor = transform(image).unsqueeze(0)
    image_tensor = image_tensor.to(DEVICE)

    with torch.inference_mode():

        validator_outputs = fruit_validator(image_tensor)

        validator_probabilities = F.softmax(
            validator_outputs,
            dim=1
        )

        validator_confidence, validator_index = torch.max(
            validator_probabilities,
            dim=1
        )

        validator_class = VALIDATOR_CLASSES[
            validator_index.item()
        ]

        validator_confidence_percentage = round(
            validator_confidence.item() * 100,
            2
        )

        if validator_class == "Non-Fruit":
            raise NonFruitImageError(
                validator_confidence_percentage
            )

        freshness_outputs = freshness_model(image_tensor)

        freshness_probabilities = F.softmax(
            freshness_outputs,
            dim=1
        )

        confidence, predicted_index = torch.max(
            freshness_probabilities,
            dim=1
        )

    predicted_class = FRESHNESS_CLASSES[
        predicted_index.item()
    ]

    confidence_percentage = round(
        confidence.item() * 100,
        2
    )

    return {
        "prediction": predicted_class,
        "confidence": confidence_percentage,
        "probabilities": {
            class_name: round(probability.item() * 100, 2)
            for class_name, probability in zip(
                FRESHNESS_CLASSES,
                freshness_probabilities[0]
            )
        },
        "is_fruit": True,
        "fruit_confidence": validator_confidence_percentage
    }
