# FMA Metadata EDA Report (Week 1)

## 1. Full FMA vs. FMA Small Scope
- **Full `tracks.csv` total tracks:** 106,574
- **Genre hierarchy (`genres.csv`):** 163 total genres (16 top-level genres).
- **FMA Small (`set__subset == 'small'`):** 8,000 tracks across 8 top-level genres (1,000 tracks per genre).

## 2. Artist Distribution & Concentration
- **Unique artists:** 2,309 across 2,464 albums.
- **Tracks per artist:** min=1, median=1.0, mean=3.46, max=208.
- **Single-track artists:** 1,198 | **Multi-genre artists:** 84.

## 3. Data Quality
- **Duplicate `track_id`:** 0
- **Duplicate `(artist_id, title)` rows:** 135
- **Missing values:** `{'track_id': 0, 'artist_id': 0, 'artist_name': 0, 'album_id': 0, 'genre_top': 0, 'duration_sec': 0, 'split_official': 0, 'license': 5, 'title': 0}`

## 4. Artist-Aware Split Feasibility
- **Official FMA `set__split` (`training`=6400, `validation`=800, `test`=800):**
  - Artist overlap: train∩val=0, train∩test=0, val∩test=0.
- **5-Fold `StratifiedGroupKFold` (grouped by `artist_id`):**
  - Feasible: `True` | Artist overlap: `0`
  - Fold sizes: `[1609, 1598, 1598, 1598, 1597]` | Max genre proportion deviation: `0.0049`