# WildGuard AI

WildGuard AI is a local-first prototype for animal detection from uploaded images and a mobile/laptop browser camera. It returns a broad animal label, model confidence, general information, and conservative safety guidance.

> **Safety limitation:** This is not a safety or emergency system. A wrong or missing detection is possible. A “Generally lower risk” label is not a guarantee that an animal is safe. Keep away from wildlife and follow local expert/emergency guidance.

## What this first version does

- Accepts JPEG, PNG, and WebP uploads (up to 10 MB).
- Analyzes a browser camera stream by sending a still frame every 1.2 seconds.
- Shows an on-screen warning and plays a loud siren continuously for 10 seconds once per live-camera sighting labeled “Potentially dangerous.” The alert re-arms after three clear frames; uploaded images do not trigger the alarm.
- Runs an Ultralytics YOLO-World open-vocabulary detector and YOLO11n ImageNet classifier locally on the server.
- Prompts the detector with common worldwide mammals, birds, reptiles, amphibians, insects, and arachnids, removes near-identical overlapping boxes, then classifies each remaining crop.
- Shows a general information and risk profile for selected supported labels.

This is **not every animal species worldwide**: it is a best-effort detector using a finite list of common animal prompts and pretrained models. Unsupported or uncertain labels must remain unknown rather than be guessed. Both models can still be wrong; a model score is not a calibrated probability of safety or species certainty. It does not analyze behavior, distance, health, venom, local laws, or whether an individual animal is dangerous. It does not currently connect directly to RTSP/IP cameras or NVRs.

## Architecture

```text
Mobile / laptop browser
  ├─ Image upload ───────────────┐
  └─ getUserMedia camera frames ─┤
                                 v
                         FastAPI application
                         ├─ image validation
                         ├─ YOLO-World open-vocabulary detection
                         ├─ ImageNet crop classification
                         ├─ overlapping-box suppression
                         └─ animal info + cautious risk guidance
                                 v
                         JSON response + UI
```

The browser UI is responsive and served from the same FastAPI process. Inference and uploaded image processing stay on the machine running the server; live camera frames are sent to that server. Use HTTPS when accessing the app from other devices. Browser camera access generally requires HTTPS or localhost.

### Expanding toward the full product

For broad species coverage and CCTV, evolve this prototype into:

1. **Camera gateway:** A separate, authenticated service for explicitly configured RTSP/ONVIF/NVR sources. Use a camera allowlist, network isolation, credentials stored in a secret manager, and per-camera access controls. Do not expose arbitrary server-side stream URLs to the public API.
2. **Inference service:** GPU-backed detector plus a fine-grained species classifier, with model/version tracking and confidence calibration. Use a queue or streaming transport for many simultaneous feeds.
3. **Application API:** User/device management, camera registration, events, thumbnails, and notifications, protected by authentication, authorization, retention controls, and audit logs.
4. **Clients:** Keep the responsive web app; add native iOS/Android clients when push notifications, background capture, and store distribution are needed.
5. **Safety/data layer:** Region-aware, expert-reviewed species facts; “unknown” outcomes; calibrated uncertainty; and human review for high-consequence use. Never convert uncertain predictions into “safe.”

Suggested production flow:

```text
Mobile/web clients ─┐
CCTV gateway ───────┴─> Auth/API ─> Stream queue ─> GPU inference workers
                                              ├─> Event database
                                              ├─> Object storage (short retention)
                                              └─> Notifications/UI
```

## Setup (Windows PowerShell)

Use Python 3.11 for the simplest Windows setup. CPU inference works for a prototype; a CUDA-compatible GPU can improve throughput.

```powershell
cd C:\Animal_detection_project
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

The first startup downloads the configured pretrained weights (`yolov8s-worldv2.pt` and `yolo11n-cls.pt`) through Ultralytics and may install the optional text-encoder dependency needed by YOLO-World. For camera preview **and detection**, run the FastAPI server below; a static file server can show the UI but cannot provide the `/api/detect` endpoint. On a mobile phone, open `http://<computer-LAN-IP>:8000` while both devices share a trusted network; browser camera access requires HTTPS on a phone (or localhost on the computer). Do not expose this prototype directly to the public internet.

