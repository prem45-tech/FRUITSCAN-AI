
# FRUITSCAN AI – The Freshness Intelligence System

FRUITSCAN AI is an AI-powered fruit freshness detection system that analyzes fruit images and predicts their freshness condition using deep learning.

The system uses two trained deep learning models: one to identify whether an uploaded image contains a fruit and another to classify its freshness level.

## Features

- **Fruit Validation:** Identifies whether the uploaded image contains a fruit.
- **Freshness Detection:** Classifies fruit into three categories:
  - Fresh
  - Mild
  - Rotten
- **Prediction Confidence:** Displays the model's confidence score.
- **Probability Breakdown:** Shows the probability distribution across all freshness classes.
- **Image Upload:** Upload fruit images for freshness analysis.
- **Scan History:** Stores previous analysis results.
- **Dashboard:** Provides an overview of scan activity.
- **Storage Recommendations:** Provides guidance on fruit storage.
- **Light and Dark Theme:** Supports different interface themes.

## Technologies Used

### Frontend
- HTML5
- CSS3
- JavaScript

### Backend
- Python
- Flask
- SQLite

### Machine Learning
- PyTorch
- Torchvision
- MobileNetV2
- NumPy
- Pillow

### Development Tools
- Visual Studio Code
- Git and GitHub

## System Architecture

1. User uploads a fruit image.
2. The Flask backend receives the image.
3. The Fruit Validator checks whether the image contains a fruit.
4. If valid, the Freshness Classification Model analyzes the image.
5. The system predicts Fresh, Mild, or Rotten.
6. Prediction confidence and class probabilities are returned.
7. The scan result is stored in the SQLite database.
8. The frontend displays the analysis results.

## Model Information

FRUITSCAN AI uses two independently trained deep learning models.

| Model | Purpose | Classes |
|---|---|---|
| Fruit Validator | Fruit image validation | Fruit, Non-Fruit |
| Freshness Classifier | Freshness prediction | Fresh, Mild, Rotten |

**Architecture:** MobileNetV2

**Framework:** PyTorch

## Project Structure

```text
FRUITSCAN-AI/
│
├── backend/
│   ├── app.py
│   ├── database.py
│   └── model_service.py
│
├── frontend/
│   ├── css/
│   ├── js/
│   ├── index.html
│   ├── scanner.html
│   ├── dashboard.html
│   ├── about.html
│   └── storage.html
│
├── ml/
│   ├── model.py
│   ├── fruit_validator_model.py
│   └── saved_model/
│       ├── best_model_v3.pth
│       └── fruit_validator_v1.pth
│
├── requirements.txt
├── .gitignore
└── README.md
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/YOUR-USERNAME/FRUITSCAN-AI.git
```

### 2. Navigate to the project directory

```bash
cd FRUITSCAN-AI
```

### 3. Create a virtual environment

```bash
python -m venv venv
```

### 4. Activate the virtual environment

**Windows PowerShell:**

```powershell
.\venv\Scripts\Activate.ps1
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

**Note:** For GPU acceleration, install the compatible CUDA-enabled PyTorch and Torchvision builds for your system.

### 6. Run the application

```bash
python -m backend.app
```

### 7. Open the application

Visit:

```text
http://127.0.0.1:5000
```

## Screenshots

Add screenshots of the application here.

- Home Page
- Fruit Scanner
- Prediction Results
- Dashboard
- Storage Recommendations

## Future Improvements

- Support for additional fruit categories.
- Improve model generalization across lighting and image conditions.
- Add more detailed freshness analysis.
- Deploy the application online.
- Expand the dataset for improved model robustness.

## Author

**Prem Wirle**

Electronics and Computer Science Engineering

GitHub: [@prem45-tech](https://github.com/prem45-tech)

---

*FRUITSCAN AI – Making Freshness Detection Smarter with Artificial Intelligence.*
