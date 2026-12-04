# ArtistPulse Stage 0.8 — Artist-Disjoint Feasibility

**Review date:** 2026-11-29. This assessment uses official published metadata/statistics and existing local FMA reviews. No dataset was acquired, no split was created, and no tracks were processed.

## Minimum design standard

For a meaningful unseen-artist test, count artist groups, not tracks. Proposed planning floor: **100 distinct eligible artists per target class overall**, permitting roughly 60 train / 20 validation / 20 final-evaluation artist groups under a 60/20/20 assignment. Preferred target: **200+ eligible artists per class** (about 120/40/40), giving at least 40 unseen evaluation artists for more stable artist-clustered estimates. This is a conservative project threshold, not a formal power calculation. All tracks from an artist must remain in one partition, including artists with tracks tagged in multiple classes.

## Candidate feasibility

| Dataset | Track/artist evidence relevant to splits | Train | Validation | Unseen-artist evaluation | Verdict |
|---|---|---|---|---|---|
| **MTG-Jamendo** | Eight candidate genre tags have published track/artist counts below; lowest is hiphop with 2,657 tag-bearing tracks and 335 artists. Counts overlap across tags, and post-filter exclusive single-label counts are unknown. | Feasible in principle; 335 artists in the rarest proposed tag gives a nominal 201 at 60%. | Feasible in principle; nominal 67 artist groups in that rarest tag at 20%. | Feasible in principle; nominal 67 in rarest tag at 20%. The pinned official split generator explicitly groups all tracks by artist and filters tags for minimum per-split artist/track counts. Rights filtering and label intersections can reduce counts. | **Best structural feasibility; conditional on rights and exact row-level counts.** |
| **GTZAN** | 1,000 tracks, 100 per each of 10 genres, but no reliable artist IDs in the standard package. | Cannot establish artist independence without external reconstruction. | Same issue. | No credible unseen-artist estimate from canonical IDs. | **Unsuitable as primary.** |
| **MagnaTagATune** | About 25.9k clips are reported in literature; official metadata has artist and segment source fields. Tags are multi-label, and no per-genre artist counts or authoritative artist-disjoint partition were verified. | Potential only after artist-level tag audit. | Unknown. | Unknown; repeated clips from a song/artist must be grouped. | **Not established.** |
| **FMA** | Official full FMA: 106,574 tracks / 16,341 artists. Existing local project: original selected 3,000 / 1,828 artists; fresh metadata pool 4,343 / 481 artists. Strict BY/CC0 text screen: 641 / 70 artists; only two Instrumental artists. Zero rows track-rights verified. | Full FMA metadata could support grouping after eligibility audit. Strict screen cannot sustain all 8 classes. | Strict screen: not feasible for all 8 classes. | Strict screen: two Instrumental artists cannot populate three disjoint roles. Audio eligibility and legal review also unresolved. | **Potential backup only after eligibility and rights audit; current proposed pool fails.** |
| **MSD** | One million metadata/audio-analysis records and roughly 44k artists reported, but no audio files in the core release and no standard eight-genre labels. | Metadata-only grouping possible. | Not applicable to a consistent audio model. | Not usable for unseen-audio-artist evaluation without licensed audio. | **Not suitable for this audio experiment.** |

## MTG-Jamendo tag counts

