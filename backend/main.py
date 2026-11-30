import io
import logging
import os
from pathlib import Path
from threading import Lock

from fastapi import FastAPI, File, HTTPException, UploadFile
from pydantic import BaseModel, Field
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from PIL import Image, ImageOps, UnidentifiedImageError
from ultralytics import YOLO

from backend.animal_data import (
    ANIMAL_PROMPTS_BY_GROUP,
    classifier_animal_label,
    describe_animal,
    detector_animal_label,
)
from backend.email_alerts import gmail_alerts_configured, send_gmail_alert

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("wildguard")

BASE_DIR = Path(__file__).resolve().parent.parent
FRONTEND_DIR = BASE_DIR / "frontend"
MAX_IMAGE_BYTES = 10 * 1024 * 1024
MAX_IMAGE_PIXELS = 20_000_000
ALLOWED_CONTENT_TYPES = {"image/jpeg", "image/png", "image/webp"}
MODEL_NAME = os.getenv("WILDGUARD_MODEL", "yolov8s-worldv2.pt")
CLASSIFIER_MODEL_NAME = os.getenv("WILDGUARD_CLASSIFIER", "yolo11n-cls.pt")
CONFIDENCE_THRESHOLD = float(os.getenv("WILDGUARD_CONFIDENCE", "0.35"))
CLASSIFIER_CONFIDENCE_THRESHOLD = 0.15
ANIMAL_PROMPTS = tuple(
    dict.fromkeys(
        prompt
        for prompts in ANIMAL_PROMPTS_BY_GROUP.values()
        for prompt in prompts
    )
)

app = FastAPI(
    title="WildGuard AI",
    description="Animal detection prototype. Safety information is advisory, not a guarantee.",
    version="0.1.0",
)
app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")
model = None
classifier = None
model_lock = Lock()


class DangerAlertRequest(BaseModel):
    labels: list[str] = Field(min_length=1, max_length=20)


@app.on_event("startup")
def load_model():
    global model, classifier
    try:
        model = YOLO(MODEL_NAME)
        model.set_classes(ANIMAL_PROMPTS)
        logger.info("Loaded model %s", MODEL_NAME)
        classifier = YOLO(CLASSIFIER_MODEL_NAME)
        logger.info("Loaded classifier %s", CLASSIFIER_MODEL_NAME)
    except Exception:
        logger.exception("Could not load the configured detection model")
        raise


@app.get("/")
def home():
    return FileResponse(FRONTEND_DIR / "index.html")


@app.get("/styles.css")
def styles():
    return FileResponse(FRONTEND_DIR / "styles.css", media_type="text/css")


@app.get("/app.js")
def frontend_script():
    return FileResponse(FRONTEND_DIR / "app.js", media_type="text/javascript")


@app.get("/api/health")
def health():
    return {
        "status": "ok" if model is not None and classifier is not None else "model_unavailable",
        "email_alerts_configured": gmail_alerts_configured(),
    }


@app.post("/api/alerts/email")
def email_danger_alert(request: DangerAlertRequest):
    animal_names = []
    for label in request.labels:
        animal_label = detector_animal_label(label)
        if animal_label is None:
            continue
        profile = describe_animal(animal_label)
        if profile["risk"] == "Potentially dangerous" and profile["common_name"] not in animal_names:
            animal_names.append(profile["common_name"])

    if not animal_names:
        raise HTTPException(status_code=400, detail="No potentially dangerous animal labels were provided.")
    if not gmail_alerts_configured():
        raise HTTPException(
            status_code=503,
            detail="Gmail alerts are not configured. Set WILDGUARD_GMAIL_ADDRESS and WILDGUARD_GMAIL_APP_PASSWORD, then restart the server.",
        )

    try:
        send_gmail_alert(animal_names)
    except Exception as error:
        logger.exception("Could not send Gmail animal alert")
        raise HTTPException(
            status_code=502,
            detail="Could not send the Gmail alert. Check the Gmail address, app password, and server logs.",
        ) from error

    return {"status": "sent", "animals": animal_names}


