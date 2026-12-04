# ArtistPulse Stage 0.9 — MTG-Jamendo Official Verification

**Review date:** 2026-11-29  
**Scope:** Verify the previously pinned MTG-Jamendo repository revision, official tag statistics, artist-split implementation, and published terms. This is a source review only. No dataset, audio, metadata file, model, or package was downloaded or installed; no split or derived artifact was created. Stage 0.8 reports and earlier project artifacts were not modified.

## Executive findings

- The pinned commit `cafd8e20c265ed84f1e61f1c875327971f43a62f` exists in the official `MTG/mtg-jamendo-dataset` GitHub repository. The GitHub API identifies its author as Dmitry Bogdanov, commit date as 2026-03-18, and message as “Add new related datasets.” GitHub reports the commit as **unsigned**. A full SHA pins a repository state but is not a signed release attestation.
- The pinned official `genre.tsv` contains the exact track and distinct-artist marginals reproduced below for the eight proposed tags. These are counts in `raw_30s_cleantags_50artists`, before later split/tag filtering and any rights review.
- MTG-Jamendo is an auto-tagging dataset. A track may have multiple genre tags. The official statistics provide per-tag marginals, not pairwise intersections or counts for tracks with exactly one of the proposed eight tags.
- The pinned split-generation code assigns all records with the same `ARTIST_ID` value to one of train, test, or validation. It does not, by itself, resolve artist aliases or duplicated identities under different IDs, and it does not set a reproducible random seed.
- The official README states that metadata is CC BY-NC-SA 4.0, audio has individual Creative Commons licenses, and the dataset is solely for non-commercial research/academic use; other use requires prior written Jamendo authorization. This supports a narrowly scoped metadata-only research acquisition, not blanket clearance for audio or derived artifacts.

## Pinned repository evidence

