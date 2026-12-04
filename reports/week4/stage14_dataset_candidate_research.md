# Stage 1.4 - Alternative Audio Dataset Candidate Research

**Review date:** 2026-11-30
**Scope:** Public-source research and documentation only. No dataset, audio, preview, model weight, or feature was acquired or generated.

## Executive finding

Nine datasets were investigated: FMA, GTZAN, MagnaTagATune, MTG-Jamendo, MusicCaps, NSynth, MedleyDB, TinySOL, and Slakh2100. Primary-source review shows no current basis to declare any as fully cleared for the full ArtistPulse workflow. FMA is the strongest genre-relevant candidate, but it has a mixed track-license population and an eligible subset must be independently verified. TinySOL, NSynth, and Slakh2100 have clearer dataset licenses, but they do not preserve ArtistPulse's music-genre, artist, and native multi-label direction.

## Candidate inventory

| Candidate | Official source | Audio access | License / terms | Track or note count | Artist or instrument count | Artist identifier | Multi-label | Artist-disjoint |
|---|---|---|---|---:|---:|---|---|---|
| FMA | https://github.com/mdeff/fma | MP3 archives and metadata downloads | Mixed Creative Commons track licenses; repository code MIT. | 106,574 tracks; small 8,000 | 16,341; small subset count unknown here | Artist ID in tracks.csv | Top-level and hierarchical genres; tags | Yes in small split metadata; FMA SGKF no artist overlap |
| GTZAN | Marsyas GTZAN listing, mirrored at https://github.com/marsyas/marsyas | Distributed archives; no authoritative current rights page located | UNRESOLVED; public dataset availability is not a license | 1,000 tracks | UNKNOWN; artist IDs not established as official dataset fields | Not established | Mostly single-genre | Not established |
| MagnaTagATune | Original host: http://mirg.city.ac.uk/codeapps/the-magnatagatune-dataset | MP3 split archives | UNRESOLVED in primary source reviewed; no complete track-level terms located | 25,863 clips | 230 artists in the published dataset description | No reliable track-to-artist field verified in this stage | 188 tags | Possible only with authoritative clip/artist mapping |
| MTG-Jamendo | https://mtg.github.io/mtg-jamendo-dataset/ | Official metadata and audio tooling exist | Metadata CC BY-NC-SA 4.0; individual CC audio licenses; NC academic-only dataset condition | 39,532 local candidate tracks | 3,034 local candidate artists | Artist ID present | Mood/theme/tag or genre-style labels | Existing official split is artist-disjoint; rights-filtered cohort is 0 |
| MusicCaps | https://huggingface.co/datasets/google/MusicCaps ; https://arxiv.org/abs/2301.11325 | CSV has YouTube IDs and time intervals; audio is not redistributed in that source | UNRESOLVED for individual recordings and YouTube download/processing | 5.5k music-text pairs | UNKNOWN; no artist identifier in the CSV | No artist ID | Rich text/aspect labels and AudioSet labels | Not established |
| NSynth | https://magenta.tensorflow.org/datasets/nsynth | TFRecord or WAV/JSON downloads | CC BY 4.0 for the dataset | 305,979 notes | 1,006 instruments, not artists | Instrument ID | Instrument source/family/qualities are multi-valued | Official train/valid/test instrument-disjoint |
| MedleyDB | https://medleydb.weebly.com/ ; https://zenodo.org/records/1649325 | Zenodo multitrack audio; request access | CC BY-NC-SA 4.0 for non-commercial research use | 122 original, 196 including 2.0 | UNKNOWN; no verified artist ID field in this review | No verified artist identifier | Genre plus instrument/melody annotations | Not established |
| TinySOL | https://zenodo.org/api/records/3685367 | Open Zenodo WAV download | CC BY 4.0 | 2,913 clips | 14 instruments; no artist count | Instrument ID | Family/instrument/pitch/dynamics; not artist or genre multi-label | Official 5-fold balanced split; disjoint by instrument? The source says balanced split, not that artist or performer is the unit |
| Slakh2100 | https://zenodo.org/records/4599666 | Open 105 GB Zenodo FLAC download | CC BY 4.0 | 2,100 mixtures | 187 instrument patches; no artist count | Track/instrument metadata, not artist IDs | 34 instrument classes in stems; not native genre multi-label | Duplicate-MIDI risk; redux split guidance exists but artist-disjoint is unknown |

