# ArtistPulse – AI-Powered Music Intelligence

**Understand your sound. Discover your musical identity.**

ArtistPulse is an ML-focused music intelligence project that explores how machine learning and digital signal processing can help analyze music, identify audio patterns, and uncover meaningful insights about sound.

The project combines audio feature extraction, genre classification research, multi-label music tagging, similarity analysis, artist pattern discovery, and explainable AI.

> **Current status:** The v1 application foundation is implemented. Audio uploads, signal-derived analysis, and the responsive web interface are available. Advanced ML capabilities are being developed separately and will only be enabled when suitable models and authorized data are available.

---

## Table of Contents

- [Project Overview](#project-overview)
- [Key Capabilities](#key-capabilities)
- [Technology Stack](#technology-stack)
- [Project Structure](#project-structure)
- [Environment Setup](#environment-setup)
- [Running the Application](#running-the-application)
- [API Endpoints](#api-endpoints)
- [Machine Learning Pipeline](#machine-learning-pipeline)
- [Dataset Sources and Licensing](#dataset-sources-and-licensing)
- [Research and Experimentation](#research-and-experimentation)
- [Testing](#testing)
- [Current Limitations](#current-limitations)
- [Future Development](#future-development)

---

## Project Overview

ArtistPulse aims to build an intelligent music analysis system that goes beyond basic audio playback.

It investigates musical characteristics through digital signal processing and machine learning, with the goal of helping independent artists better understand their sound and explore patterns in their music.

The system is designed around the following workflow:

1. Upload an audio track.
2. Decode and preprocess the audio.
3. Extract numerical audio features.
4. Analyze signal-derived characteristics.
5. Apply compatible ML models when available.
6. Present interpretable results through a web interface.

The project prioritizes reproducibility, artist-aware evaluation, transparent model limitations, and responsible dataset usage.

## Key Capabilities

### Implemented foundation

- Audio upload and validation.
- WAV, MP3, FLAC, and OGG support.
- Audio preprocessing at 22.05 kHz mono.
- Analysis limited to a maximum of 30 seconds.
- Extraction of 75 numerical audio features.
- Signal-derived audio characteristics.
- Responsive web interface.
- Audio playback, waveform interaction, and report download.
- FastAPI backend with health and status endpoints.
- Explicit handling of unavailable ML predictions.

### Planned ML capabilities

| Capability | Purpose |
|---|---|
| Genre classification | Predict musical genres using a trained model |
| Mood and theme tagging | Explore multiple emotional and thematic tags |
| Audio similarity | Retrieve tracks with similar audio characteristics |
| Artist pattern clustering | Discover patterns across artists and tracks |
| Explainable AI | Explain model outputs and influential features |

These advanced capabilities will be activated only after their corresponding models, evaluation procedures, and data requirements are satisfied.

---

## Technology Stack

| Area | Technologies |
|---|---|
| Programming language | Python 3.12 |
| Audio processing | Librosa, FFmpeg, NumPy |
| Data analysis | Pandas, NumPy |
| Machine learning | Scikit-learn |
| Backend | FastAPI, Pydantic |
| Frontend | HTML, CSS, JavaScript |
| Testing | Pytest |
| Development environment | Windows, VS Code |

---

## Project Structure

```text
ArtistPulse/
│
├── configs/
│   ├── config.yaml
│   └── genres_v1.yaml
│
├── data/
│   ├── raw/
│   ├── processed/
│   └── manifests/
│
├── experiments/
│
├── models/
│   └── v1/
│
├── reports/
│   ├── week1/
│   ├── week3/
│   └── week4/
│
├── scripts/
│   ├── download_metadata.py
│   ├── run_eda.py
│   ├── run_genre_baselines.py
│   ├── compare_genre_models.py
│   ├── tune_genre_models.py
│   ├── explain_genre_models.py
│   ├── evaluate_final_genre_model.py
│   └── predict_genre.py
│
├── src/
│   └── artistpulse/
│       ├── analysis/
│       ├── api/
│       ├── features/
│       ├── modeling/
│       ├── preprocessing/
│       └── utils/
│
├── tests/
│
├── web/
│   ├── index.html
│   ├── styles.css
│   └── app.js
│
├── tools/
│   └── ffmpeg/
│
├── .gitignore
├── pyproject.toml
└── README.md
```

*The structure above describes the main project areas; individual files may change as development progresses.*

---

## Environment Setup

### Requirements

- Windows 10/11
- Python 3.12.10
- Git
- FFmpeg

### 1. Clone the repository

```powershell
git clone https://github.com/Rithanya77-05/itunes_popularity.git
cd itunes_popularity
```

### 2. Create and activate a virtual environment

```powershell
py -3.12 -m venv .venv
```

```powershell
.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

Install the staged research dependencies:

```powershell
python -m pip install -r requirements-stage1.txt
python -m pip install -r requirements-stage2.txt
```

Install the application dependencies:

```powershell
python -m pip install -e ".[app]"
```

For development and testing:

```powershell
python -m pip install -e ".[app,test-app]"
```

### 4. FFmpeg configuration

A portable FFmpeg installation is maintained at:

```text
tools/ffmpeg/bin
```

ArtistPulse utilities configure the process-local `PATH` when required. A global Windows `PATH` modification is not necessary.

---

## Running the Application

From the project root, start the FastAPI server:

```powershell
python -m uvicorn artistpulse.api.app:app --host 127.0.0.1 --port 8000
```

Open the application in your browser:

**http://127.0.0.1:8000**

Interactive API documentation:

**http://127.0.0.1:8000/docs**

### Audio upload policy

| Setting | Configuration |
|---|---|
| Supported formats | WAV, MP3, FLAC, OGG |
| Maximum upload size | 25 MB |
| Processing sample rate | 22,050 Hz |
| Audio channels | Mono |
| Maximum analysis duration | 30 seconds |
| Temporary uploads | Discarded after processing |

---

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/v1/health` | Checks service liveness |
| GET | `/api/v1/status` | Reports model readiness and upload policy |
| POST | `/api/v1/analyze` | Accepts an audio file and returns analysis results |

The analysis endpoint returns extracted audio features and signal-derived characteristics. Genre prediction remains unavailable when a compatible model is not configured.

---

## Machine Learning Pipeline

### Audio feature extraction

ArtistPulse currently uses a 75-feature audio representation built from:

- Mel-Frequency Cepstral Coefficients (MFCC)
- Chroma features
- Spectral centroid
- Spectral bandwidth
- Spectral rolloff
- Spectral contrast
- Root Mean Square (RMS) energy
- Zero-Crossing Rate (ZCR)
- Tempo

These features provide numerical descriptions of different aspects of an audio signal.

### Genre classification research

The historical Week 3 benchmark uses:

```text
StandardScaler → RBF Support Vector Classifier
```

The model was evaluated using artist-aware train, validation, and test partitions to reduce artist leakage.

**Historical held-out test accuracy: 44.29%**

This result belongs to the historical eight-class benchmark. It is not a performance claim for the v1 application or a newly trained model.

The selected SVC configuration does not expose class probabilities, so its inference output contains predicted genres without fabricated confidence scores.

### v1 model configuration

The application expects compatible model artifacts at:

```text
models/v1/
├── genre_classifier.joblib
└── genre_classifier_metadata.json
```

The metadata must declare:

- Exact class names.
- Ordered feature columns.
- Feature count.
- Probability availability.

The model loader validates these declarations before using the model.

The ten labels in `configs/genres_v1.yaml` represent a proposed configuration, not ten successfully trained or validated classes.

---

## Dataset Sources and Licensing

ArtistPulse uses publicly available music datasets for research and experimentation. Dataset availability does not automatically grant permission to download, redistribute, or use every audio recording for machine learning.

### 1. Free Music Archive (FMA)

- Official repository: https://github.com/mdeff/fma
- Metadata source: https://os.unil.cloud.switch.ch/fma/fma_metadata.zip
- Audio source: https://os.unil.cloud.switch.ch/fma/fma_small.zip

**Dataset characteristics**

- FMA Small contains 8,000 audio tracks.
- Tracks are approximately 30 seconds long.
- The benchmark contains eight balanced genres.
- The complete FMA metadata covers 106,574 tracks.

**Licensing**

- Repository code: MIT.
- Metadata: CC BY 4.0.
- Individual audio recordings retain their respective licenses.

Audio licensing must be reviewed at the individual-track level. Audio files are not redistributed through this repository.

### 2. MTG-Jamendo

- Official repository: https://github.com/MTG/mtg-jamendo-dataset
- Metadata: https://github.com/MTG/mtg-jamendo-dataset

**Research reference**

Bogdanov, D., Won, M., Tovstogan, P., Porter, A., & Serra, X. (2019). *The MTG-Jamendo Dataset for Automatic Music Tagging*. ICML 2019 Workshop.

**Licensing**

- Repository code: Apache 2.0.
- Metadata: CC BY-NC-SA 4.0.
- Audio recordings have individual Creative Commons licenses and are subject to their applicable terms.

The dataset's non-commercial research and academic restrictions must be respected. Individual audio permissions and intended ML-use scope require review before training.

### Data handling principles

- Do not redistribute copyrighted or restricted audio.
- Do not assume that metadata licensing also licenses audio recordings.
- Preserve source attribution and license provenance.
- Keep restricted and unverified recordings out of new training datasets.
- Do not claim training authorization without documented evidence.

---

## Research and Experimentation

### Week 1 – Dataset exploration

The initial research examined FMA and MTG-Jamendo metadata, including genre distributions, artist distributions, tag imbalance, and artist-aware data partitioning.

Key observations included:

- FMA Small contains eight balanced genres with 1,000 tracks per genre.
- Artist-aware splitting is important to avoid leakage between training and evaluation.
- MTG-Jamendo mood/theme tags have substantial class imbalance.
- User-generated tags can be noisy and should not be treated as perfectly reliable ground truth.

### Week 3 – Genre classification

The genre classification experiments included:

1. Baseline model development.
2. Model comparison.
3. Controlled hyperparameter tuning.
4. Model explainability.
5. Final held-out evaluation.

The final evaluation is recorded in:

```text
reports/week3/final_model_report.md
```

The held-out test set must not be repeatedly used for model tuning.

### Reproducing Week 1

Download and verify metadata:

```powershell
python scripts/download_metadata.py
```

Run metadata exploration and generate reports:

```powershell
python scripts/run_eda.py
```

### Reproducing Week 3

Run the experiments in the following order on a clean output tree:

```powershell
python scripts/run_genre_baselines.py
python scripts/compare_genre_models.py
python scripts/tune_genre_models.py
python scripts/explain_genre_models.py
python scripts/evaluate_final_genre_model.py
```

**Important:** Existing experiment results are protected against accidental overwriting. The final held-out evaluation is a one-time benchmark, not a tuning target.

### Genre prediction from a feature CSV

The prediction script accepts a CSV containing the same 75 features in the trained order.

```powershell
python scripts/predict_genre.py `
    --input reports/week3/sample_genre_features.csv `
    --output reports/week3/predictions_from_cli.csv
```

The script validates the feature columns and rejects missing, extra, non-numeric, or incorrectly ordered features.

---

## Testing

Run the complete test suite:

```powershell
python -m pytest -q
```

For verbose output:

```powershell
python -m pytest -v
```

The test suite covers audio preprocessing, feature extraction, model inference, API behavior, metadata validation, licensing checks, and audio insight calculations.

---

## Current Limitations

ArtistPulse is under active development.

- A compatible, rights-authorized v1 genre model is not currently available.
- The historical Week 3 model is not automatically loaded by the v1 application.
- The ten configured genre labels are provisional.
- Mood/theme prediction is not yet an active validated ML capability.
- Similar-track retrieval and artist clustering are planned.
- Audio descriptors should not be interpreted as definitive mood, genre, instrument, key, or chord recognition.
- Model performance must be evaluated using appropriate artist-aware partitions.

The application reports unavailable capabilities explicitly rather than generating unsupported predictions.

---

## Future Development

Planned development includes:

1. Integrating deterministic audio insights into the analysis API.
2. Expanding interpretable audio analysis.
3. Developing a validated multi-label mood/theme pipeline.
4. Building a rights-compliant genre classification model.
5. Implementing audio similarity retrieval.
6. Exploring artist-level clustering and pattern discovery.
7. Expanding per-track explainability.
8. Improving the application experience and deployment readiness.

---

## Project Goal

ArtistPulse aims to make music analysis more understandable and useful for independent artists by combining machine learning, audio signal processing, and explainable insights.

**Understand your sound. Discover your musical identity.**
