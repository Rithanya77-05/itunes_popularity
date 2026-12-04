# ArtistPulse Stage 0.8 — Alternative Dataset Comparison

**Review date:** 2026-11-29. Research only: no audio, metadata archive, or model weights were downloaded to the project; no code, dataset, or prior report was changed. Counts below are source-reported unless explicitly marked as local Stage 0.7 evidence or estimates.

## Executive comparison

| Candidate | Size / audio | Labels and artist evidence | Split / artist-disjoint status | License status for ArtistPulse |
|---|---|---|---|---|
| **MTG-Jamendo** | 56,639 raw metadata rows; 55,701 tracks at least 30 seconds; 55,609 after tag cleanup and the 50-artist tag filter; 55,525 in the published split-compatible set. Full audio is downloadable in 320 kbps MP3; published archive is about 508 GB; mono low-bitrate version about 156 GB. Track durations vary; sample rate is not specified in the reviewed README. | 87 genre tags in the split set, plus instrument and mood/theme tags. Official metadata contains `ARTIST_ID`, duration, tags and paths. Per-tag stats expose track and distinct-artist counts. Uploader-supplied multi-label tags, not mutually exclusive expert labels. | Official repository has five train/validation/test splits. Pinned split-generation code assigns every artist wholly to one partition and filters labels below artist/track thresholds. The existing official splits are artist-disjoint by design; future project splits must still be pinned and checked. | **`RESTRICTED` for commercial use**: repository says non-commercial research/academic use only and requires prior written Jamendo authorization for other use. Dataset metadata is CC BY-NC-SA 4.0; each audio recording has its own CC license. Research use still needs per-track and terms review. |
| **GTZAN** | Canonical collection: 1,000 30-second excerpts, 10 genres (blues, classical, country, disco, hip-hop, jazz, metal, pop, reggae, rock), conventionally 100 per genre. The commonly circulated package is WAV; exact canonical encoding/sample-rate claim is not verified here because the original Marsyas host could not be reached. | Genre labels only in canonical organization; reliable artist IDs are not supplied with the standard genre/filename set. Artist information would need defensible external reconstruction. | No canonical artist-disjoint train/validation/test split verified. Repetitions and artist overlap make track-random splitting particularly unsafe. | **`INSUFFICIENT_EVIDENCE`**: accessible official host did not expose a clear dataset/audio license during this review. Public download is not permission. |
| **MagnaTagATune** | Published literature reports about 25.9k short clips; the City-hosted page lists MP3 archive parts, metadata, annotations and features. Metadata has source-song segment offsets (typically 29-second excerpts). Its page says “mp3 32bps” (unit ambiguous); sample-rate/bit-depth details were not verified. | Crowd-collected tags are multi-label and include instruments, moods, properties and some genre words; not a clean exclusive eight-genre target. Hosted `clip_info_final.csv` includes artist, album, title, source URLs and segment offsets. | Artist metadata exists, but no verified three-way artist-disjoint split or per-genre artist counts were found. Repeated clips from one source song must stay grouped. | **`INSUFFICIENT_EVIDENCE`**: the official host describes Magnatune source music but does not state a clear dataset-wide audio or annotation license. Individual track rights and commercial permissions remain unresolved. |
| **FMA** | Official paper/repository: 106,574 tracks / 16,341 artists; FMA Small is 8,000 30-second tracks with eight balanced top-level genres (Electronic, Experimental, Folk, Hip-Hop, Instrumental, International, Pop, Rock); Medium 25,000; Large 106,574. MP3 audio. | Hierarchical genre taxonomy and per-track artist IDs / license labels in metadata. Small is track-balanced, not necessarily artist-balanced. Existing project’s 3,000-track selection uses 375 per genre. | Artist-aware grouping is technically possible from metadata, but selected tracks and artists need eligibility checks. Local Stage 0.7 found only 641 fresh candidates / 70 artists under a conservative text screen, with just two Instrumental artists. | **`REQUIRES_HUMAN_REVIEW`**: metadata CC BY 4.0; audio is licensed individually by artists. The FMA project does not hold audio copyright. Existing audit found no track-level rights pages verified. |
| **Million Song Dataset (MSD)** | One million song metadata/audio-analysis records; no raw audio recordings are distributed in the core dataset. | Artist IDs and metadata exist; genre is not a consistent core supervised label. Last.fm/tag extensions are noisy, multi-label and separate from the core. | Artist grouping is possible for metadata tasks, but genre-specific artist counts and audio examples are not relevant without audio access. | **`INSUFFICIENT_EVIDENCE`** for this audio task: audio is absent; official site could not be retrieved during this review. Do not infer recording rights from metadata availability. |

