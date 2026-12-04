"use strict";

const form = document.querySelector("#audio-form");
const input = document.querySelector("#audio-file");
const dropZone = document.querySelector("#drop-zone");
const selection = document.querySelector("#file-selection");
const message = document.querySelector("#form-message");
const button = document.querySelector("#analyze-button");
const resetButton = document.querySelector("#reset-analysis");
const results = document.querySelector("#analysis-results");
const statusIndicator = document.querySelector("#service-indicator");
const navLinks = document.querySelector("#nav-links");
const navToggle = document.querySelector("#nav-toggle");
const helpDialog = document.querySelector("#help-dialog");
const audio = document.querySelector("#preview-audio");
const previewPanel = document.querySelector("#preview-panel");
const playToggle = document.querySelector("#play-toggle");
const stopPlayback = document.querySelector("#stop-playback");
const seekControl = document.querySelector("#seek-control");
const volumeControl = document.querySelector("#volume-control");
const playbackTime = document.querySelector("#playback-time");
const waveform = document.querySelector("#waveform");
const waveformMessage = document.querySelector("#waveform-message");
const downloadButton = document.querySelector("#download-report");
const supportedExtensions = new Set([".wav", ".mp3", ".flac", ".ogg"]);
let maxUploadBytes = 25 * 1024 * 1024;
let currentFile = null;
let currentAnalysis = null;
let audioObjectUrl = null;
let waveformPeaks = null;
let previewGeneration = 0;
let analysisGeneration = 0;
let analysisController = null;

const featureLabels = [
  ["tempo_bpm", "Tempo estimate", "BPM"],
  ["spectral_centroid_mean", "Spectral centroid", ""],
  ["spectral_bandwidth_mean", "Spectral bandwidth", ""],
  ["rms_mean", "RMS energy", ""],
  ["zcr_mean", "Zero-crossing rate", ""],
];

function setMessage(text, isError = false) {
  message.textContent = text;
  message.classList.toggle("error", isError);
}

function formatNumber(value, digits = 2) {
  return Number.isFinite(value) ? value.toFixed(digits) : "—";
}

function formatTime(seconds) {
  if (!Number.isFinite(seconds) || seconds < 0) {
    return "0:00";
  }
  const total = Math.floor(seconds);
  const minutes = Math.floor(total / 60);
  const remainder = String(total % 60).padStart(2, "0");
  if (minutes < 60) {
    return `${minutes}:${remainder}`;
  }
  return `${Math.floor(minutes / 60)}:${String(minutes % 60).padStart(2, "0")}:${remainder}`;
}

function cancelAnalysis() {
  analysisGeneration += 1;
  if (analysisController) {
    analysisController.abort();
    analysisController = null;
  }
}

function clearResults() {
  currentAnalysis = null;
  results.hidden = true;
  downloadButton.disabled = true;
  document.querySelector("#result-filename").textContent = "";
  document.querySelector("#prediction-label").textContent = "Not available";
  document.querySelector("#prediction-note").textContent =
    "Classification requires an installed v1 model.";
  document.querySelector("#prediction-confidence").textContent = "Not available";
  document.querySelector("#alternatives").hidden = true;
  document.querySelector("#alternative-list").replaceChildren();
  document.querySelector("#duration-value").textContent = "—";
  document.querySelector("#sample-rate-value").textContent = "—";
  document.querySelector("#tempo-value").textContent = "—";
  document.querySelector("#feature-bars").replaceChildren();
  document.querySelector("#explanation-message").textContent =
    "Per-track feature attribution is not available. No explanation will be shown unless the active model returns one.";
}

function clearWaveform() {
  const context = waveform.getContext("2d");
  if (context) {
    context.clearRect(0, 0, waveform.width, waveform.height);
  }
  waveformPeaks = null;
  waveform.setAttribute("aria-valuenow", "0");
  waveform.setAttribute("aria-valuetext", "0:00");
  waveform.setAttribute("aria-disabled", "true");
  waveform.tabIndex = -1;
}

function releaseAudioUrl() {
  audio.pause();
  audio.removeAttribute("src");
  audio.load();
  if (audioObjectUrl) {
    URL.revokeObjectURL(audioObjectUrl);
    audioObjectUrl = null;
  }
}

