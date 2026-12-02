import torch

device = torch.device("cuda")

a = torch.rand(3000, 3000, device=device)
b = torch.rand(3000, 3000, device=device)

c = torch.matmul(a, b)

print("Calculation completed!")
print("Device:", c.device)
print("Result shape:", c.shape)
print("GPU:", torch.cuda.get_device_name(0))