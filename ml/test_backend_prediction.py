
from PIL import Image

from backend.model_service import (
    predict_image,
    NonFruitImageError
)

image_path = (
    r"D:\FRUITSCAN-AI\fruit_validator_dataset\binary_dataset"
    r"\validation\Non-Fruit\nonfruit_00001_126.ladder.jpg"
)

image = Image.open(image_path).convert("RGB")

try:
    result = predict_image(image)
    print("\nBACKEND PREDICTION:")
    print(result)

except NonFruitImageError as error:
    print("\nIMAGE REJECTED:", error.message)
    print("NON-FRUIT CONFIDENCE:", error.confidence)

except Exception as error:
    print("\nERROR:", repr(error))
