# Week 1 Stage 2 — Metadata Acquisition & EDA Report

## 1. FMA Small Metadata Findings (Observed)
- **Tracks:** 8000
- **Genres:** 8 ({'Hip-Hop': 1000, 'Pop': 1000, 'Folk': 1000, 'Experimental': 1000, 'Rock': 1000, 'International': 1000, 'Electronic': 1000, 'Instrumental': 1000})
- **Artists:** 2309 (tracks/artist: min=1, median=1.0, mean=3.46, max=208)
- **Single-track artists:** 1198 | **Multi-genre artists:** 84
- **Duplicate track_ids:** 0 | **Duplicate (artist_id, title) rows:** 135
- **Missing values:** {'track_id': 0, 'artist_id': 0, 'artist_name': 0, 'album_id': 0, 'genre_top': 0, 'duration_sec': 0, 'split_official': 0, 'license': 5, 'title': 0}
- **Duration (sec):** min=60.0, median=215.0, max=600.0

### FMA Small Artist-Aware Split (`StratifiedGroupKFold`, k=5)
- **Feasible:** True
- **Artist overlap across folds:** 0
- **Fold sizes:** [1609, 1598, 1598, 1598, 1597]
- **Max genre proportion deviation:** 0.0049
- **Notes:** Zero artist overlap across 5 folds. Max genre proportion deviation from uniform (0.125): 0.0049. Note: 84 artists span >1 genre, and prolific artists cause mild fold-size variance (min=1597, max=1609).

## 2. MTG-Jamendo Mood/Theme Metadata Findings (Observed)
- **Tracks:** 18486
- **Unique mood/theme tags:** 59
- **Artists:** 1533 (tracks/artist: min=1, median=4.0, mean=12.06, max=378)
- **Tags per track:** min=1, median=1.0, mean=1.76, max=8
- **Tag count range:** max=1657 (mood/theme---happy), min=119 (mood/theme---fast)
- **Duration (sec):** min=30.0, median=202.9, max=3931.3

## 3. Generated Figures
- `reports/figures/fma_genre_distribution.png`
- `reports/figures/fma_tracks_per_artist.png`
- `reports/figures/fma_sgkf_fold_balance.png`
- `reports/figures/jamendo_top_tags.png`
- `reports/figures/jamendo_tags_per_track_and_artist.png`
- `reports/figures/jamendo_tag_cooccurrence.png`