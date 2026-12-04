# ArtistPulse Stage 1.0 — Metadata Integrity Audit

**Source commit:** `cafd8e20c265ed84f1e61f1c875327971f43a62f`  
**Acquired records:** metadata-only; no audio was accessed. The audit used Python’s standard-library TSV parser and a focused test module at `tests/test_mtg_metadata.py`.

## Format and parser

All four files decoded as UTF-8 and used tab delimiters. Their header is:

`TRACK_ID, ARTIST_ID, ALBUM_ID, PATH, DURATION, TAGS`

In the data rows, tag values are separate fields after the first five fixed columns; the row width varies with the number of tags (6–39 fields observed). This is the official format consumed by the pinned `scripts/commons.py`, which reads all values from `row[5:]`. It is not a malformed-row condition. The audit preserved all tags, including comma-expanded values supported by the official parser; it did not use a fixed-width `DictReader` interpretation.

## File-level and record-level results

| File | Data rows | Distinct track IDs | Distinct artist IDs | Duplicate track IDs | Required missing values | Malformed / unexpected tag records |
|---|---:|---:|---:|---:|---:|---:|
| `raw_30s_cleantags_50artists.tsv` | 55,609 | 55,609 | 3,565 | 0 | 0 | 0 |
| `autotagging-train.tsv` | 32,859 | 32,859 | 2,139 | 0 | 0 | 0 |
| `autotagging-test.tsv` | 11,565 | 11,565 | 713 | 0 | 0 | 0 |
| `autotagging-validation.tsv` | 11,101 | 11,101 | 713 | 0 | 0 | 0 |

The source has 195 distinct tags: 95 genre, 41 instrument, and 59 mood/theme tags. IDs followed the expected `track_`, `artist_`, and `album_` numeric forms; durations were finite; metadata paths followed the expected numeric-subfolder MP3-path format. Repeated artist IDs across tracks are expected, not duplicate track records.

### Duration boundary observation

All recorded durations were finite and at least 30 seconds. **47 source rows have the stored duration `30.0` seconds**, despite the README describing this metadata population as tracks longer than 30 seconds. These 47 records remain included and are not treated as malformed or silently excluded; the available one-decimal metadata does not establish whether the boundary values result from rounding or a source inconsistency. No row below 30 seconds was found.

## Track and artist consistency across official splits

| Check | Result |
|---|---:|
| Duplicate track IDs within any split | 0 |
| Track IDs present in a split but absent from source metadata | 0 |
| Track-to-artist ID mismatches between source and split | 0 |
| Track overlap: train/test | 0 |
| Track overlap: train/validation | 0 |
| Track overlap: test/validation | 0 |
| Artist-ID overlap: train/test | 0 |
| Artist-ID overlap: train/validation | 0 |
| Artist-ID overlap: test/validation | 0 |
| Source tracks represented in the three official files | 55,525 |
| Source tracks absent from the three official files | 84 |

The three split files are the only split-role encodings; there is no separate split-label column to validate. No invalid role names were encountered.

### The 84 source records absent from split-0

Each of these tracks has source tags, but **none of its tags occur in the union of tag vocabularies retained in the emitted split files**. The official split code removes tags failing split thresholds or common-vocabulary selection, then removes tracks with no remaining tags. The exact records are listed below; this is an official split-generation exclusion, not an exclusion performed by this audit.

`track_0017617`, `track_0017618`, `track_0125141`, `track_0134824`, `track_0134830`, `track_0134833`, `track_0134839`, `track_0134843`, `track_0134851`, `track_0160064`, `track_0176283`, `track_0189443`, `track_0200586`, `track_0200630`, `track_0200631`, `track_0211831`, `track_0213181`, `track_0213182`, `track_0213183`, `track_0213184`, `track_0213185`, `track_0213186`, `track_0213198`, `track_0213199`, `track_0213200`, `track_0213201`, `track_0213202`, `track_0213203`, `track_0213204`, `track_0226374`, `track_0226379`, `track_0231922`, `track_0231944`, `track_0253716`, `track_0260001`, `track_0263651`, `track_0298390`, `track_0298393`, `track_0298402`, `track_0366005`, `track_0372150`, `track_0377141`, `track_0558405`, `track_0558406`, `track_0558407`, `track_0558408`, `track_0558409`, `track_0558410`, `track_0558411`, `track_0558412`, `track_0558413`, `track_0558414`, `track_0558415`, `track_0558416`, `track_0558417`, `track_0558418`, `track_0868393`, `track_0967148`, `track_0967150`, `track_0967151`, `track_0967152`, `track_0967153`, `track_0967155`, `track_0967156`, `track_0975621`, `track_0975622`, `track_0975627`, `track_0975628`, `track_1035883`, `track_1035884`, `track_1035885`, `track_1035886`, `track_1035887`, `track_1035888`, `track_1035889`, `track_1035890`, `track_1035891`, `track_1063873`, `track_1196900`, `track_1366128`, `track_1404005`, `track_1404012`, `track_1404016`, `track_1404973`.

## Exclusions and unresolved issues

- **Audit exclusions:** none. All 55,609 source records were retained for the metadata summary.
- **Official split omissions:** 84 source tracks, each for the common reason documented above; no split file contains an unknown source track.
- **Boundary review:** 47 rows at stored duration 30.0 seconds are retained and flagged, not excluded.
- **Identity scope:** no alias or real-world artist identity resolution was attempted; disjointness is verified by source `ARTIST_ID`.
- **Rights scope:** this is metadata validation only. It does not establish audio eligibility or authorize audio acquisition/distribution.

## Focused tests

Command:

```text
D:\music\.venv\Scripts\python.exe -m pytest -q D:\music\tests\test_mtg_metadata.py
```

The focused checks cover source parsing/uniqueness, exact source marginal counts, manifest sizes and hashes, track/artist agreement and disjointness of official splits, and the reason for source records omitted from the official split files.

**Result:** `5 passed in 7.79s`.

## Sources

- [Pinned metadata README](https://github.com/MTG/mtg-jamendo-dataset/blob/cafd8e20c265ed84f1e61f1c875327971f43a62f/README.md)
- [Pinned metadata parser](https://github.com/MTG/mtg-jamendo-dataset/blob/cafd8e20c265ed84f1e61f1c875327971f43a62f/scripts/commons.py)
- [Pinned split-generation code](https://github.com/MTG/mtg-jamendo-dataset/blob/cafd8e20c265ed84f1e61f1c875327971f43a62f/scripts/data_split.py)
- [Pinned official split-0 files](https://github.com/MTG/mtg-jamendo-dataset/tree/cafd8e20c265ed84f1e61f1c875327971f43a62f/data/splits/split-0)
- [Pinned official tag statistics](https://github.com/MTG/mtg-jamendo-dataset/blob/cafd8e20c265ed84f1e61f1c875327971f43a62f/stats/raw_30s_cleantags_50artists/genre.tsv)