function clearPreview() {
  previewGeneration += 1;
  releaseAudioUrl();
  previewPanel.hidden = true;
  waveformMessage.textContent = "Select a supported audio file to preview it.";
  playToggle.textContent = "Play";
  playToggle.disabled = true;
  stopPlayback.disabled = true;
  seekControl.value = "0";
  seekControl.disabled = true;
  volumeControl.value = "1";
  volumeControl.disabled = true;
  playbackTime.textContent = "0:00 / 0:00";
  clearWaveform();
}

function updatePlaybackPosition() {
  const duration = Number.isFinite(audio.duration) ? audio.duration : 0;
  const currentTime = Number.isFinite(audio.currentTime) ? audio.currentTime : 0;
  const fraction = duration > 0 ? Math.min(1, currentTime / duration) : 0;
  seekControl.value = String(fraction * 100);
  playbackTime.textContent = `${formatTime(currentTime)} / ${formatTime(duration)}`;
  waveform.setAttribute("aria-valuenow", String(Math.round(fraction * 100)));
  waveform.setAttribute(
    "aria-valuetext",
    `${formatTime(currentTime)} of ${formatTime(duration)}`,
  );
  drawWaveform();
}

function drawWaveform() {
  if (!waveformPeaks?.length) {
    return;
  }
  const bounds = waveform.getBoundingClientRect();
  if (bounds.width <= 0 || bounds.height <= 0) {
    return;
  }

  const ratio = Math.min(window.devicePixelRatio || 1, 3);
  const width = Math.round(bounds.width * ratio);
  const height = Math.round(bounds.height * ratio);
  if (waveform.width !== width || waveform.height !== height) {
    waveform.width = width;
    waveform.height = height;
  }
  const context = waveform.getContext("2d");
  if (!context) {
    return;
  }
  context.setTransform(ratio, 0, 0, ratio, 0, 0);
  context.clearRect(0, 0, bounds.width, bounds.height);

  const styles = getComputedStyle(document.documentElement);
  const playedColor = styles.getPropertyValue("--mint").trim();
  const remainingColor = styles.getPropertyValue("--violet").trim();
  const progress = Number.isFinite(audio.duration) && audio.duration > 0
    ? audio.currentTime / audio.duration
    : 0;
  const step = bounds.width / waveformPeaks.length;
  const middle = bounds.height / 2;
  waveformPeaks.forEach((peak, index) => {
    const barHeight = Math.max(2, peak * bounds.height * 0.82);
    context.fillStyle = index / waveformPeaks.length <= progress
      ? playedColor
      : remainingColor;
    context.fillRect(
      index * step,
      middle - barHeight / 2,
      Math.max(1, step * 0.62),
      barHeight,
    );
  });
}

function waveformFromBuffer(buffer) {
  const bins = Math.min(
    1400,
    Math.max(160, Math.ceil(waveform.clientWidth * (window.devicePixelRatio || 1))),
  );
  const peaks = new Array(bins).fill(0);
  for (let channelIndex = 0; channelIndex < buffer.numberOfChannels; channelIndex += 1) {
    const samples = buffer.getChannelData(channelIndex);
    for (let bin = 0; bin < bins; bin += 1) {
      const start = Math.floor((bin * samples.length) / bins);
      const end = Math.max(start + 1, Math.floor(((bin + 1) * samples.length) / bins));
      let peak = 0;
      for (let sampleIndex = start; sampleIndex < end; sampleIndex += 1) {
        peak = Math.max(peak, Math.abs(samples[sampleIndex]));
      }
      peaks[bin] = Math.max(peaks[bin], peak);
    }
  }
  return peaks;
}

