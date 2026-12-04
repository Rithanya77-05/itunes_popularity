# ArtistPulse Stage 1.6 - Technical Feasibility

**Assessment date:** 2026-12-03

## Hardware context

- Intel Core 7 240H
- RTX 3050 Laptop GPU, 6 GB VRAM
- 16 GB RAM
- Python 3.12.10
- Existing D:\music\.venv

No GPU compatibility or extraction experiment was run.

## Candidate comparison

| Candidate | Audio | Metadata/labels | Artist-disjoint feasibility | Expected extraction effort | Hardware fit |
|---|---|---|---|---|---|
| FSD50K | 51,197 variable clips; 108.3 hours | 200 sound-event classes; multi-label | Uploader is not a verified artist; no defensible artist-disjoint unit | Medium-high; 40,966 dev and 10,231 eval | CPU extraction feasible; GPU modest |
| OpenMIC-2018 | ~20k 10-second OGG clips | 20 instrument labels; multi-label | No verified artist field/split | Low-medium; small 2.6 GB archive | Very feasible |
| NSynth | 305,979 4-second 16 kHz WAV/TFRecord notes | Instrument family/source/qualities | Official split is instrument-disjoint, not artist-disjoint | Medium-high due note count | GPU feasible; 50-70 GB working storage |
| GTZAN | 1,000 30-second tracks | 10 genres; mostly single-label | Unknown artist IDs | Very low | Very feasible but scientifically weak |
| MagnaTagATune | 25,863 29-second MP3 clips | 188 tags; multi-label | Published 230 artists, but mapping and repeated-song effects are not verified | Medium | Feasible with 5-10 GB storage |

## Estimated download and storage

| Candidate | Archive/download | Working storage estimate | Notes |
|---|---:|---:|---|
| FSD50K | 30.9 GB dev/eval audio files visible in official listing | 40-50 GB | Metadata and decompressed WAV also required |
| OpenMIC-2018 | 2.6 GB | 5-10 GB | Includes precomputed VGGish features |
| NSynth | Official split archives; exact aggregate not stated in this review | 50-70 GB | Raw 16 kHz data plus JSON/TFRecord alternatives |
| GTZAN | Approximately 1-2 GB by mirror | 5-10 GB | No authoritative official archive size |
| MagnaTagATune | 3 x 1 GB MP3 split files | 5-10 GB | MP3 plus metadata/annotations |

RAM requirements are moderate for feature baselines; training over raw 16 kHz/44.1 kHz corpora may require batched loaders and 6 GB VRAM is manageable for small CNNs or Mel-spectrogram pipelines. No GPU compatibility test was performed.

## Native task fit

FSD50K and MagnaTagATune support multi-label audio machine listening but are not native genre/artist datasets. OpenMIC-2018 is instrument multi-label classification. NSynth is an instrument/note benchmark. GTZAN is a genre baseline but lacks rights and artist-disjoint evidence.