Environment options:

Set optional environment variables **before** starting the server:

```powershell
$env:WILDGUARD_MODEL = "yolov8s-worldv2.pt"
$env:WILDGUARD_CLASSIFIER = "yolo11n-cls.pt"
$env:WILDGUARD_CONFIDENCE = "0.35"
python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000
```

Open `http://127.0.0.1:8000`; API documentation is at `http://127.0.0.1:8000/docs`. `GET /api/health` reports whether model loading succeeded. `POST /api/detect` accepts multipart form data with an `image` field.

### Gmail live-camera alerts

WildGuard sends one email when a new live-camera sighting is marked “Potentially dangerous,” then re-arms after three clear frames. The message includes animal names only; camera images are not emailed. Alerts are sent to `kaushikaditya321@gmail.com` by default.

To enable delivery, turn on 2-Step Verification for the sending Gmail account and create a Google App Password. Set these variables in the same PowerShell window before starting the server; do not put the password in source code or share it in chat:

```powershell
$env:WILDGUARD_GMAIL_ADDRESS = "your-sending-account@gmail.com"
$env:WILDGUARD_GMAIL_APP_PASSWORD = "your-16-character-app-password"
# Optional: change the recipient (defaults to kaushikaditya321@gmail.com).
$env:WILDGUARD_ALERT_RECIPIENT = "kaushikaditya321@gmail.com"
python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000
```

Restart the server after setting the variables. The live-camera panel shows whether Gmail alerts are configured and reports delivery errors. Never expose the prototype directly to the public internet.

## Dataset and model roadmap

### Prototype

The prototype uses Ultralytics YOLO-World with a configured vocabulary of common animal names and deer variants, followed by a YOLO11n ImageNet classifier for supported crops. This is broader than COCO's fixed animal labels but is still not an all-species wildlife model. Deer detections identify the deer family, not the exact species.
Review the Ultralytics package and selected weights' current license terms before redistribution or commercial deployment.

### Broader coverage

Before selecting a production dataset, define target regions and species, licensing/attribution constraints, camera environments, and the cost of missed or incorrect identifications. Evaluate candidate sources such as iNaturalist observations (check each dataset/version license and quality), Snapshot Serengeti or other camera-trap research datasets (check access and research-use terms), and region-specific conservation datasets. Confirm redistribution, commercial-use, and privacy terms before training or shipping weights. Remove duplicates, inspect label quality, split train/validation/test by site and time (not random adjacent frames), and include empty/night/occluded/juvenile examples.

An eventual model pipeline can combine:

- A real-time detector for animal presence and bounding boxes.
- A fine-grained classifier for likely species within a supported region.
- An explicit “unknown / not confident” result for out-of-distribution images.
- Per-species calibration and field validation on target cameras.

Do not treat a large label count as evidence of reliable coverage. Report per-species precision/recall, false-negative rates, and confidence calibration by location, season, lighting, and camera type. Ask wildlife experts to review safety descriptions.

## Deployment path

1. **Local demo:** Follow setup above; keep the server on a trusted network.
2. **Mobile/laptop use:** Deploy behind HTTPS and authentication; browser camera permissions require a secure context on non-localhost origins.
3. **CCTV pilot:** Add a camera gateway that only connects to administrator-registered sources. Test on recorded clips first, then a small authorized pilot. Consider privacy notices, consent, data retention, and access logging.
4. **Production:** Containerize and deploy API and inference workers separately; use GPU scheduling, health/readiness checks, rate limits, secure secret storage, encrypted transport/storage, monitoring, model rollback, and a documented incident process. Set retention to the minimum needed.

## Troubleshooting

- **Model download/load error:** Verify internet access on first run, or configure a locally available YOLO-World model path with `WILDGUARD_MODEL`.
- **No camera prompt:** Use localhost or HTTPS, allow camera access in the browser, and check that another app is not holding the camera.
- **No detection:** The configured open-vocabulary prompts and models still have limits; a missed detection does not mean there is no animal.
- **Slow live preview:** The browser sends one frame every 1.2 seconds and requests are serialized. Use a GPU or a smaller input/optimized runtime for a larger deployment.
