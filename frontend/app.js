const imageInput = document.querySelector("#image-input");
const analyzeButton = document.querySelector("#analyze-button");
const preview = document.querySelector("#preview");
const previewWrap = document.querySelector("#preview-wrap");
const results = document.querySelector("#results");
const status = document.querySelector("#status");
const camera = document.querySelector("#camera");
const startCameraButton = document.querySelector("#start-camera");
const stopCameraButton = document.querySelector("#stop-camera");
const cameraPlaceholder = document.querySelector("#camera-placeholder");
const dangerAlert = document.querySelector("#danger-alert");
const dangerAlertMessage = document.querySelector("#danger-alert-message");
const emailStatus = document.querySelector("#email-status");

let selectedFile = null;
let cameraStream = null;
let cameraTimer = null;
let requestInFlight = false;
let alarmAudioContext = null;
let dangerAlertActive = false;
let clearFrames = 0;
let alarmTimer = null;
let alarmStopTimer = null;
const alarmNodes = new Set();
const CLEAR_FRAMES_TO_REARM = 3;
const ALARM_DURATION_MS = 10000;

checkBackend();

imageInput.addEventListener("change", () => {
  selectedFile = imageInput.files[0] || null;
  analyzeButton.disabled = !selectedFile;
  if (selectedFile) {
    preview.src = URL.createObjectURL(selectedFile);
    previewWrap.hidden = false;
  } else {
    preview.removeAttribute("src");
    previewWrap.hidden = true;
  }
});

analyzeButton.addEventListener("click", async () => {
  if (!selectedFile) return;
  await analyze(selectedFile);
});

startCameraButton.addEventListener("click", async () => {
  if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
    showError("Camera access requires HTTPS or localhost. Open WildGuard using its secure URL, then allow camera access.");
    return;
  }

  enableAlarmSound();
  clearDangerAlert();
  try {
    cameraStream = await navigator.mediaDevices.getUserMedia({
      video: { facingMode: { ideal: "environment" } },
      audio: false,
    });
    camera.srcObject = cameraStream;
    await camera.play();
    cameraPlaceholder.hidden = true;
    startCameraButton.disabled = true;
    stopCameraButton.disabled = false;
    cameraTimer = window.setInterval(captureFrame, 1200);
  } catch (error) {
    stopCamera();
    const message = error.name === "NotAllowedError"
      ? "Camera permission was denied. Allow camera access for this site in your browser settings, then try again."
      : error.name === "NotFoundError"
        ? "No camera was found. Connect a camera and try again."
        : error.message || "Could not start the camera. Check browser permissions and use HTTPS or localhost.";
    showError(message);
  }
});

stopCameraButton.addEventListener("click", stopCamera);
window.addEventListener("pagehide", stopCamera);

function stopCamera() {
  if (cameraTimer) window.clearInterval(cameraTimer);
  cameraTimer = null;
  if (cameraStream) cameraStream.getTracks().forEach((track) => track.stop());
  cameraStream = null;
  camera.srcObject = null;
  cameraPlaceholder.hidden = false;
  startCameraButton.disabled = false;
  stopCameraButton.disabled = true;
  clearDangerAlert();
}

async function captureFrame() {
  if (requestInFlight || camera.readyState < HTMLMediaElement.HAVE_CURRENT_DATA) return;
  const canvas = document.createElement("canvas");
  canvas.width = camera.videoWidth;
  canvas.height = camera.videoHeight;
  canvas.getContext("2d").drawImage(camera, 0, 0, canvas.width, canvas.height);
  canvas.toBlob(async (blob) => {
    if (blob) await analyze(blob, "camera-frame.jpg", true);
  }, "image/jpeg", 0.82);
}

async function analyze(file, filename = file.name || "camera-frame.jpg", fromCamera = false) {
  if (requestInFlight) return;
  if (window.location.protocol === "file:") {
    showError("WildGuard is open as a local file. Start the server and open http://127.0.0.1:8000 to analyze images.");
    return;
  }

  requestInFlight = true;
  status.textContent = "Analyzing…";
  status.classList.remove("error");
  const form = new FormData();
  form.append("image", file, filename);
  try {
    const response = await fetch("/api/detect", { method: "POST", body: form });
    const data = await readApiResponse(response);
    if (!response.ok) throw new Error(data.detail || `Detection request failed (HTTP ${response.status}).`);
    renderDetections(data);
    if (fromCamera) updateDangerAlert(data.detections);
    status.textContent = `Updated · ${data.detections.length} found`;
  } catch (error) {
    showError(error instanceof TypeError
      ? "Cannot reach WildGuard's API. Start the FastAPI server and open this app at http://127.0.0.1:8000."
      : error.message || "Could not analyze this image.");
  } finally {
    requestInFlight = false;
  }
}

function updateDangerAlert(detections) {
  const dangerousAnimals = detections.filter((animal) => animal.risk === "Potentially dangerous");
  if (dangerousAnimals.length === 0) {
    if (dangerAlertActive) {
      clearFrames += 1;
      if (clearFrames >= CLEAR_FRAMES_TO_REARM) clearDangerAlert();
    }
    return;
  }

  clearFrames = 0;
  if (dangerAlertActive) return;

  dangerAlertActive = true;
  dangerAlertMessage.textContent = dangerousAnimals.map((animal) => animal.common_name).join(", ");
  dangerAlert.hidden = false;
  playAlarmSound();
  sendDangerEmail(dangerousAnimals);
}

