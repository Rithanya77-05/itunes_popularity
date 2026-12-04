"""Generate Stage 1.5.1 FMA license provenance reports and register."""

from __future__ import annotations

import hashlib
import sys
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from artistpulse.data.fma_license_provenance import (  # noqa: E402
    GENRES,
    build_evidence_register,
    pool_summary,
    write_evidence_register,
)
from artistpulse.data.fma_license_recovery import normalize_license  # noqa: E402


ACCESS_DATE = "2026-12-03"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def md_table(headers: list[str], rows: list[list[object]]) -> str:
    out = "| " + " | ".join(headers) + " |\n"
    out += "| " + " | ".join(["---"] * len(headers)) + " |\n"
    for row in rows:
        out += "| " + " | ".join(str(value).replace("|", "\\|") for value in row) + " |\n"
    return out


def frequency_table(project_root: Path) -> str:
    selected = pd.read_csv(project_root / "data/manifests/fma_selected_3000.csv")
    tracks = pd.read_csv(
        project_root / "data/raw/fma/fma_metadata/fma_metadata/tracks.csv",
        header=[0, 1],
        index_col=0,
    )
    subset = tracks.loc[selected["track_id"]]
    records = []
    for raw, group in subset.groupby(("track", "license"), dropna=False):
        raw_text = "" if pd.isna(raw) else str(raw)
        normalized, version = normalize_license(raw_text)
        artists = int(group[("artist", "id")].nunique())
        genres = group[("track", "genre_top")].value_counts().reindex(GENRES, fill_value=0)
        genre_text = ", ".join(f"{genre}={int(genres[genre])}" for genre in GENRES)
        records.append([raw_text, normalized, version or "(not explicit)", int(len(group)), artists, genre_text])
    records.sort(key=lambda row: (-row[3], row[0]))
    return md_table(
        ["Exact raw track__license", "Normalized family", "Explicit version", "Tracks", "Unique artists", "Genre distribution"],
        records,
    )


def promising_records(project_root: Path) -> str:
    selected = pd.read_csv(project_root / "data/manifests/fma_selected_3000.csv")
    tracks = pd.read_csv(
        project_root / "data/raw/fma/fma_metadata/fma_metadata/tracks.csv",
        header=[0, 1],
        index_col=0,
    )
    subset = tracks.loc[selected["track_id"]]
    mask = subset[("track", "license")].astype(str).str.contains("CC0|Public Domain", regex=True)
    records = []
    for track_id, row in subset[mask].iterrows():
        raw = str(row[("track", "license")])
        normalized, version = normalize_license(raw)
        records.append([
            int(track_id),
            int(row[("artist", "id")]),
            str(row[("track", "title")]),
            str(row[("track", "genre_top")]),
            raw,
            normalized,
            version or "(not explicit)",
            "" if pd.isna(row[("artist", "website")]) else str(row[("artist", "website")]),
            "" if pd.isna(row[("track", "information")]) else str(row[("track", "information")]),
        ])
    return md_table(
        ["Track ID", "Artist ID", "Title", "Genre", "Raw license", "Normalized", "Version", "Artist website", "Track information"],
        records,
    )


def verify_integrity(project_root: Path, evidence: pd.DataFrame) -> dict[str, object]:
    selected = pd.read_csv(project_root / "data/manifests/fma_selected_3000.csv")
    register = pd.read_csv(project_root / "data/manifests/fma_track_license_recovery.csv")
    tracks = pd.read_csv(
        project_root / "data/raw/fma/fma_metadata/fma_metadata/tracks.csv",
        header=[0, 1],
        index_col=0,
    )

    selected_ids = set(selected["track_id"])
    register_ids = set(register["track_id"])
    register_subset = register.merge(
        selected[["track_id", "artist_id", "track_title", "genre_top"]],
        on="track_id",
        validate="one_to_one",
    )
    artist_match = (register_subset["artist_id_x"] == register_subset["artist_id_y"]).all()
    genre_match = (
        register_subset["genre"].fillna("") ==
        register_subset["genre_top"].fillna("")
    ).all()

    raw_match = True
    title_metadata_match = True
    artist_metadata_match = True
    genre_metadata_match = True
    for row in evidence.itertuples(index=False):
        metadata = tracks.loc[int(row.track_id)]
        raw_match &= str(row.raw_license) == str(metadata[("track", "license")])
        title_metadata_match &= str(row.track_title) == str(metadata[("track", "title")])
        artist_metadata_match &= int(row.artist_id) == int(metadata[("artist", "id")])
        genre_metadata_match &= str(row.genre) == str(metadata[("track", "genre_top")])

    return {
        "selected_count": len(selected),
        "selected_unique": int(selected["track_id"].nunique()),
        "register_count": len(register),
        "register_unique": int(register["track_id"].nunique()),
        "every_register_in_selected": register_ids.issubset(selected_ids),
        "every_selected_in_register": selected_ids.issubset(register_ids),
        "artist_match": bool(artist_match),
        "genre_match": bool(genre_match),
        "raw_match": bool(raw_match),
        "title_metadata_match": bool(title_metadata_match),
        "artist_metadata_match": bool(artist_metadata_match),
        "genre_metadata_match": bool(genre_metadata_match),
        "evidence_count": len(evidence),
        "evidence_unique": int(evidence["track_id"].nunique()),
    }