async function renderWaveform(file, generation) {
  const AudioContextConstructor = window.AudioContext || window.webkitAudioContext;
  if (!AudioContextConstructor) {
    waveformMessage.textContent =
      "Waveform decoding is unavailable in this browser; playback and analysis can still work.";
    return;
  }

  let context;
  try {
    context = new AudioContextConstructor();
    const buffer = await context.decodeAudioData(await file.arrayBuffer());
    if (generation !== previewGeneration || currentFile !== file) {
      return;
    }
    waveformPeaks = waveformFromBuffer(buffer);
    waveform.setAttribute("aria-disabled", "false");
    waveform.tabIndex = 0;
    waveformMessage.textContent =
      `Waveform decoded from this upload (${formatTime(buffer.duration)}).`;
    drawWaveform();
    updatePlaybackPosition();
  } catch {
    if (generation === previewGeneration) {
      waveformMessage.textContent =
        "A waveform preview could not be decoded. Playback and server analysis may still work.";
    }
  } finally {
    if (context && context.state !== "closed") {
      await context.close().catch(() => {});
    }
  }
}

function setSelectedFile(file) {
  cancelAnalysis();
  button.classList.remove("loading");
  button.removeAttribute("aria-busy");
  clearResults();
  clearPreview();
  currentFile = null;
  button.disabled = true;

  if (!file) {
    selection.textContent = "No file selected";
    setMessage("Select a file to begin.");
    return;
  }

  selection.textContent = file.name;
  const extensionIndex = file.name.lastIndexOf(".");
  const extension = extensionIndex > 0
    ? file.name.slice(extensionIndex).toLowerCase()
    : "";
  if (!supportedExtensions.has(extension)) {
    setMessage("Unsupported format. Choose WAV, MP3, FLAC, or OGG.", true);
    return;
  }
  if (file.size === 0) {
    setMessage("This file is empty.", true);
    return;
  }
  if (file.size > maxUploadBytes) {
    setMessage("This file exceeds the configured upload size limit.", true);
    return;
  }

  currentFile = file;
  const generation = previewGeneration;
  previewPanel.hidden = false;
  audioObjectUrl = URL.createObjectURL(file);
  audio.src = audioObjectUrl;
  playToggle.disabled = false;
  stopPlayback.disabled = false;
  volumeControl.disabled = false;
  button.disabled = false;
  setMessage(`${(file.size / (1024 * 1024)).toFixed(2)} MB · ready to analyze`);
  waveformMessage.textContent = "Preparing waveform preview…";
  renderWaveform(file, generation);
}

function renderModelStatus(status) {
  const badge = document.querySelector("#model-badge");
  const modelMessage = document.querySelector("#model-message");
  const confidenceStatus = document.querySelector("#confidence-status");
  const genreCount = document.querySelector("#genre-count");
  maxUploadBytes = status.max_upload_bytes || maxUploadBytes;
  for (const extension of status.supported_extensions || []) {
    supportedExtensions.add(extension.toLowerCase());
  }

  const configuredCount = (status.configured_genres || []).length;
  genreCount.textContent = `${configuredCount || 10} target genres`;
  confidenceStatus.textContent = status.confidence_available
    ? "Model probability available"
    : "Unavailable";

  if (status.model_available) {
    badge.textContent = "Ready";
    badge.classList.add("available");
    modelMessage.textContent = `Model loaded with ${(status.model_classes || []).length} recorded genre labels.`;
    modelMessage.classList.add("available");
    statusIndicator.classList.add("ready");
    statusIndicator.classList.remove("error");
    statusIndicator.lastChild.textContent = " Service ready";
    return;
  }

  badge.textContent = "Unavailable";
  badge.classList.remove("available");
  modelMessage.textContent =
    status.reason || "No v1 model is configured. Audio characteristics remain available.";
  modelMessage.classList.remove("available");
  statusIndicator.classList.remove("ready", "error");
  statusIndicator.lastChild.textContent = " Service ready · model unavailable";
}

