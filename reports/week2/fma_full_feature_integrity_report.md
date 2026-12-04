# Full FMA Feature Extraction Integrity Report

- Generated (UTC): 2026-11-28T09:30:57.376607+00:00
- Tracks in active selection: 2997
- Successful: 2996 | failed: 1
- Feature dimensions: 75 per track
- Runtime: 1145.44 s total; 0.382 s per attempted track
- Processing: sequential (one worker); local audio only; no source files modified.

## Preflight and split integrity

- Missing selected audio files: 0
- Invalid IDs excluded: 99134, 108925, 133297
- Train/validation/test counts: {'train': 2139, 'val': 429, 'test': 429}
- Artist overlap counts: {'train_val': 0, 'train_test': 0, 'val_test': 0}
- Split feature rows match metadata IDs and genres: {'train': True, 'val': True, 'test': True}

## Feature validity

- Feature definitions and preprocessing match the verified 100-track pilot.
- Feature set: MFCC, chroma, spectral centroid/bandwidth/rolloff/contrast, RMS, ZCR, and tempo.
- Unique track IDs: 2997
- Successful rows complete and finite: True
- Successful rows with missing feature values: 0
- Successful rows with infinite feature values: 0
- Failed IDs: 107535

## Genre distribution

| Genre | Tracks |
|:--|--:|
| Electronic | 374 |
| Experimental | 374 |
| Folk | 375 |
| Hip-Hop | 375 |
| Instrumental | 375 |
| International | 375 |
| Pop | 375 |
| Rock | 374 |

## Tempo investigation

- Librosa version: 1.0.1.
- Unique BPM values: 30 of 2996 successful tracks.
- Range: 45.333–215.332; median 123.047, mean 122.425 BPM.
- Estimator: mean-aggregated 8-second tempogram, default prior centered at 120 BPM; no fallback.
- BPM grid: `Integer tempogram lag bins; BPM = 60 * sample_rate / (hop_length * lag_frames).`
- Integer-lag mapping maximum deviation: 7.11e-15 lag frames.
- Interpretation: Repeated values arise from selecting among discrete integer tempogram lags, with the default prior favoring tempos near 120 BPM; this implementation has no fallback tempo. These are signal-derived estimates, not unquantized BPM measurements, and a single global estimate cannot resolve all half/double-tempo ambiguities.

| BPM range | Tracks |
|:--|--:|
| <60 | 2 |
| 60-<90 | 164 |
| 90-<120 | 1274 |
| 120-<150 | 1175 |
| 150-<180 | 367 |
| 180-<210 | 13 |
| >=210 | 1 |

Most common values:

- 123.046875 BPM: 403 tracks
- 117.453835 BPM: 379 tracks
- 129.199219 BPM: 321 tracks
- 135.999178 BPM: 239 tracks
- 112.347147 BPM: 229 tracks
- 143.554688 BPM: 212 tracks
- 107.666016 BPM: 175 tracks
- 99.384014 BPM: 159 tracks
- 151.999081 BPM: 152 tracks
- 161.499023 BPM: 125 tracks

No model training or Week 3 processing was performed.
