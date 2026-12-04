# ArtistPulse – AI-Powered Music Intelligence

An ML-focused music intelligence pipeline for analyzing audio characteristics, classifying genres, multi-label mood/theme tagging, audio similarity retrieval, artist pattern clustering, and explainable AI.

---

## Environment & Setup (Windows / Python 3.12.10)

1. Activate the isolated virtual environment:
   ```powershell
   D:\music\.venv\Scripts\Activate.ps1
   ```
2. Install staged dependencies:
   ```powershell
   D:\music\.venv\Scripts\python.exe -m pip install -r D:\music\requirements-stage1.txt
   D:\music\.venv\Scripts\python.exe -m pip install -r D:\music\requirements-stage2.txt
   ```
3. Portable FFmpeg is located in `D:\music\tools\ffmpeg\bin` and is added to the process-local `PATH` automatically by ArtistPulse utilities (no global Windows `PATH` changes).

---

## Dataset Sources, Licensing & Attribution

### 1. FMA (Free Music Archive)
* **Official Repository:** https://github.com/mdeff/fma
* **Metadata Source:** `https://os.unil.cloud.switch.ch/fma/fma_metadata.zip` (`358,412,441` bytes, SHA-1: `f0df49ffe5f2a6008d7dc83c6915b31835dfe733`)
* **Audio Source (Week 2+):** `https://os.unil.cloud.switch.ch/fma/fma_small.zip` (8,000 tracks, 30s clips, 8 balanced genres)
* **Licensing:** Code is MIT; metadata is CC-BY 4.0; individual audio tracks retain their artists' Creative Commons licenses. Do not redistribute audio files.

### 2. MTG-Jamendo Dataset (Mood/Theme Subset)
* **Official Repository:** https://github.com/MTG/mtg-jamendo-dataset
* **Metadata Source:** `https://raw.githubusercontent.com/MTG/mtg-jamendo-dataset/master/data/autotagging_moodtheme.tsv` (`1,831,540` bytes)
* **Citation:** Bogdanov, D., Won, M., Tovstogan, P., Porter, A., & Serra, X. (2019). *The MTG-Jamendo Dataset for Automatic Music Tagging*. ICML 2019 Workshop.
* **Licensing:** Repository code is Apache 2.0; metadata is CC BY-NC-SA 4.0; audio files are Creative Commons and restricted **solely to non-commercial research and academic use**.

---

## Week 1 Findings Summary

* **FMA Small:** `8,000` tracks (from `106,574` total in `tracks.csv`; `163` total genres / `16` top-level in `genres.csv`), evenly balanced across `8` genres (`1,000` each), `2,309` artists (`1` to `208` tracks/artist, median `1.0`). Both the official `set__split` (`6,400 / 800 / 800`) and 5-fold `StratifiedGroupKFold` achieve **0 artist overlap** across partitions.
* **MTG-Jamendo Mood/Theme:** `18,486` tracks, `59` mood/theme tags (`1` to `8` tags/track, median `1.0`), `1,533` artists (`1` to `378` tracks/artist, median `4.0`). Strong long-tail class imbalance (`1,657` tracks for `happy` down to `119` for `fast`; `24` tags have >=500 tracks and `41` tags have >=300 tracks). Uploader tags are weak/noisy labels.

---

## Reproducing Week 1

```powershell
# 1. Download & verify metadata
D:\music\.venv\Scripts\python.exe D:\music\scripts\download_metadata.py

# 2. Run metadata EDA, validation manifests, plots, and reports
D:\music\.venv\Scripts\python.exe D:\music\scripts\run_eda.py

# 3. Run unit tests
D:\music\.venv\Scripts\python.exe -m pytest -v
```

---

## Week 3: Genre Classification

The Week 3 pipeline uses the existing 75 audio features and official artist-aware
train/validation/test splits. The selected model is a `StandardScaler → RBF SVC`
pipeline. The final held-out test score is recorded once in
`reports/week3/final_model_report.md`; do not rerun final evaluation to tune against
that test set. Experiment scripts refuse to overwrite existing results.

On a clean output tree, reproduce the baseline, model comparison, controlled tuning,
explainability, and one-time final evaluation in order:

```powershell
D:\music\.venv\Scripts\python.exe D:\music\scripts\run_genre_baselines.py
D:\music\.venv\Scripts\python.exe D:\music\scripts\compare_genre_models.py
D:\music\.venv\Scripts\python.exe D:\music\scripts\tune_genre_models.py
D:\music\.venv\Scripts\python.exe D:\music\scripts\explain_genre_models.py
D:\music\.venv\Scripts\python.exe D:\music\scripts\evaluate_final_genre_model.py
```

Predict genres from a CSV containing the same 75 features in the trained order.
`track_id` is optional; the CLI rejects missing, extra, non-numeric, or reordered
feature columns.

```powershell
D:\music\.venv\Scripts\python.exe D:\music\scripts\predict_genre.py `
  --input D:\music\reports\week3\sample_genre_features.csv `
  --output D:\music\reports\week3\predictions_from_cli.csv
```

The selected RBF SVC does not expose class probabilities in this configuration, so
inference returns predicted genres only.

---

## ArtistPulse v1 application foundation

The v1 foundation adds a responsive browser interface and a FastAPI audio-analysis
service. It uses the existing 22.05 kHz mono preprocessing and 75-feature audio
pipeline. WAV, MP3, FLAC, and OGG uploads are accepted up to 25 MB; at most 30 seconds
are analyzed. Temporary uploads are discarded after the request.

The ten configurable target labels are in `configs/genres_v1.yaml`. This is a
proposed label schema, **not evidence that ten training classes or authorized
training data are available**. Stage 1.8 reports zero candidate tracks authorized
for new training. The Week 3 eight-class benchmark remains historical and is not
silently loaded by the v1 application.

Until a compatible, rights-authorized v1 model and metadata exist, the application
still returns signal-derived audio characteristics and explicitly reports genre
prediction as unavailable. It never substitutes a hardcoded prediction. Mood,
similar-track, artist-discovery, and per-track explanation modules remain inactive
until implemented using suitable data and model outputs.

### Install and run the application

From the project root in PowerShell:

```powershell
D:\music\.venv\Scripts\python.exe -m pip install -e ".[app]"
D:\music\.venv\Scripts\python.exe -m uvicorn artistpulse.api.app:app --host 127.0.0.1 --port 8000
```

Open `http://127.0.0.1:8000`. The API provides:

- `GET /api/v1/health` for service liveness.
- `GET /api/v1/status` for model readiness and upload policy.
- `POST /api/v1/analyze` with a multipart `file` field for audio analysis.

Interactive API documentation is at `http://127.0.0.1:8000/docs`.

Run the API and existing tests with the optional test dependency:

```powershell
D:\music\.venv\Scripts\python.exe -m pip install -e ".[app,test-app]"
D:\music\.venv\Scripts\python.exe -m pytest -q
```

The configured v1 model paths are `models/v1/genre_classifier.joblib` and
`models/v1/genre_classifier_metadata.json`. The model must record its exact
`class_names`, ordered `feature_columns`, `feature_count`, and probability
availability. The model loader validates those declarations against the artifact.
Do not add unauthorized audio, derived features, or model weights.
