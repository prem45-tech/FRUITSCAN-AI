
from pathlib import Path

from flask import Flask, request, jsonify, send_from_directory
from PIL import Image, UnidentifiedImageError
from werkzeug.utils import secure_filename

from backend.model_service import (
    predict_image,
    NonFruitImageError
)

from backend.database import (
    init_db,
    save_scan,
    get_all_scans,
    clear_history
)


BASE_DIR = Path(__file__).resolve().parent.parent
FRONTEND_DIR = BASE_DIR / "frontend"

app = Flask(__name__)

app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024

ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png"}

init_db()


@app.route("/")
def home():
    return send_from_directory(FRONTEND_DIR, "index.html")


@app.route("/<path:filename>")
def frontend_files(filename):
    return send_from_directory(FRONTEND_DIR, filename)


@app.route("/api/health", methods=["GET"])
def health_check():
    return jsonify({
        "status": "success",
        "message": "FRUITSCAN AI backend is running!"
    }), 200


@app.route("/api/predict", methods=["POST"])
def predict():

    if "image" not in request.files:
        return jsonify({
            "status": "error",
            "message": "No image was uploaded."
        }), 400

    file = request.files["image"]

    if not file.filename:
        return jsonify({
            "status": "error",
            "message": "Please select an image."
        }), 400

    filename = secure_filename(file.filename)

    if "." not in filename:
        return jsonify({
            "status": "error",
            "message": "Invalid image filename."
        }), 400

    extension = filename.rsplit(".", 1)[-1].lower()

    if extension not in ALLOWED_EXTENSIONS:
        return jsonify({
            "status": "error",
            "message": "Only JPG, JPEG and PNG images are allowed."
        }), 400

    try:
        image = Image.open(file.stream)
        image.verify()

        file.stream.seek(0)
        image = Image.open(file.stream).convert("RGB")

        result = predict_image(image)

        scan_id = save_scan(filename, result)

        return jsonify({
            "status": "success",
            "message": "Prediction completed and saved successfully.",
            "scan_id": scan_id,
            "result": result
        }), 200

    except NonFruitImageError as error:
        return jsonify({
            "status": "rejected",
            "message": error.message,
            "is_fruit": False,
            "fruit_confidence": error.confidence
        }), 422

    except (
        UnidentifiedImageError,
        OSError,
        Image.DecompressionBombError
    ):
        return jsonify({
            "status": "error",
            "message": "The uploaded file is not a valid image."
        }), 400

    except Exception:
        app.logger.exception("Prediction failed")

        return jsonify({
            "status": "error",
            "message": "Prediction failed. Please try again."
        }), 500


@app.route("/api/history", methods=["GET"])
def scan_history():

    try:
        scans = get_all_scans()

        return jsonify({
            "status": "success",
            "total_scans": len(scans),
            "history": scans
        }), 200

    except Exception:
        app.logger.exception("Failed to retrieve scan history")

        return jsonify({
            "status": "error",
            "message": "Unable to retrieve scan history."
        }), 500


@app.route("/api/history", methods=["DELETE"])
def delete_scan_history():

    try:
        clear_history()

        return jsonify({
            "status": "success",
            "message": "Scan history cleared successfully."
        }), 200

    except Exception:
        app.logger.exception("Failed to clear scan history")

        return jsonify({
            "status": "error",
            "message": "Unable to clear scan history."
        }), 500


@app.errorhandler(413)
def file_too_large(error):
    return jsonify({
        "status": "error",
        "message": "Image size must not exceed 5 MB."
    }), 413


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True,
        use_reloader=False
    )