function renderPrediction(payload) {
  const label = document.querySelector("#prediction-label");
  const note = document.querySelector("#prediction-note");
  const confidence = document.querySelector("#prediction-confidence");
  const alternativeSection = document.querySelector("#alternatives");
  const alternativeList = document.querySelector("#alternative-list");
  alternativeList.replaceChildren();

  if (!payload.prediction) {
    label.textContent = "Not available";
    note.textContent =
      payload.model_status.reason || "A v1 model is not available for classification.";
    confidence.textContent = "Not available";
    alternativeSection.hidden = true;
    return;
  }

  const prediction = payload.prediction;
  label.textContent = prediction.genre;
  note.textContent = "Predicted genre from the active model; not guaranteed ground truth.";
  confidence.textContent =
    typeof prediction.confidence === "number"
      ? `${(prediction.confidence * 100).toFixed(1)}% model probability`
      : "Not provided by this model";

  for (const item of prediction.alternatives || []) {
    const chip = document.createElement("span");
    chip.className = "alternative-chip";
    chip.textContent = `${item.genre} · ${(item.probability * 100).toFixed(1)}%`;
    alternativeList.append(chip);
  }
  alternativeSection.hidden = alternativeList.childElementCount === 0;
}

function renderCharacteristics(payload) {
  document.querySelector("#result-filename").textContent = payload.filename;
  document.querySelector("#duration-value").textContent =
    `${formatNumber(payload.duration_seconds, 1)} s`;
  document.querySelector("#sample-rate-value").textContent =
    `${Math.round(payload.sample_rate_hz / 1000)} kHz`;
  document.querySelector("#tempo-value").textContent =
    `${formatNumber(payload.characteristics.tempo_bpm, 1)} BPM`;

  const values = featureLabels
    .map(([key, title, unit]) => ({
      key,
      title,
      unit,
      value: payload.characteristics[key],
    }))
    .filter((item) => Number.isFinite(item.value));
  const max = Math.max(0, ...values.map((item) => Math.abs(item.value)));
  const bars = document.querySelector("#feature-bars");
  bars.replaceChildren();

  for (const item of values) {
    const row = document.createElement("div");
    row.className = "feature-bar-row";
    const label = document.createElement("span");
    label.className = "feature-bar-label";
    label.textContent = item.title;
    const track = document.createElement("span");
    track.className = "feature-bar-track";
    const fill = document.createElement("span");
    fill.className = "feature-bar-fill";
    fill.style.width = `${max ? Math.max(2, Math.abs(item.value) / max * 100) : 2}%`;
    track.append(fill);
    const number = document.createElement("span");
    number.className = "feature-bar-value";
    number.textContent = `${formatNumber(item.value)}${item.unit ? ` ${item.unit}` : ""}`;
    row.append(label, track, number);
    bars.append(row);
  }
}

function renderAnalysis(payload) {
  renderModelStatus(payload.model_status);
  renderPrediction(payload);
  renderCharacteristics(payload);
  results.hidden = false;
  downloadButton.disabled = false;
  setMessage(
    payload.prediction
      ? "Analysis complete."
      : "Audio analysis complete; genre prediction is unavailable without a v1 model.",
  );
  results.scrollIntoView({ behavior: "smooth", block: "start" });
}

function updateActiveNavigation(sectionId) {
  for (const link of navLinks.querySelectorAll(".nav-link")) {
    const active = link.hash === `#${sectionId}`;
    link.classList.toggle("active", active);
    if (active) {
      link.setAttribute("aria-current", "location");
    } else {
      link.removeAttribute("aria-current");
    }
  }
}

function setMobileNavigationOpen(open) {
  navLinks.classList.toggle("open", open);
  navToggle.setAttribute("aria-expanded", String(open));
  navToggle.setAttribute("aria-label", open ? "Close navigation" : "Open navigation");
}

async function checkServiceStatus() {
  try {
    const response = await fetch("/api/v1/status");
    if (!response.ok) {
      throw new Error(`Status request failed (${response.status}).`);
    }
    renderModelStatus(await response.json());
    statusIndicator.classList.remove("error");
  } catch (error) {
    statusIndicator.classList.add("error");
    statusIndicator.classList.remove("ready");
    statusIndicator.lastChild.textContent = " Service unavailable";
    document.querySelector("#model-badge").textContent = "Unavailable";
    document.querySelector("#model-message").textContent =
      error instanceof Error ? error.message : "The analysis service is unavailable.";
  }
}