| Item | Verified value |
|---|---|
| Official repository | [MTG/mtg-jamendo-dataset](https://github.com/MTG/mtg-jamendo-dataset) |
| Pinned commit | [`cafd8e20c265ed84f1e61f1c875327971f43a62f`](https://github.com/MTG/mtg-jamendo-dataset/commit/cafd8e20c265ed84f1e61f1c875327971f43a62f) |
| GitHub API author/date/message | Dmitry Bogdanov; 2026-03-18; “Add new related datasets” |
| Signature state | GitHub API `verification.verified=false`, reason `unsigned` |
| Pinned README blob | `7a23b4938ea00a0fd5285f481ca91645e88a1f98` |
| Metadata release reference | [Zenodo MTG-Jamendo Dataset v1.0](https://doi.org/10.5281/zenodo.3826813), published 2019-06-15; the GitHub commit is a separate, later repository state |

The pinned [README](https://github.com/MTG/mtg-jamendo-dataset/blob/cafd8e20c265ed84f1e61f1c875327971f43a62f/README.md) reports 56,639 raw metadata rows, 55,701 tracks longer than 30 seconds, 55,609 after tag cleanup and the 50-artist tag filter, and 55,525 tracks in the split-compatible data. The last count is for the published split-set description; it must not be substituted for an eligible count after project-specific rights review.

## Exact proposed-tag counts

Source: pinned [`stats/raw_30s_cleantags_50artists/genre.tsv`](https://github.com/MTG/mtg-jamendo-dataset/blob/cafd8e20c265ed84f1e61f1c875327971f43a62f/stats/raw_30s_cleantags_50artists/genre.tsv). The TSV columns are `tag`, `artists`, `albums`, `tracks`.

| Exact source tag | Tracks bearing tag | Distinct artist IDs bearing tag |
|---|---:|---:|
| `electronic` | 16,480 | 1,546 |
| `rock` | 6,865 | 1,019 |
| `pop` | 7,805 | 993 |
| `experimental` | 3,941 | 598 |
| `classical` | 5,602 | 567 |
| `jazz` | 2,371 | 402 |
| `folk` | 2,498 | 347 |
| `hiphop` | 2,657 | 335 |

These are official source statistics, not counts calculated from a newly acquired local corpus. They are **marginal counts**: an artist or track bearing multiple tags appears in multiple rows. They do not establish that each class has that many exclusive tracks/artists, nor that the proposed labels remain after exact split/tag filtering, audio validation, or licensing review.

## Official license evidence and limits

The pinned README explicitly states:

1. Repository code is Apache License 2.0.
2. Metadata is CC BY-NC-SA 4.0.
3. Audio is licensed under Creative Commons licenses, with individual details in the repository’s [`audio_licenses.txt`](https://github.com/MTG/mtg-jamendo-dataset/blob/cafd8e20c265ed84f1e61f1c875327971f43a62f/audio_licenses.txt).
4. The MTG-Jamendo Dataset is made available solely for non-commercial research and academic use. Other use, including commercial applications, requires prior written Jamendo authorization. The README’s commercial-use examples include uses directed toward monetary compensation or commercial advantage, such as advertising, affiliate programs, and product integration.

The official [CC BY-NC-SA 4.0 legal code](https://creativecommons.org/licenses/by-nc-sa/4.0/legalcode) provides non-commercial reproduction/sharing and adaptation subject to attribution and ShareAlike terms. It grants only rights the licensor has authority to grant. The repository’s explicit dataset-use condition is an additional material constraint to observe; unresolved scope questions are not treated as permission.

No evidence in these sources grants blanket permission to redistribute all audio, audio-derived embeddings, or trained weights. The licenses and repository terms do not specifically settle the copyright/rights status of model embeddings or weights. Those artifacts require track-specific rights review and appropriate legal advice before distribution.

## Evidence-based conclusion

The prior repository pin and eight-tag counts are confirmed against the official GitHub revision. The source supports multi-label tagging and artist grouping by the recorded `ARTIST_ID`. It does **not** establish mutually exclusive class totals, rights-cleared audio counts, or permission to distribute derived artifacts. For a constrained non-commercial project, metadata-only acquisition is separable from audio acquisition and is supported by the stated metadata license, provided the terms and attribution/ShareAlike obligations are followed.

## Assumptions

- A proposed local metadata review is non-commercial research/academic use and will preserve source attribution, version, license notice, and any changes.
- “Artist” grouping means equality of the source `ARTIST_ID`; external identity resolution has not been performed.

## Unresolved questions

- Exact cross-tag track/artist intersections and exclusive eight-label support are not published in the cited `genre.tsv`; resolving them requires a later, authorized metadata audit.
- Track-level recording rights, permitted audio uses, and individual attribution conditions must be checked for each proposed recording before any audio acquisition or processing.
- Whether a public portfolio, monetized presentation, embedding export, or trained-weight release qualifies under the repository’s terms is not determined here.

## Sources

- [Pinned GitHub commit API record](https://api.github.com/repos/MTG/mtg-jamendo-dataset/commits/cafd8e20c265ed84f1e61f1c875327971f43a62f)
- [Pinned official README](https://github.com/MTG/mtg-jamendo-dataset/blob/cafd8e20c265ed84f1e61f1c875327971f43a62f/README.md)
- [Pinned official genre statistics](https://github.com/MTG/mtg-jamendo-dataset/blob/cafd8e20c265ed84f1e61f1c875327971f43a62f/stats/raw_30s_cleantags_50artists/genre.tsv)
- [Pinned individual audio-license index](https://github.com/MTG/mtg-jamendo-dataset/blob/cafd8e20c265ed84f1e61f1c875327971f43a62f/audio_licenses.txt)
- [Zenodo v1.0 dataset record](https://doi.org/10.5281/zenodo.3826813)
- [Creative Commons BY-NC-SA 4.0 legal code](https://creativecommons.org/licenses/by-nc-sa/4.0/legalcode)
- [Creative Commons BY 4.0 legal code](https://creativecommons.org/licenses/by/4.0/legalcode)