async function sendDangerEmail(animals) {
  emailStatus.textContent = "Sending Gmail alert…";
  try {
    const response = await fetch("/api/alerts/email", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ labels: animals.map((animal) => animal.label) }),
    });
    const data = await readApiResponse(response);
    if (!response.ok) throw new Error(data.detail || `Email alert failed (HTTP ${response.status}).`);
    emailStatus.textContent = `Gmail alert sent for ${data.animals.join(", ")}.`;
  } catch (error) {
    emailStatus.textContent = error.message || "Could not send the Gmail alert.";
  }
}

function clearDangerAlert() {
  stopAlarmSound();
  dangerAlertActive = false;
  clearFrames = 0;
  dangerAlert.hidden = true;
  dangerAlertMessage.textContent = "";
}

function enableAlarmSound() {
  if (!window.AudioContext) {
    console.warn("Web Audio is unavailable; dangerous-animal alerts will be visual only.");
    return;
  }

  try {
    alarmAudioContext = alarmAudioContext || new window.AudioContext();
    if (alarmAudioContext.state === "suspended") {
      alarmAudioContext.resume().catch((error) => {
        console.warn("Could not enable the audible alert; the visual alert remains available.", error);
      });
    }
  } catch (error) {
    console.warn("Could not initialize the audible alert; the visual alert remains available.", error);
  }
}

function playAlarmSound() {
  if (!alarmAudioContext || alarmAudioContext.state !== "running") {
    console.warn("The audible alert is unavailable; the visual alert remains active.");
    return;
  }

  stopAlarmSound();

  const masterGain = alarmAudioContext.createGain();
  masterGain.gain.setValueAtTime(0.9, alarmAudioContext.currentTime);
  masterGain.connect(alarmAudioContext.destination);
  alarmNodes.add(masterGain);

  let toneIndex = 0;
  const playSirenTone = () => {
    const start = alarmAudioContext.currentTime;
    const oscillator = alarmAudioContext.createOscillator();
    const gain = alarmAudioContext.createGain();
    oscillator.type = "square";
    oscillator.frequency.setValueAtTime(toneIndex % 2 === 0 ? 880 : 1320, start);
    gain.gain.setValueAtTime(0.0001, start);
    gain.gain.exponentialRampToValueAtTime(0.42, start + 0.015);
    gain.gain.setValueAtTime(0.42, start + 0.18);
    gain.gain.exponentialRampToValueAtTime(0.0001, start + 0.25);
    oscillator.connect(gain);
    gain.connect(masterGain);
    alarmNodes.add(oscillator);
    alarmNodes.add(gain);
    oscillator.start(start);
    oscillator.stop(start + 0.26);
    oscillator.addEventListener("ended", () => {
      alarmNodes.delete(oscillator);
      alarmNodes.delete(gain);
    });
    toneIndex += 1;
  };

  playSirenTone();
  alarmTimer = window.setInterval(playSirenTone, 300);
  alarmStopTimer = window.setTimeout(stopAlarmSound, ALARM_DURATION_MS);
}

function stopAlarmSound() {
  if (alarmTimer) window.clearInterval(alarmTimer);
  if (alarmStopTimer) window.clearTimeout(alarmStopTimer);
  alarmTimer = null;
  alarmStopTimer = null;

  alarmNodes.forEach((node) => {
    try {
      if (typeof node.stop === "function") node.stop();
      if (typeof node.disconnect === "function") node.disconnect();
    } catch {
      // An oscillator that already stopped has no additional work to do.
    }
  });
  alarmNodes.clear();
}

async function checkBackend() {
  if (window.location.protocol === "file:") {
    showError("This page is opened as a local file. Start the FastAPI server, then open http://127.0.0.1:8000.");
    return;
  }

  try {
    const response = await fetch("/api/health");
    const data = await readApiResponse(response);
    emailStatus.textContent = data.email_alerts_configured
      ? "Gmail email alerts are enabled."
      : "Gmail alerts need setup. See the Gmail alert instructions in README.";
    if (!response.ok || data.status !== "ok") {
      showError("WildGuard's detection model is not ready. Check the server startup logs.");
    }
  } catch (error) {
    showError("WildGuard's API is not reachable. Start the FastAPI server, then open http://127.0.0.1:8000.");
  }
}

async function readApiResponse(response) {
  const body = await response.text();
  try {
    return JSON.parse(body);
  } catch {
    throw new Error(`The server returned an unexpected response (HTTP ${response.status}). Open the app through the FastAPI server.`);
  }
}

function renderDetections(data) {
  results.replaceChildren();
  if (data.detections.length === 0) {
    const empty = document.createElement("p");
    empty.className = "muted";
    empty.textContent = "No supported animal label detected. This does not mean the image is animal-free.";
    results.append(empty);
    return;
  }
  data.detections.forEach((animal) => {
    const card = document.createElement("article");
    card.className = "result-card";
    const title = document.createElement("div");
    title.className = "result-title";
    const name = document.createElement("span");
    name.textContent = animal.common_name;
    const risk = document.createElement("span");
    risk.className = `risk ${riskClass(animal.risk)}`;
    risk.textContent = animal.risk;
    title.append(name, risk);
    const details = document.createElement("p");
    details.textContent = `${animal.scientific_name} · ${animal.information}`;
    const guidance = document.createElement("p");
    guidance.textContent = animal.risk_note;
    const confidence = document.createElement("span");
    confidence.className = "confidence";
    const scoreType = animal.confidence_source === "classifier" ? "classifier score" : "detection score";
    confidence.textContent = `${Math.round(animal.confidence * 100)}% ${scoreType} (not a calibrated probability)`;
    card.append(title, details, guidance, confidence);
    results.append(card);
  });
}

function riskClass(risk) {
  if (risk === "Potentially dangerous") return "danger";
  if (risk === "Generally lower risk") return "low";
  return "";
}

function showError(message) {
  status.textContent = "Error";
  status.classList.add("error");
  results.textContent = message;
}
