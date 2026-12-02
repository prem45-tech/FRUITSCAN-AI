
import torch
import torch.nn as nn
from torchvision import models

CLASSES = ["Fruit", "Non-Fruit"]

IMAGE_SIZE = 224

DEVICE = torch.device(
    "cuda" if torch.cuda.is_available() else "cpu"
)


def create_fruit_validator():
    weights = models.MobileNet_V2_Weights.DEFAULT

    model = models.mobilenet_v2(weights=weights)

    for parameter in model.features.parameters():
        parameter.requires_grad = False

    for block in model.features[-3:]:
        for parameter in block.parameters():
            parameter.requires_grad = True

    input_features = model.classifier[1].in_features

    model.classifier[1] = nn.Sequential(
        nn.Dropout(p=0.3),
        nn.Linear(input_features, len(CLASSES))
    )

    return model


if __name__ == "__main__":
    model = create_fruit_validator()
    model = model.to(DEVICE)

    sample_input = torch.randn(2, 3, IMAGE_SIZE, IMAGE_SIZE).to(DEVICE)

    with torch.no_grad():
        output = model(sample_input)

    print("Fruit Validator model loaded successfully!")
    print("Device:", DEVICE)

    if torch.cuda.is_available():
        print("GPU:", torch.cuda.get_device_name(0))

    print("Output shape:", output.shape)
    print("Classes:", CLASSES)

    trainable_parameters = sum(
        parameter.numel()
        for parameter in model.parameters()
        if parameter.requires_grad
    )

    print("Trainable parameters:", trainable_parameters)