## Dataset-specific findings

### MTG-Jamendo (strongest conditional research candidate)

The official [MTG-Jamendo repository README](https://github.com/MTG/mtg-jamendo-dataset/blob/cafd8e20c265ed84f1e61f1c875327971f43a62f/README.md) at repository revision `cafd8e20c265ed84f1e61f1c875327971f43a62f` reports 55,000+ full tracks, 195 tags, audio subsets, and metadata/split structure. The [Zenodo v1 record](https://doi.org/10.5281/zenodo.3826813) is the published dataset record; the GitHub metadata commit and downloaded audio archive checksums should both be pinned if future acquisition is approved. A selected genre-tag set has substantial reported counts:

| Exact Jamendo genre tag | Tracks bearing tag | Distinct artists bearing tag |
|---|---:|---:|
| electronic | 16,480 | 1,546 |
| rock | 6,865 | 1,019 |
| pop | 7,805 | 993 |
| experimental | 3,941 | 598 |
| classical | 5,602 | 567 |
| jazz | 2,371 | 402 |
| folk | 2,498 | 347 |
| hiphop | 2,657 | 335 |

These are **overlapping multi-label tag counts**, not exclusive class sizes. Counts come from the pinned repository’s [`genre.tsv`](https://github.com/MTG/mtg-jamendo-dataset/blob/cafd8e20c265ed84f1e61f1c875327971f43a62f/stats/raw_30s_cleantags_50artists/genre.tsv). The repository’s [`data_split.py`](https://github.com/MTG/mtg-jamendo-dataset/blob/cafd8e20c265ed84f1e61f1c875327971f43a62f/scripts/data_split.py) uses a 60/20/20 artist split by default and minimum artist/track thresholds per tag; all tracks from one artist are assigned to a single partition. The exact counts after rights filtering and single-label/multi-label policy remain unknown until a row-level metadata audit.

### GTZAN

The usual 10-way genre balance is attractive for a small smoke-test benchmark but provides only 100 tracks per label, with no reliable canonical artist IDs. The official [Marsyas dataset page](https://marsyas.info/downloads/datasets.html) was not reachable during this review, so current access terms, license, checksum and precise file properties were not independently verified. The standard genre names and counts are reported in the [original GTZAN source](https://doi.org/10.1109/TSA.2002.800560). Bob Sturm’s primary dataset-quality analysis documents repetitions, mislabelings and distortions and cautions against uncritical comparisons ([paper](https://arxiv.org/abs/1306.1461)). GTZAN is not suitable as the project’s primary unseen-artist benchmark without a verified artist mapping, rights and de-duplicated protocol.

### MagnaTagATune

The City-hosted [dataset page](https://mirg.city.ac.uk/codeapps/the-magnatagatune-dataset) links clip metadata, crowd annotations, Echo Nest features and the MP3 archive; it cites Law et al. ([original paper](https://ismir2009.ismir.net/proceedings/OS5-5.pdf)). A sample of the actual [metadata CSV](https://mirg.city.ac.uk/datasets/magnatagatune/clip_info_final.csv) has `clip_id`, `artist`, `album`, title, album URL, original URL and segment offsets; the annotations are broad free-text tags rather than a mutually exclusive genre field. The page itself gives no dataset-wide audio license. The 29-second duration is evidenced by segment offsets in the metadata (for example 30–59 seconds), not a claim that source songs all have that length. The approximately 25.9k clip total is literature-reported and was not independently recounted in this review.

### FMA and MSD

The [FMA official repository and paper](https://github.com/mdeff/fma) describe the hierarchical 161-genre collection and state that audio is distributed under licenses chosen by the artists; FMA metadata is CC BY 4.0. Stage 0.7 local review ([license decision](stage07_fma_license_decision.md), [fresh eligibility](stage07_fresh_dataset_eligibility.md)) found zero track-level verified rights and insufficient strict-screen Instrumental artist coverage. A rights-reviewed FMA subset could still be a backup, but this is not yet a resolved dataset.

The [MSD official site](https://millionsongdataset.com/) could not be retrieved (transport/DNS failure). Its primary dataset reference is the [ISMIR 2011 paper](https://ismir2011.ismir.net/papers/OS6-1.pdf); this review did not independently verify every current download/metadata term. Because the core MSD supplies features/metadata rather than the recordings needed for consistent E1/E2/E3 audio processing, it is not a primary candidate here.

## Dataset limitations

- **MTG-Jamendo:** genre counts overlap; labels come from uploaders; commercial use is expressly restricted absent written authorization; the full-quality audio archive is about 508 GB. Stage 0.6 recorded about 220 GiB free on D:, so a full-quality acquisition would exceed that historical free-space snapshot. The low-quality 156 GB variant may fit on that old snapshot but would leave little headroom and must not be assumed feasible without a fresh storage check. Audio sample rates are not specified in the reviewed README.
- **GTZAN:** tiny, artist IDs and license are unresolved, and documented data-quality faults undermine conventional random-split accuracy.
- **MagnaTagATune:** tags are heterogeneous and not exclusive genres; the archive page’s bitrate unit is ambiguous and there is no clear license grant.
- **FMA:** track rights remain unresolved, and its original taxonomy differs from proposed Jamendo labels.
- **MSD:** audio is absent, so it cannot support direct audio feature/embedding comparison.

## Licensing statuses

The status applies to the proposed ArtistPulse use, not to the popularity or accessibility of a dataset:

- **MTG-Jamendo:** `RESTRICTED` for commercial/portfolio use without written Jamendo authorization; `REQUIRES_HUMAN_REVIEW` for research because audio rights vary by track and the repository itself has non-commercial terms. The repo’s code is Apache-2.0, metadata is CC BY-NC-SA 4.0, and audio is individually CC-licensed. Its [`audio_licenses.txt`](https://github.com/MTG/mtg-jamendo-dataset/blob/cafd8e20c265ed84f1e61f1c875327971f43a62f/audio_licenses.txt) illustrates version/restriction variation (including BY-SA 2.0 and BY-NC-SA 2.0). Attribution/share-alike and treatment of derived features require review.
- **FMA:** `REQUIRES_HUMAN_REVIEW`; nonempty metadata license text is not track-specific proof. NC, ND, SA, BY and CC0/PDM claims have different implications and need row-level verification.
- **GTZAN, MagnaTagATune, MSD:** `INSUFFICIENT_EVIDENCE` for the intended audio use because no clear current audio grant was established in the official sources reviewed, or (MSD) no audio corpus is supplied. Do not infer permission from a research download link.

No candidate is `VERIFIED_POTENTIALLY_SUITABLE` for commercial use on the evidence reviewed. CC license terms, dataset terms, metadata terms and recording rights are distinct; feature extraction/embeddings and their distribution are not resolved here. This report is not legal advice.

## Verified facts

Source-reported dataset sizes/tag counts and audio availability are cited above; MTG’s pinned metadata exposes artist IDs, durations, tags and MP3 paths, and its split generator groups by artist. Local FMA feasibility figures are from the existing Stage 0.7 reports.

## Assumptions

MTG-Jamendo is considered only as a non-commercial research candidate unless Jamendo provides written permission; the eight-tag mapping is a proposal, not a validated dataset.

## Unresolved questions

Individual track eligibility, the exact eligible single-label or multi-label counts, Jamendo audio archive availability/checksums at acquisition time, and whether a portfolio presentation falls within non-commercial terms remain unresolved. GTZAN and MSD official hosts were unavailable in this review.

## Recommendation

Use MTG-Jamendo as the conditional research-first candidate, with FMA as a separate fallback subject to a new rights and artist-count audit. If potential commercial compatibility is mandatory, do not acquire either dataset until a rights-cleared cohort or written authorization is established. Keep GTZAN for historical literature/sanity-check context only, MagnaTagATune for tagging experiments only, and MSD for metadata tasks—not as an audio classification corpus.
