# FMA 100-Track Feature Pilot

- Generated (UTC): 2026-11-28T09:00:49.935858+00:00
- Attempted: 100 | succeeded: 100 | failed: 0
- Runtime: 29.95 s total; 0.299 s per attempted track
- Selection: seed 42, balanced across all eight genres
- Preprocessing: mono, 22050 Hz, peak-normalized, up to 30 seconds; originals unchanged

## Genre counts

- Electronic: 13
- Experimental: 12
- Folk: 12
- Hip-Hop: 13
- Instrumental: 13
- International: 12
- Pop: 13
- Rock: 12

## Feature calculations

- MFCC: 13 coefficients; per-track mean and standard deviation across frames.
- Chroma STFT: 12 pitch classes; per-track mean and standard deviation.
- Spectral centroid, bandwidth, and rolloff: frame-wise mean and standard deviation.
- Spectral contrast: seven bands (six contrast bands plus high-frequency band); mean and standard deviation.
- RMS energy and zero-crossing rate: frame-wise mean and standard deviation.
- Tempo: first global tempo estimate returned by Librosa, in BPM.
- FFT: `n_fft=2048`, `hop_length=512`.

## Validation

- attempted_exactly_100: True
- no_duplicate_track_ids: True
- all_eight_genres_represented: True
- balanced_genre_allocation: True
- seed_42_selection_reproducible: True
- all_audio_paths_present: True
- expected_feature_count: 75
- actual_feature_count: 75
- feature_dimensions_valid: True
- successful_feature_values_complete: True
- successful_feature_values_finite: True
- failed_tracks_have_error_messages: True

## Sample rows

| track_id | genre_top | extraction_status | mfcc_1_mean | chroma_1_mean | spectral_centroid_mean | tempo_bpm |
| --- | --- | --- | --- | --- | --- | --- |
| 1544 | Folk | success | -245.462 | 0.138267 | 1610.28 | 123.047 |
| 3896 | International | success | -87.7247 | 0.378202 | 1636.65 | 123.047 |
| 6394 | International | success | -95.5139 | 0.421466 | 1822.86 | 123.047 |
| 9888 | Folk | success | -106.272 | 0.296078 | 1299.87 | 117.454 |
| 10521 | Experimental | success | -118.866 | 0.31185 | 2553.77 | 123.047 |

## Feature columns

`mfcc_1_mean`, `mfcc_1_std`, `mfcc_2_mean`, `mfcc_2_std`, `mfcc_3_mean`, `mfcc_3_std`, `mfcc_4_mean`, `mfcc_4_std`, `mfcc_5_mean`, `mfcc_5_std`, `mfcc_6_mean`, `mfcc_6_std`, `mfcc_7_mean`, `mfcc_7_std`, `mfcc_8_mean`, `mfcc_8_std`, `mfcc_9_mean`, `mfcc_9_std`, `mfcc_10_mean`, `mfcc_10_std`, `mfcc_11_mean`, `mfcc_11_std`, `mfcc_12_mean`, `mfcc_12_std`, `mfcc_13_mean`, `mfcc_13_std`, `chroma_1_mean`, `chroma_1_std`, `chroma_2_mean`, `chroma_2_std`, `chroma_3_mean`, `chroma_3_std`, `chroma_4_mean`, `chroma_4_std`, `chroma_5_mean`, `chroma_5_std`, `chroma_6_mean`, `chroma_6_std`, `chroma_7_mean`, `chroma_7_std`, `chroma_8_mean`, `chroma_8_std`, `chroma_9_mean`, `chroma_9_std`, `chroma_10_mean`, `chroma_10_std`, `chroma_11_mean`, `chroma_11_std`, `chroma_12_mean`, `chroma_12_std`, `spectral_centroid_mean`, `spectral_centroid_std`, `spectral_bandwidth_mean`, `spectral_bandwidth_std`, `spectral_rolloff_mean`, `spectral_rolloff_std`, `spectral_contrast_1_mean`, `spectral_contrast_1_std`, `spectral_contrast_2_mean`, `spectral_contrast_2_std`, `spectral_contrast_3_mean`, `spectral_contrast_3_std`, `spectral_contrast_4_mean`, `spectral_contrast_4_std`, `spectral_contrast_5_mean`, `spectral_contrast_5_std`, `spectral_contrast_6_mean`, `spectral_contrast_6_std`, `spectral_contrast_7_mean`, `spectral_contrast_7_std`, `rms_mean`, `rms_std`, `zcr_mean`, `zcr_std`, `tempo_bpm`

No feature extraction beyond this 100-track pilot and no model training were run.