Source: pinned [`genre.tsv`](https://github.com/MTG/mtg-jamendo-dataset/blob/cafd8e20c265ed84f1e61f1c875327971f43a62f/stats/raw_30s_cleantags_50artists/genre.tsv), repository revision `cafd8e20c265ed84f1e61f1c875327971f43a62f`. These are **non-exclusive tag counts** for the source set; a track can bear multiple genres and an artist can contribute to several tags.

| Proposed exact tag (not a mapping to the old FMA label) | Tracks | Artists |
|---|---:|---:|
| electronic | 16,480 | 1,546 |
| rock | 6,865 | 1,019 |
| pop | 7,805 | 993 |
| experimental | 3,941 | 598 |
| classical | 5,602 | 567 |
| jazz | 2,371 | 402 |
| folk | 2,498 | 347 |
| hiphop | 2,657 | 335 |

The [pinned split script](https://github.com/MTG/mtg-jamendo-dataset/blob/cafd8e20c265ed84f1e61f1c875327971f43a62f/scripts/data_split.py) assigns artists to 60/20/20 train/test/validation groups by default; all an artist's tracks follow that assignment. Its defaults require at least 10/5/5 artists and 40/20/20 tracks for a tag across train/test/validation, and it attempts multiple assignments to retain labels. Thus an artist-disjoint split is built into the published methodology. This does **not** prove that the exact eight-tag proposal survives stricter license filters or a single-label-only policy.

The official source has five versioned split folders, but the project should not adopt them blindly: pin file hashes, re-check pairwise artist disjointness and label counts, and preserve a final evaluation cohort before tuning. For a seed-42 requirement, use a future deterministic artist-level assignment with a documented tie-breaking procedure; do not assume the source split generator was seeded to 42.

## Proposed class interpretation

The eight candidate tags `electronic`, `rock`, `pop`, `experimental`, `classical`, `jazz`, `folk`, and `hiphop` are direct Jamendo genre tags with at least 335 artists each in published aggregate statistics. They are **not equivalent** to the old FMA eight labels: in particular, “classical” and “jazz” replace FMA “instrumental” and “international”; “instrumental” is not a genre in this proposed taxonomy. Do not report the new benchmark as a direct continuation of the old class taxonomy.

Because tracks can have several genre tags, the scientifically cleaner first proposal is an **eight-label multi-label genre-tagging task**, evaluated with per-label precision/recall/F1 and macro averages. If ArtistPulse retains a single-label eight-class objective, only tracks with one clearly eligible target genre should be selected, and the resulting per-class artist counts must be recomputed before deciding feasibility. Do not force a one-label assignment by arbitrary tag precedence.

## Split construction requirements (future, not executed)

After authorization and source/rights screening:

1. Freeze a dataset code/release revision and metadata source checksums; record each audio archive and file checksum when legitimately acquired.
2. Resolve track-level audio license/attribution status, source track URL, stable artist ID, genre tags, duration and audio-success state before selection.
3. Exclude duplicate audio/recording IDs, missing/ambiguous rights, missing artist IDs, unsupported target tags and decode failures. Preserve exclusion reasons.
4. Assign artist groups—not tracks—with a deterministic seed 42. A multi-genre artist remains a single group; no artist may cross any split.
5. Report track counts and distinct artist counts per class and split; verify pairwise artist/track disjointness and original-FMA artist separation if a combined development pool is ever considered.
6. Lock the final artists and labels; use only training/validation artists for model and preprocessing decisions.

No counts after track-rights screening, audio acquisition, ambiguous-tag resolution or single-label filtering are currently verified. The published tag counts are a feasibility signal, not a frozen split or a promise of usable class counts.

## Other candidates

- **GTZAN:** its standard package does not provide reliable artist groups, and documented duplicate/mislabeled/distorted examples make track-based holdouts unreliable. The original host was unavailable during this review. Artist-disjoint feasibility is therefore not established.
- **MagnaTagATune:** artist/source metadata gives a path to grouping, but no official per-genre artist summary or clean exclusive genre labels were verified. No artist-disjoint feasibility claim is justified from total clip count.
- **FMA:** metadata artist IDs make grouping possible, but the current strict screen falls below the floor for all eight classes and has only two Instrumental artists. The 75-feature historical test data must remain isolated.
- **MSD:** artist IDs do not solve the absence of audio and standardized genre labels.

## Dataset limitations

The MTG counts are by overlapping tag, not mutually exclusive examples; artist counts overlap across genres, and post-license/exclusive-label counts are unknown. Official split feasibility therefore does not guarantee that the proposed subset meets the target. For GTZAN and MagnaTagATune, reliable per-class artist counts were not established. FMA's current strict subset is below the requested eight-class split floor. MSD has no core audio.

## Source links

- **MTG-Jamendo:** [pinned repository README](https://github.com/MTG/mtg-jamendo-dataset/blob/cafd8e20c265ed84f1e61f1c875327971f43a62f/README.md), [pinned genre statistics](https://github.com/MTG/mtg-jamendo-dataset/blob/cafd8e20c265ed84f1e61f1c875327971f43a62f/stats/raw_30s_cleantags_50artists/genre.tsv), and [pinned artist-group split script](https://github.com/MTG/mtg-jamendo-dataset/blob/cafd8e20c265ed84f1e61f1c875327971f43a62f/scripts/data_split.py).
- **GTZAN:** [original dataset paper](https://doi.org/10.1109/TSA.2002.800560) and [Sturm's dataset-quality analysis](https://arxiv.org/abs/1306.1461). The [official Marsyas downloads page](https://marsyas.info/downloads/datasets.html) was unavailable during review.
- **MagnaTagATune:** [City-hosted dataset page](https://mirg.city.ac.uk/codeapps/the-magnatagatune-dataset), [original paper](https://ismir2009.ismir.net/proceedings/OS5-5.pdf), and [official clip metadata](https://mirg.city.ac.uk/datasets/magnatagatune/clip_info_final.csv).
- **FMA:** [official repository and paper](https://github.com/mdeff/fma); local candidate and license counts are documented in [Stage 0.7 fresh-dataset eligibility](stage07_fresh_dataset_eligibility.md) and [Stage 0.7 FMA license decision](stage07_fma_license_decision.md).
- **MSD:** [Million Song Dataset site](https://millionsongdataset.com/) and [ISMIR 2011 paper](https://ismir2011.ismir.net/papers/OS6-1.pdf). The site could not be retrieved during review.

## Verified facts

MTG’s pinned metadata statistics provide track and artist counts by genre tag, and its pinned split-generation code groups all tracks belonging to one artist into one partition. Existing local Stage 0.7 reports establish the stated FMA candidate and strict-screen counts. Other feasibility statements are explicitly marked unknown or provisional above.

## Assumptions

The 60/20/20 fractions and 100/200 distinct-artists-per-class thresholds are planning guidelines, not statistical guarantees. Multi-label tags can overlap across labels. The proposed class counts before filtering are not guaranteed eligible rows.

## Unresolved questions

Exact clean, rights-reviewed counts by class/artist; per-class numbers after selecting single-label rows (if chosen); current audio checksums/availability; and whether Jamendo permits the intended project presentation.

## Recommendation

Take MTG-Jamendo to the next metadata/rights feasibility gate, not to acquisition yet. Require at least 100 distinct cleared artists in each final target class (prefer 200), and retain class coverage in all partitions. If filtering drops below the floor, use a transparently multi-label task, change the target taxonomy with explicit justification, or select a rights-cleared alternative—never split artists across sets to inflate counts.