function downloadAnalysisReport() {
  if (!currentAnalysis) {
    setMessage("Analyze an audio file before downloading a report.", true);
    return;
  }
  const link = document.createElement("a");
  let reportUrl = null;
  try {
    const report = {
      application: "ArtistPulse",
      version: "1.0",
      generated_at: new Date().toISOString(),
      analysis: currentAnalysis,
    };
    const blob = new Blob([`${JSON.stringify(report, null, 2)}\n`], {
      type: "application/json",
    });
    reportUrl = URL.createObjectURL(blob);
    const safeName = (currentAnalysis.filename || "audio")
      .replace(/\.[^.]+$/, "")
      .replace(/[^a-z0-9_-]+/gi, "_")
      .replace(/^_+|_+$/g, "")
      .slice(0, 80) || "audio";
    link.href = reportUrl;
    link.download = `artistpulse_${safeName}_analysis.json`;
    link.style.position = "fixed";
    link.style.left = "-10000px";
    link.tabIndex = -1;
    link.setAttribute("aria-hidden", "true");
    document.body.append(link);
    link.click();
    window.setTimeout(() => URL.revokeObjectURL(reportUrl), 1000);
  } catch (error) {
    if (reportUrl) {
      URL.revokeObjectURL(reportUrl);
    }
    const detail = error instanceof Error ? ` ${error.message}` : "";
    setMessage(`Report download failed.${detail}`, true);
  } finally {
    link.remove();
  }
}

input.addEventListener("change", () => setSelectedFile(input.files?.[0] || null));

for (const eventName of ["dragenter", "dragover"]) {
  dropZone.addEventListener(eventName, (event) => {
    event.preventDefault();
    dropZone.classList.add("drag-over");
  });
}
for (const eventName of ["dragleave", "drop"]) {
  dropZone.addEventListener(eventName, (event) => {
    event.preventDefault();
    dropZone.classList.remove("drag-over");
  });
}
dropZone.addEventListener("drop", (event) => {
  const file = event.dataTransfer?.files?.[0];
  if (file) {
    setSelectedFile(file);
  }
});

audio.addEventListener("loadedmetadata", () => {
  if (!Number.isFinite(audio.duration)) {
    waveformMessage.textContent = "Playback duration could not be read from this file.";
    return;
  }
  seekControl.disabled = false;
  waveform.setAttribute("aria-disabled", "false");
  waveform.tabIndex = 0;
  updatePlaybackPosition();
});
audio.addEventListener("timeupdate", updatePlaybackPosition);
audio.addEventListener("durationchange", updatePlaybackPosition);
audio.addEventListener("play", () => {
  playToggle.textContent = "Pause";
});
audio.addEventListener("pause", () => {
  playToggle.textContent = "Play";
});
audio.addEventListener("ended", () => {
  playToggle.textContent = "Play";
});
audio.addEventListener("error", () => {
  if (currentFile) {
    waveformMessage.textContent =
      "Browser playback is unavailable for this file; server analysis may still work.";
  }
});

playToggle.addEventListener("click", () => {
  if (audio.paused) {
    audio.play().catch(() => {
      waveformMessage.textContent =
        "Playback could not start in this browser. You can still submit the file for analysis.";
    });
  } else {
    audio.pause();
  }
});

stopPlayback.addEventListener("click", () => {
  audio.pause();
  audio.currentTime = 0;
  updatePlaybackPosition();
});

seekControl.addEventListener("input", () => {
  if (Number.isFinite(audio.duration) && audio.duration > 0) {
    audio.currentTime = (Number(seekControl.value) / 100) * audio.duration;
    updatePlaybackPosition();
  }
});

volumeControl.addEventListener("input", () => {
  audio.volume = Number(volumeControl.value);
});

waveform.addEventListener("pointerdown", (event) => {
  if (!Number.isFinite(audio.duration) || audio.duration <= 0) {
    return;
  }
  const bounds = waveform.getBoundingClientRect();
  const progress = Math.max(0, Math.min(1, (event.clientX - bounds.left) / bounds.width));
  audio.currentTime = progress * audio.duration;
  updatePlaybackPosition();
});

