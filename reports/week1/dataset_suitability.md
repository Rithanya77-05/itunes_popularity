# Dataset Suitability Assessment (Week 1)

## 1. Is FMA Small Suitable for Genre Classification?
- **Yes.** 8,000 tracks evenly balanced (1,000 per genre across 8 genres), 0 missing genre/artist IDs, and 5-fold `StratifiedGroupKFold` achieves 0 artist overlap with max genre deviation `0.0049`.
- **Limitation:** 8 broad top-level genres simplify real-world sub-genre overlap (e.g., Electronic vs. Experimental), and 84 artists span multiple genres.

## 2. Is MTG-Jamendo Suitable for Multi-Label Mood/Theme Prediction?
- **Yes, with subsetting and weak-label awareness.** `autotagging_moodtheme.tsv` has 18,486 tracks and 59 tags, but shows strong long-tail imbalance (1,657 down to 119 tracks) and uploader-tag noise.
- **Sufficient examples:** 41 tags have >= 300 tracks and 24 tags have >= 500 tracks.
- **Storage/CPU recommendation:** Full 320 kbps mood/theme audio is 152 GB (`audio-low` is 46 GB). For a CPU-only workflow (16 cores, no CUDA), use FMA Small (7.2 GiB) as the primary Week 2–3 dataset, and select a frequent-tag or stratified artist-grouped subset of MTG-Jamendo in Week 4.