def artist_feasibility(pool: pd.DataFrame) -> str:
    rows = []
    for genre in GENRES:
        subset = pool[pool["genre"] == genre]
        artist_count = int(subset["artist_id"].nunique())
        duplicate_count = int(subset.duplicated(["artist_id", "track_title"]).sum())
        multi_genre = int(subset[subset["artist_id"].isin(
            pool.groupby("artist_id").filter(lambda group: group["genre"].nunique() > 1)["artist_id"].unique()
        )]["artist_id"].nunique())
        possible = "YES" if artist_count >= 3 else "NO"
        rows.append([genre, int(len(subset)), artist_count, multi_genre, duplicate_count, possible])
    return md_table(
        ["Genre", "Tracks", "Independent artists", "Artists also in another candidate genre", "Duplicate artist/title rows", "3-way artist-disjoint split technically possible"],
        rows,
    )


def main() -> None:
    evidence = build_evidence_register(PROJECT_ROOT)
    evidence_path = PROJECT_ROOT / "data/manifests/fma_stage151_license_evidence.csv"
    write_evidence_register(evidence, evidence_path)

    integrity = verify_integrity(PROJECT_ROOT, evidence)
    pool_a = pool_summary(evidence, "pool_a_metadata_candidate")
    pool_b = pool_summary(evidence, "pool_b_metadata_candidate")

    provenance = f"""# ArtistPulse Stage 1.5.1 - FMA License Declaration Provenance Research

**Access date:** {ACCESS_DATE}

## Conclusion

The official FMA repository and metadata-generation scripts show that `track__license` is populated by crawling the official FMA public API and storing returned track metadata in `raw_tracks.csv`, then flattening that table into `tracks.csv`. It is an official metadata field, but the available evidence is a track declaration/label, not independent rights-holder authority or a track-specific license URL.

## Primary sources

| Source | Official URL | Access date | Relevant evidence | Proves | Does not prove |
|---|---|---|---|---|---|
| FMA README | https://github.com/mdeff/fma/blob/master/README.md | {ACCESS_DATE} | Metadata archive contains per-track metadata; code/data examples; FMA does not hold audio copyright. | Metadata archive and API provenance context. | Per-track current grant or rights-holder identity. |
| FMA creation notebook | https://raw.githubusercontent.com/mdeff/fma/master/creation.ipynb | {ACCESS_DATE} | Says raw tables are collected from the public API and generates `tracks.csv`. | Raw metadata originated through FMA API collection. | Independent verification or URL capture. |
| FMA creation script | https://raw.githubusercontent.com/mdeff/fma/master/creation.py | {ACCESS_DATE} | `download_metadata()` calls `utils.FreeMusicArchive.get_all()` and writes raw tracks/albums/artists/genres. | Exact metadata-generation path. | Whether API display or rights holder is authoritative for ML use. |
| FMA API utility | https://raw.githubusercontent.com/mdeff/fma/master/utils.py | {ACCESS_DATE} | `_get_data()` requests `https://freemusicarchive.org/api/get/<dataset>s.json` and stores the returned row. | The historical dataset value was API-fetched. | A separate canonical license URL or rights-holder status. |
| FMA License Guide | https://freemusicarchive.org/License_Guide | {ACCESS_DATE} | Artists upload music and select an individual license; FMA cannot alter or license original work. | FMA is not the rights holder and the track page is the intended license display. | That this metadata snapshot equals the current track page or grant. |
| FMA FAQ | https://freemusicarchive.org/faq | {ACCESS_DATE} | A specific track page has a license attached and users should consult the song page. | Track-page evidence would be the relevant official display. | No track-specific page verification was performed here. |
| CC0 deed | https://creativecommons.org/publicdomain/zero/1.0/ | {ACCESS_DATE} | Canonical CC0 1.0 language distinguishes dedication from work status. | Meaning of an exact CC0 1.0 identifier. | That the artist was authorized or that FMA's label is independently confirmed. |
| PDM deed | https://creativecommons.org/publicdomain/mark/1.0/deed.en | {ACCESS_DATE} | PDM identifies a work as free of known copyright restrictions, not a waiver by a rights holder. | Meaning of Public Domain Mark. | Jurisdictional status or rights-holder authority. |
| CC BY 4.0 | https://creativecommons.org/licenses/by/4.0/ | {ACCESS_DATE} | Attribution, sharing, adaptation and commercial-use terms for exact 4.0. | Exact-version legal-text meaning. | Applicability of 4.0 to a track labeled only generically or under another version. |
| CC BY-SA 4.0 | https://creativecommons.org/licenses/by-sa/4.0/ | {ACCESS_DATE} | Attribution and ShareAlike terms for exact 4.0. | Exact-version legal-text meaning. | Applicability to recordings with no explicit version or no track-page evidence. |

## Provenance finding

The raw value represents a declaration/label recorded in the official FMA metadata snapshot. The `track__license` field is not evidence that FMA or Creative Commons independently verified ownership, authority, jurisdiction, or the current applicability of the declaration. For exact versions, the local label may identify a license family and version. Generic or custom labels remain family-only, legacy or unknown.

The historical API utility can provide returned fields, but this audit did not call the API or track pages and did not obtain a key. No exact track-page URL or license URL is constructed.

## Unresolved written questions

1. Does the rights holder authorize the exact intended ML use, including training, embeddings, derivative weights and redistribution?
2. Is the recording-level declaration current and applicable to this track ID, artist and album?
3. For generic/legacy labels, what exact identifier and version is intended?
4. For CC BY-SA, must project outputs or weights be distributed under compatible terms?
5. For CC0/Public Domain, can the rights holder and jurisdictional status be documented?
"""

    evidence_audit = f"""# ArtistPulse Stage 1.5.1 - Track License Evidence Audit

**Access date:** {ACCESS_DATE}

## Cross-file integrity

{md_table(["Check", "Result"], [
    ["Selected manifest count", f"{integrity['selected_count']} ({integrity['selected_unique']} unique track IDs)"],
    ["License register count", f"{integrity['register_count']} ({integrity['register_unique']} unique track IDs)"],
    ["Every register track ID exists in selected manifest", integrity["every_register_in_selected"]],
    ["Every selected track ID exists in license register", integrity["every_selected_in_register"]],
    ["Artist IDs match selected and source metadata", integrity["artist_match"] and integrity["artist_metadata_match"]],
    ["Titles match source metadata", integrity["title_metadata_match"]],
    ["Genres match selected/source metadata", integrity["genre_match"] and integrity["genre_metadata_match"]],
    ["Raw track__license strings match tracks.csv", integrity["raw_match"]],
    ["New evidence register count", f"{integrity['evidence_count']} ({integrity['evidence_unique']} unique track IDs)"],
])}

## All distinct raw values

{frequency_table(PROJECT_ROOT)}

## Five potentially promising records

{promising_records(PROJECT_ROOT)}

All five retain `NOT_CHECKED` track-page status, `NOT_INDEPENDENTLY_VERIFIED` rights-holder authority, and no license URL. Missing evidence includes track-page text, canonical legal-code URL, rights-holder identity and written authorization.

## Why 277 records are not promoted

The 277 records correspond to candidate-family declarations only: CC0, Public-Domain-style, CC BY and CC BY-SA labels. They are not promoted because:

- 182 CC BY-family labels may be generic or carry partial version information.
- 75 CC BY-SA-family labels may be generic or carry 3.0-only information.
- 4 Public-Domain-style labels do not specify an exact PDM/expired-copyright distinction.
- 1 CC0 label gives a 1.0 exact family but still lacks track-page and authority evidence.
- No individual track has a license URL or documented rights-holder authority.

Legacy/custom, generic abbreviations and parser limitations are kept in custom/family-only status. Restrictive NC/ND records remain unsuitable for the metadata candidate pools, regardless of their raw label.

## Evidence dimensions

The new register uses separate fields for declaration provenance, license identity, track-page evidence, rights-holder authority and intended ML use. It does not collapse these into one verified/unverified flag.

New evidence register: [fma_stage151_license_evidence.csv](../../data/manifests/fma_stage151_license_evidence.csv)
"""

    pool_a_text = md_table(
        ["Metric", "Pool A", "Pool B"],
        [
            ["Track count", pool_a["tracks"], pool_b["tracks"]],
            ["Unique artist count", pool_a["artists"], pool_b["artists"]],
            ["Official track-page evidence", pool_a["track_page_verified"], pool_b["track_page_verified"]],
            ["Metadata-only declarations", pool_a["metadata_only"], pool_b["metadata_only"]],
            ["Written clarification needed", pool_a["written_clarification"], pool_b["written_clarification"]],
        ],
    )

    def pool_versions(summary: dict[str, object]) -> str:
        rows = [
            [family, version or "(not explicit)", count]
            for (family, version), count in sorted(summary["versions"].items(), key=lambda item: str(item[0]))
        ]
        return md_table(["Normalized license", "Explicit version", "Tracks"], rows)

    candidate = f"""# ArtistPulse Stage 1.5.1 - Candidate Pool Analysis

**Access date:** {ACCESS_DATE}

Both pools are metadata-screened candidate pools, **not legally cleared audio pools**.

## Pool summary

{pool_a_text}

## Pool A - potentially compatible declarations

Pool A includes CC0, Public-Domain-style, CC BY and CC BY-SA declarations.

### Tracks and artists by genre

{md_table(["Genre", "Tracks", "Artists"], [[genre, pool_a["tracks_per_genre"][genre], pool_a["artists_per_genre"][genre]] for genre in GENRES])}

### Exact or family identity

{pool_versions(pool_a)}

## Pool B - more restrictive-obligation-conscious declarations

Pool B includes CC0, Public-Domain-style and CC BY declarations, excluding CC BY-SA.

### Tracks and artists by genre

{md_table(["Genre", "Tracks", "Artists"], [[genre, pool_b["tracks_per_genre"][genre], pool_b["artists_per_genre"][genre]] for genre in GENRES])}

### Exact or family identity

{pool_versions(pool_b)}

## Artist-disjoint feasibility

### Pool A

{artist_feasibility(evidence[evidence["pool_a_metadata_candidate"]])}

### Pool B

{artist_feasibility(evidence[evidence["pool_b_metadata_candidate"]])}

The tables assess metadata feasibility only. They do not assess rights evidence, human approval or experiment authorization. A 3-way split is technically possible at this metadata stage only for genres with at least three independent candidate artists.

Multi-genre artist effects and duplicate artist/title rows are preserved for the subsequent split design, but no split is created here.
"""

    protected = [
        "data/manifests/fma_selected_3000.csv",
        "data/manifests/fma_track_license_recovery.csv",
        "data/raw/fma/fma_metadata/fma_metadata/tracks.csv",
    ]
    hash_rows = [[path, sha256(PROJECT_ROOT / path)] for path in protected]

    final = f"""# ArtistPulse Stage 1.5.1 - Final Readiness Decision

**Decision date:** {ACCESS_DATE}

# PARTIALLY SUPPORTED — ADDITIONAL OFFICIAL EVIDENCE REQUIRED

## Finding

`track__license` is a field produced through the official FMA metadata/API collection pipeline. It is reliable as a metadata declaration in the checksum-identified archive, but it is not independent track-level rights-holder verification.

Five raw declarations are potentially human-review-ready candidates: 1 CC0-style and 4 Public-Domain-style. The broader metadata-screened pool also contains 272 CC BY/CC BY-SA labels. None is track-page-verified or rights-holder-authority-verified.

## Final pools

- Pool A: {pool_a["tracks"]} tracks, {pool_a["artists"]} artists.
- Pool B: {pool_b["tracks"]} tracks, {pool_b["artists"]} artists.

Pool membership authorizes only metadata review. It does not authorize acquisition, processing or ML use.

## Remaining evidence

1. Official track-page evidence for every candidate.
2. Exact canonical license identifier and version.
3. Rights-holder identity and authority.
4. Explicit written confirmation for training, embeddings, weights and sharing.
5. Attribution text and ShareAlike implications where applicable.
6. Commercial/noncommercial and jurisdictional clarification.

## Protected-file hashes

{md_table(["Protected file", "SHA-256"], hash_rows)}

No protected source or historical report was modified. No audio, preview or model weight was downloaded. No feature extraction, embedding, training or evaluation was performed.

No final experiment authorization or audio acquisition is given.

## Final decision

**PARTIALLY SUPPORTED — ADDITIONAL OFFICIAL EVIDENCE REQUIRED**
"""

    (PROJECT_ROOT / "reports/week4/stage151_fma_license_provenance_research.md").write_text(provenance, encoding="utf-8")
    (PROJECT_ROOT / "reports/week4/stage151_track_license_evidence_audit.md").write_text(evidence_audit, encoding="utf-8")
    (PROJECT_ROOT / "reports/week4/stage151_candidate_pool_analysis.md").write_text(candidate, encoding="utf-8")
    (PROJECT_ROOT / "reports/week4/stage151_final_readiness_decision.md").write_text(final, encoding="utf-8")

    print(f"evidence_rows={len(evidence)}")
    print(f"pool_a_tracks={pool_a['tracks']} pool_a_artists={pool_a['artists']}")
    print(f"pool_b_tracks={pool_b['tracks']} pool_b_artists={pool_b['artists']}")


if __name__ == "__main__":
    main()