## Primary-source details and quality limitations

### FMA
- Official README reports 106,574 tracks, 16,341 artists, 161 genres and 917 GiB of CC-licensed audio.
- The full metadata and precomputed features are directly available; MP3 subsets are 30-second or full-track archives.
- Track-level `license` metadata is present in local FMA metadata; the local small-candidate integrity report has 5 missing license values.
- Duplicate title/artist rows exist; artist ID and official split fields support artist-disjoint work.
- Known limitation: public access plus CC-labeled metadata does not by itself verify all source rights or resolve all output permissions. A newly verified eligible track subset is required.

### GTZAN
- The 1,000-track, 10-genre composition is commonly documented, but no authoritative, current official record-terms or track-artist mapping was established in this review.
- The original dataset includes known quality and provenance issues; these are additional technical risks.
- Public availability is not treated as permission.

### MagnaTagATune
- The published host and mirroring archive provide 25,863 29-second clips and a 188-tag annotation vocabulary.
- The data source describes 230 artists. The artist ID is not part of a verified track-level source mapping in this project, and the official rights page/terms could not be cleared.
- Clip-level song/artist duplication and noisy crowd labels are quality risks.

### MTG-Jamendo
- Official repository: individual track audio is licensed differently and metadata is CC BY-NC-SA 4.0.
- Local metadata: 39,532 tracks, 3,034 artists and artist IDs. Existing official splits are artist-disjoint.
- No local track has verified audio license evidence: the strict eligible cohort is 0 tracks / 0 artists.
- The dataset-level non-commercial academic condition also remains independent of individual CC audio rights.

### MusicCaps
- Official Hugging Face card exposes 5.52k YouTube-derived rows and rich text/AudioSet labels.
- The official source is identifiers plus captions, not a standalone audio or rights grant.
- YouTube terms, video availability, uploader rights, download method and artist identifiers remain unresolved.

### NSynth
- Official page and CC BY 4.0 license are clear.
- 305,979 monophonic 4-second note clips, 1,006 instruments and 11 instrument families.
- Official splits separate instruments.
- It is not a track/artist/genre dataset and is therefore unsuitable for preserving ArtistPulse's direction.

### MedleyDB
- Official site and Zenodo record show 122/196 multitracks, 44.1 kHz WAV, genre and instrument annotations.
- Audio is restricted and request-gated. Zenodo record says CC BY-NC-SA 4.0 for non-commercial research.
- Artist/track count and artist-disjoint fields are unresolved in the evidence reviewed; requesting access alone does not resolve commercial or model-distribution rights.

### TinySOL
- Official Zenodo record: 2,913 mono WAV notes, 14 instruments and a 5-fold split.
- CC BY 4.0 is explicit.
- No artist/performer disjoint unit is established; the splits are technical instrument/pitch/dynamics folds, not a music-artist generalization test.

### Slakh2100
- Official Zenodo record: 2,100 mixes, 187 patches, 34 instrument classes and CC BY 4.0.
- Audio is synthesized rather than recorded music from named artists.
- Duplicate MIDI contamination is explicitly documented; artist count and artist-disjoint feasibility are unknown.

## Research sources

- FMA README: https://github.com/mdeff/fma
- FMA MIT repository license: https://raw.githubusercontent.com/mdeff/fma/master/LICENSE.txt
- MagnaTagATune host: http://mirg.city.ac.uk/codeapps/the-magnatagatune-dataset
- MagnaTagATune independent research index: https://github.com/keunwoochoi/magnatagatune-list
- MTG-Jamendo README and docs: https://github.com/MTG/mtg-jamendo-dataset and https://mtg.github.io/mtg-jamendo-dataset/
- MusicCaps: https://huggingface.co/datasets/google/MusicCaps and https://arxiv.org/abs/2301.11325
- NSynth: https://magenta.tensorflow.org/datasets/nsynth
- MedleyDB: https://medleydb.weebly.com/ and https://zenodo.org/records/1649325
- TinySOL Zenodo record: https://zenodo.org/records/3685367
- Slakh2100 Zenodo record: https://zenodo.org/records/4599666

