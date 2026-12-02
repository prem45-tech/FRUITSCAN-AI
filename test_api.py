
import requests

image_path = r"D:\FRUITSCAN-AI\datasets\Fresh\furit.png"

url = "http://127.0.0.1:5000/api/predict"

with open(image_path, "rb") as image:
    files = {
        "image": (
            image_path.split("\\")[-1],
            image,
            "image/jpeg"
        )
    }

    response = requests.post(url, files=files)

print("HTTP Status:", response.status_code)
print("API Response:")
print(response.json())

