# MTG-Jamendo Mood/Theme Metadata EDA Report (Week 1)

## 1. Full Dataset vs. Mood/Theme Subset
- **Full MTG-Jamendo (`README.md`):** >55,000 tracks across 195 tags (genre, instrument, mood/theme).
- **Selected Subset (`autotagging_moodtheme.tsv`):** 18,486 tracks, 59 mood/theme tags (56 tags retained in official splits per `README.md`).

## 2. Tag Frequency & Multi-Label Distribution
- **Tags per track:** min=1, median=1.0, mean=1.76, max=8.
- **Most frequent tag:** `mood/theme---happy` (1,657 tracks).
- **Least frequent tag:** `mood/theme---fast` (119 tracks).
- **Tags with >= 500 tracks:** 24 | **Tags with >= 300 tracks:** 41.

## 3. Artist Distribution & Data Quality
- **Unique artists:** 1,533 across 4,506 albums.
- **Tracks per artist:** min=1, median=4.0, mean=12.06, max=378.
- **Duplicate `track_id`:** 0 | **Missing counts:** `{'track_id': 0, 'artist_id': 0, 'album_id': 0, 'path': 0, 'duration_sec': 0, 'zero_tag_rows': 0}`

## 4. Licensing & Label Caveat
- Uploader-provided mood/theme tags are **weak/noisy labels**, not objective ground truth.
- Code: Apache 2.0; Metadata: CC BY-NC-SA 4.0; Audio: Creative Commons, **non-commercial research and academic use only**.