@app.post("/api/detect")
async def detect_animal(image: UploadFile = File(...)):
    if image.content_type not in ALLOWED_CONTENT_TYPES:
        raise HTTPException(status_code=415, detail="Upload a JPEG, PNG, or WebP image.")

    content = await image.read(MAX_IMAGE_BYTES + 1)
    if len(content) > MAX_IMAGE_BYTES:
        raise HTTPException(status_code=413, detail="Image must be 10 MB or smaller.")
    if not content:
        raise HTTPException(status_code=400, detail="The uploaded image is empty.")
    if model is None or classifier is None:
        raise HTTPException(status_code=503, detail="The detection models are not available.")

    try:
        with Image.open(io.BytesIO(content)) as uploaded:
            if uploaded.width * uploaded.height > MAX_IMAGE_PIXELS:
                raise HTTPException(status_code=413, detail="Image dimensions must not exceed 20 megapixels.")
            frame = ImageOps.exif_transpose(uploaded).convert("RGB")
            width, height = frame.size
    except (UnidentifiedImageError, OSError, Image.DecompressionBombError) as error:
        raise HTTPException(status_code=400, detail="The uploaded file is not a valid image.") from error

    try:
        with model_lock:
            result = model.predict(
                source=frame,
                conf=CONFIDENCE_THRESHOLD,
                verbose=False,
            )[0]

            candidates = []
            if result.boxes is not None:
                for box in result.boxes:
                    detector_label = result.names[int(box.cls.item())]
                    animal_label = detector_animal_label(detector_label)
                    if animal_label is None:
                        continue
                    x1, y1, x2, y2 = (float(value) for value in box.xyxy[0].tolist())
                    candidates.append(
                        {
                            "detector_label": animal_label,
                            "detector_confidence": float(box.conf.item()),
                            "box": {"x1": x1, "y1": y1, "x2": x2, "y2": y2},
                        }
                    )

            candidates.sort(key=lambda candidate: candidate["detector_confidence"], reverse=True)
            detections = []
            for candidate in candidates:
                box = candidate["box"]
                if any(_box_iou(box, item["box"]) >= 0.8 for item in detections):
                    continue

                x1 = max(0, int(box["x1"]))
                y1 = max(0, int(box["y1"]))
                x2 = min(width, int(box["x2"]))
                y2 = min(height, int(box["y2"]))
                crop = frame.crop((x1, y1, x2, y2))
                classification = classifier.predict(source=crop, verbose=False)[0]
                class_id = int(classification.probs.top1)
                class_name = classification.names[class_id]
                class_confidence = float(classification.probs.top1conf.item())
                resolved_label = classifier_animal_label(class_id, class_name)
                is_confident = class_confidence >= CLASSIFIER_CONFIDENCE_THRESHOLD
                classifier_overrides_generic = (
                    candidate["detector_label"] in {"dog", "cat"}
                    and resolved_label in {"tiger", "lion", "leopard"}
                ) or (
                    candidate["detector_label"] == "horse"
                    and resolved_label == "camel"
                )
                use_classifier = (
                    is_confident
                    and resolved_label is not None
                    and (
                        resolved_label == candidate["detector_label"]
                        or classifier_overrides_generic
                    )
                )
                label = resolved_label if use_classifier else candidate["detector_label"]
                confidence = class_confidence if use_classifier else candidate["detector_confidence"]

                detections.append(
                    {
                        "label": label,
                        "detector_label": candidate["detector_label"],
                        "classifier_label": class_name,
                        "confidence": round(confidence, 4),
                        "confidence_source": "classifier" if use_classifier else "detector",
                        "detector_confidence": round(candidate["detector_confidence"], 4),
                        "box": {key: round(value, 1) for key, value in box.items()},
                        **describe_animal(label),
                    }
                )
    except Exception as error:
        logger.exception("Animal detection or classification failed")
        raise HTTPException(status_code=503, detail="Detection failed. Check the server logs.") from error

    return {
        "image_width": width,
        "image_height": height,
        "model": MODEL_NAME,
        "classifier": CLASSIFIER_MODEL_NAME,
        "detections": detections,
        "notice": (
            "Predictions may be wrong. Risk labels are general guidance, not a safety guarantee. "
            "Do not approach wildlife; contact local experts when unsure."
        ),
    }


def _box_iou(first: dict, second: dict) -> float:
    intersection_width = max(0.0, min(first["x2"], second["x2"]) - max(first["x1"], second["x1"]))
    intersection_height = max(0.0, min(first["y2"], second["y2"]) - max(first["y1"], second["y1"]))
    intersection = intersection_width * intersection_height
    first_area = (first["x2"] - first["x1"]) * (first["y2"] - first["y1"])
    second_area = (second["x2"] - second["x1"]) * (second["y2"] - second["y1"])
    union = first_area + second_area - intersection
    return intersection / union if union > 0 else 0.0
