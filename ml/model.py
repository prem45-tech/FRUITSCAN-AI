
import torch
import torch.nn as nn
from torchvision import models

CLASSES = ["Fresh", "Mild", "Rotten"]

DEVICE = torch.device(
    "cuda" if torch.cuda.is_available() else "cpu"
)


def create_model():
    # Load MobileNetV2 with pretrained ImageNet weights
    weights = models.MobileNet_V2_Weights.DEFAULT
    model = models.mobilenet_v2(weights=weights)

    # Freeze the pretrained feature extractor
    for parameter in model.features.parameters():
        parameter.requires_grad = False

    # Replace the final layer for our 3 freshness classes
    input_features = model.classifier[1].in_features

    model.classifier[1] = nn.Linear(
        input_features,
        len(CLASSES)
    )

    return model


if __name__ == "__main__":
    model = create_model()
    model = model.to(DEVICE)

    # Test with a sample batch
    sample_input = torch.randn(2, 3, 224, 224).to(DEVICE)

    with torch.no_grad():
        output = model(sample_input)

    print("MobileNetV2 loaded successfully!")
    print("Device:", DEVICE)
    print("GPU:", torch.cuda.get_device_name(0) if torch.cuda.is_available() else "CPU")
    print("Output shape:", output.shape)
    print("Classes:", CLASSES)
    print("Trainable parameters:", sum(
        p.numel() for p in model.parameters() if p.requires_grad
    ))