waveform.addEventListener("keydown", (event) => {
  if (!Number.isFinite(audio.duration) || audio.duration <= 0) {
    return;
  }
  let nextTime;
  if (event.key === "ArrowRight" || event.key === "ArrowUp") {
    nextTime = audio.currentTime + 5;
  } else if (event.key === "ArrowLeft" || event.key === "ArrowDown") {
    nextTime = audio.currentTime - 5;
  } else if (event.key === "Home") {
    nextTime = 0;
  } else if (event.key === "End") {
    nextTime = audio.duration;
  } else {
    return;
  }
  event.preventDefault();
  audio.currentTime = Math.max(0, Math.min(audio.duration, nextTime));
  updatePlaybackPosition();
});

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  if (!currentFile) {
    setMessage("Choose a supported audio file first.", true);
    return;
  }

  const file = currentFile;
  const generation = ++analysisGeneration;
  analysisController = new AbortController();
  const { signal } = analysisController;
  const formData = new FormData();
  formData.append("file", file);
  button.disabled = true;
  button.classList.add("loading");
  button.setAttribute("aria-busy", "true");
  setMessage("Analyzing audio…");

  try {
    const response = await fetch("/api/v1/analyze", {
      method: "POST",
      body: formData,
      signal,
    });
    const payload = await response.json();
    if (generation !== analysisGeneration) {
      return;
    }
    if (!response.ok) {
      throw new Error(payload.detail || `Analysis failed (${response.status}).`);
    }
    currentAnalysis = payload;
    renderAnalysis(payload);
  } catch (error) {
    if (generation === analysisGeneration && error.name !== "AbortError") {
      setMessage(
        error instanceof Error ? error.message : "Audio analysis failed.",
        true,
      );
    }
  } finally {
    if (generation === analysisGeneration) {
      analysisController = null;
      button.classList.remove("loading");
      button.removeAttribute("aria-busy");
      button.disabled = !currentFile;
    }
  }
});

resetButton.addEventListener("click", () => {
  cancelAnalysis();
  input.value = "";
  dropZone.classList.remove("drag-over");
  selection.textContent = "No file selected";
  currentFile = null;
  clearResults();
  clearPreview();
  button.disabled = true;
  button.classList.remove("loading");
  button.removeAttribute("aria-busy");
  setMessage("Select a file to begin.");
});

downloadButton.addEventListener("click", downloadAnalysisReport);

navToggle.addEventListener("click", () => {
  setMobileNavigationOpen(navToggle.getAttribute("aria-expanded") !== "true");
});

navLinks.addEventListener("click", (event) => {
  const link = event.target.closest(".nav-link");
  if (link) {
    updateActiveNavigation(link.hash.slice(1));
    setMobileNavigationOpen(false);
  }
});

window.addEventListener("hashchange", () => {
  const targetId = window.location.hash.slice(1);
  if (targetId) {
    updateActiveNavigation(targetId);
  }
});

const sectionObserver = new IntersectionObserver(
  (entries) => {
    const visible = entries
      .filter((entry) => entry.isIntersecting)
      .sort((left, right) => right.intersectionRatio - left.intersectionRatio);
    if (visible[0]) {
      updateActiveNavigation(visible[0].target.id);
    }
  },
  { rootMargin: "-15% 0px -65% 0px", threshold: [0, 0.15, 0.35, 0.6] },
);
sectionObserver.observe(document.querySelector("#analyze"));
sectionObserver.observe(document.querySelector("#modules"));

document.querySelector("#help-button").addEventListener("click", () => {
  helpDialog.showModal();
});
for (const id of ["help-close", "help-done"]) {
  document.querySelector(`#${id}`).addEventListener("click", () => helpDialog.close());
}
helpDialog.addEventListener("click", (event) => {
  if (event.target === helpDialog) {
    helpDialog.close();
  }
});
document.addEventListener("keydown", (event) => {
  if (event.key === "Escape" && helpDialog.open) {
    helpDialog.close();
  }
});

if (typeof ResizeObserver !== "undefined") {
  new ResizeObserver(drawWaveform).observe(waveform);
}
window.addEventListener("resize", drawWaveform);
window.addEventListener("pagehide", () => {
  cancelAnalysis();
  releaseAudioUrl();
});

checkServiceStatus();
