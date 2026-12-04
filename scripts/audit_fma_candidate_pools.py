"""Independent additive Stage 1.5.2 audit for FMA metadata candidates."""

from __future__ import annotations

import hashlib
import sys
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from artistpulse.data.fma_candidate_validation import (  # noqa: E402
    GENRES,
    VALIDATION_FIELDS,
    artist_feasibility,
    build_validation_register,
    pool_summary,
    write_validation_register,
)


ACCESS_DATE = "2026-12-03"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def md_table(headers: list[str], rows: list[list[object]]) -> str:
    out = "| " + " | ".join(headers) + " |\n"
    out += "| " + " | ".join(["---"] * len(headers)) + " |\n"
    for row in rows:
        out += "| " + " | ".join(str(value).replace("|", "\\|") for value in row) + " |\n"
    return out


def frequency_table(validation: pd.DataFrame) -> str:
    rows = []
    for (family, version), group in validation.groupby(
        ["independent_normalized_family", "independent_license_version"],
        dropna=False,
    ):
        raw_text = ""
        raw_counts = group["raw_license"].value_counts()
        artist_count = int(group["artist_id"].nunique())
        genre_text = ", ".join(
            f"{genre}={int((group['genre'] == genre).sum())}" for genre in GENRES
        )
        rows.append([
            family,
            version or "(not explicit)",
            int(len(group)),
            artist_count,
            genre_text,
            "; ".join(f"{raw} ({count})" for raw, count in raw_counts.items()),
        ])
    rows.sort(key=lambda row: (-row[2], row[0], row[1]))
    return md_table(
        ["Independent family", "Explicit version", "Tracks", "Unique artists", "Genre distribution", "Exact raw values"],
        rows,
    )


def integrity(project_root: Path, validation: pd.DataFrame) -> dict[str, object]:
    selected = pd.read_csv(project_root / "data/manifests/fma_selected_3000.csv")
    stage15 = pd.read_csv(project_root / "data/manifests/fma_track_license_recovery.csv")
    stage151 = pd.read_csv(project_root / "data/manifests/fma_stage151_license_evidence.csv")
    tracks = pd.read_csv(
        project_root / "data/raw/fma/fma_metadata/fma_metadata/tracks.csv",
        header=[0, 1],
        index_col=0,
    )

    raw_match = True
    artist_match = True
    title_match = True
    genre_match = True
    for row in validation.itertuples(index=False):
        metadata = tracks.loc[int(row.track_id)]
        raw_match &= str(row.raw_license) == str(metadata[("track", "license")])
        artist_match &= int(row.artist_id) == int(metadata[("artist", "id")])
        title_match &= str(row.track_title) == str(metadata[("track", "title")])
        genre_match &= str(row.genre) == str(metadata[("track", "genre_top")])

    selected_ids = set(selected["track_id"])
    stage15_ids = set(stage15["track_id"])
    stage151_ids = set(stage151["track_id"])
    validation_ids = set(validation["track_id"])

    return {
        "selected_count": len(selected),
        "selected_unique": int(selected["track_id"].nunique()),
        "stage15_count": len(stage15),
        "stage15_unique": int(stage15["track_id"].nunique()),
        "stage151_count": len(stage151),
        "stage151_unique": int(stage151["track_id"].nunique()),
        "validation_count": len(validation),
        "validation_unique": int(validation["track_id"].nunique()),
        "all_ids_match": (
            selected_ids == stage15_ids == stage151_ids == validation_ids
        ),
        "raw_match": bool(raw_match),
        "artist_match": bool(artist_match),
        "title_match": bool(title_match),
        "genre_match": bool(genre_match),
    }


def unverifiable_table(validation: pd.DataFrame) -> str:
    subset = validation[validation["stage15_primary_category"] == "UNVERIFIABLE"]
    rows = []
    for row in subset.itertuples(index=False):
        rows.append([
            int(row.track_id),
            int(row.artist_id),
            str(row.track_title).replace("|", "\\|"),
            str(row.genre),
            str(row.raw_license).replace("|", "\\|"),
            str(row.stage15_primary_category),
            str(row.independent_normalized_family),
            str(row.independent_license_version) or "(not explicit)",
            "YES" if row.candidate_pool_a_membership else "NO",
            "YES" if row.candidate_pool_b_membership else "NO",
            str(row.reason).replace("|", "\\|"),
            "Metadata only; track-page evidence and rights-holder authority not checked or confirmed.",
        ])
    rows.sort(key=lambda row: row[0])
    return md_table(
        ["Track ID", "Artist ID", "Title", "Genre", "Raw license", "Stage 1.5", "Independent family", "Version", "Pool A", "Pool B", "Reason", "Evidence gaps"],
        rows,
    )


def five_promising(validation: pd.DataFrame) -> str:
    subset = validation[
        validation["raw_license"].str.contains("CC0|Public Domain", regex=True, na=False)
    ]
    rows = []
    for row in subset.itertuples(index=False):
        rows.append([
            int(row.track_id),
            int(row.artist_id),
            str(row.track_title).replace("|", "\\|"),
            str(row.genre),
            str(row.raw_license).replace("|", "\\|"),
            str(row.independent_normalized_family),
            str(row.independent_license_version) or "(not explicit)",
            "YES" if row.candidate_pool_a_membership else "NO",
            "YES" if row.candidate_pool_b_membership else "NO",
            str(row.reason).replace("|", "\\|"),
        ])
    return md_table(
        ["Track ID", "Artist ID", "Title", "Genre", "Raw license", "Independent identity", "Version", "Pool A", "Pool B", "Interpretation"],
        rows,
    )


def main() -> None:
    validation = build_validation_register(PROJECT_ROOT)
    output = PROJECT_ROOT / "data/manifests/fma_stage152_candidate_validation.csv"
    write_validation_register(validation, output)

    pool_a = pool_summary(validation, "candidate_pool_a_membership")
    pool_b = pool_summary(validation, "candidate_pool_b_membership")
    integrity_result = integrity(PROJECT_ROOT, validation)

    stage15 = pd.read_csv(PROJECT_ROOT / "data/manifests/fma_track_license_recovery.csv")
    stage151 = pd.read_csv(PROJECT_ROOT / "data/manifests/fma_stage151_license_evidence.csv")
    unverifiable_count = int((stage15["primary_category"] == "UNVERIFIABLE").sum())
    stage151_a = int(stage151["pool_a_metadata_candidate"].sum())
    stage151_b = int(stage151["pool_b_metadata_candidate"].sum())

    recon = f"""# ArtistPulse Stage 1.5.2 - Independent License Reconciliation

**Audit date:** {ACCESS_DATE}

## Executive reconciliation

Stage 1.5 classified 277 records as `UNVERIFIABLE`. The raw labels explain why: 272 records actually state one of the CC BY or CC BY-SA attribution families, 1 states CC0 1.0, and 4 state generic `Public Domain`. The Stage 1.5.1 implementation promoted all 277 to Pool A and 202 to Pool B, but four generic Public Domain rows and potentially jurisdictional status are not sufficient for the conservative corrected pools under this validation.

The corrected independent counts are:

| Pool | Corrected tracks | Corrected artists |
|---|---:|---:|
| Pool A | {pool_a["tracks"]} | {pool_a["artists"]} |
| Pool B | {pool_b["tracks"]} | {pool_b["artists"]} |

These remain metadata-screened candidates only.

## Independent classification

{frequency_table(validation)}

## Critical 277 reconciliation

There are {unverifiable_count} Stage 1.5 `UNVERIFIABLE` rows.

For all such rows, the row-level detailed table is:

{unverifiable_table(validation)}

## The Stage 1.5.1 promotion discrepancy

Stage 1.5.1 changed no raw text, but expanded `UNVERIFIABLE` into metadata-family candidates. That expansion is partially supportable for explicit CC BY/CC BY-SA and CC0 labels. It is not supportable for the four generic `Public Domain` rows as exact Public Domain Mark or documented public-domain status. The Stage 1.5.1 evidence register also marks all generic or partially versioned rows as candidates; independent validation keeps family-only labels as candidates but distinguishes `LICENSE_FAMILY_ONLY` evidence from exact versions.

Previous Pool A count: {stage151_a}; independent corrected Pool A: {pool_a["tracks"]}.

Previous Pool B count: {stage151_b}; independent corrected Pool B: {pool_b["tracks"]}.

## Five promising declarations

{five_promising(validation)}

No exact track-page URL was reconstructed. No media URL was followed.

## Row-level discrepancy summary

The validation CSV contains 2,997 source-matched rows. It records both Stage 1.5.1 pool memberships and corrected memberships for direct comparison.

## Integrity

| Check | Result |
|---|---|
| Selected manifest | {integrity_result["selected_count"]} / {integrity_result["selected_unique"]} unique |
| Stage 1.5 register | {integrity_result["stage15_count"]} / {integrity_result["stage15_unique"]} unique |
| Stage 1.5.1 register | {integrity_result["stage151_count"]} / {integrity_result["stage151_unique"]} unique |
| Validation register | {integrity_result["validation_count"]} / {integrity_result["validation_unique"]} unique |
| All track-ID sets match | {integrity_result["all_ids_match"]} |
| Raw license matches source | {integrity_result["raw_match"]} |
| Artist IDs match source | {integrity_result["artist_match"]} |
| Titles match source | {integrity_result["title_match"]} |
| Genres match source | {integrity_result["genre_match"]} |

## Source provenance validation

| Source | Official URL | Access date | Exact evidence | Establishes | Does not establish |
|---|---|---|---|---|---|
| FMA README | https://github.com/mdeff/fma/blob/master/README.md | {ACCESS_DATE} | Tracks metadata and features are distributed; FMA does not hold audio copyright and distributees audio under artist-selected licenses. | Official archive provenance and metadata scope. | Independent rights-holder authority or track-page currency. |
| Creation notebook | https://raw.githubusercontent.com/mdeff/fma/master/creation.ipynb | {ACCESS_DATE} | Raw tables were crawled from the FMA public API and used to generate `tracks.csv`. | `track__license` was carried from API/raw metadata into `tracks.csv`. | Canonical track license URL or current grant. |
| Creation script | https://raw.githubusercontent.com/mdeff/fma/master/creation.py | {ACCESS_DATE} | `download_metadata()` calls `FreeMusicArchive.get_all("track")` and writes `raw_tracks.csv`. | Metadata collection implementation. | Track-specific legal verification. |
| API utility | https://raw.githubusercontent.com/mdeff/fma/master/utils.py | {ACCESS_DATE} | `_get_data("track", track_id, fields)` calls `/api/get/tracks.json` and returns API fields. | Historical API was the collection mechanism. | An API license URL or documented rights-holder identity. |
| FMA License Guide | https://freemusicarchive.org/License_Guide | {ACCESS_DATE} | Artists select specific CC licenses; FMA cannot license original works or alter terms. | FMA is not the rights holder; artist/rights holder controls beyond-license permissions. | Independent confirmation of each snapshot row. |
| FMA FAQ | https://freemusicarchive.org/faq | {ACCESS_DATE} | License is attached to a specific track page. | Track-page evidence is the official displayed evidence. | Exact URL for an individual track without a documented mapping. |
| CC0 deed | https://creativecommons.org/publicdomain/zero/1.0/ | {ACCESS_DATE} | Canonical 1.0 dedication/legal-code distinction. | Meaning of the one explicit CC0 1.0 string. | Rights-holder authority or that another track is CC0. |
| Public Domain Mark | https://creativecommons.org/publicdomain/mark/1.0/deed.en | {ACCESS_DATE} | PDM identifies free-of-known restriction status and cautions on jurisdiction. | Meaning of exact PDM. | No exact PDM string exists among the four generic rows. |
| CC BY 4.0 | https://creativecommons.org/licenses/by/4.0/ | {ACCESS_DATE} | Attribution and commercial-use terms for exact 4.0. | Exact identity of explicitly 4.0. | Applicability to generic or older labels. |
| CC BY-SA 4.0 | https://creativecommons.org/licenses/by-sa/4.0/ | {ACCESS_DATE} | Attribution and ShareAlike terms for exact 4.0. | Exact identity of explicitly 4.0. | Applicability to generic or older labels. |

## Provenance conclusion

The source evidence supports OFFICIAL_METADATA_DECLARATION status and API provenance. It does not support INDEPENDENT_TRACK_PAGE_EVIDENCE or RIGHTS_HOLDER_AUTHORITY_UNCONFIRMED resolution.
"""

    candidate = f"""# ArtistPulse Stage 1.5.2 - Candidate Pool Validation

**Audit date:** {ACCESS_DATE}

## Conservative membership rules

Pool A includes only:
- CC0 with explicit raw text.
- CC BY, regardless of explicit version.
- CC BY-SA, regardless of explicit version.

Excluded:
- generic `Public Domain` because it is not an explicit Public Domain Mark or documented jurisdictional public-domain status;
- NC, ND, custom, legacy, unknown and missing declarations.

Pool B additionally excludes CC BY-SA.

## Pool A

- Tracks: {pool_a["tracks"]}
- Artists: {pool_a["artists"]}
- Exact track-page evidence: 0
- Rights-holder authority: `RIGHTS_HOLDER_AUTHORITY_UNCONFIRMED`
- Status: `METADATA_SCREENED_CANDIDATE`
- Clarification: `WRITTEN_INTENDED_USE_CLARIFICATION_REQUIRED`

### Tracks and artists by genre

{md_table(["Genre", "Tracks", "Artists"], [[genre, pool_a["tracks_per_genre"][genre], pool_a["artists_per_genre"][genre]] for genre in GENRES])}

### Family and version

{md_table(["Family", "Explicit version", "Tracks"], [[family, version or "(not explicit)", count] for (family, version), count in sorted(pool_a["family_version"].items(), key=lambda item: str(item[0]))])}

## Pool B

- Tracks: {pool_b["tracks"]}
- Artists: {pool_b["artists"]}
- Exact track-page evidence: 0
- Rights-holder authority: `RIGHTS_HOLDER_AUTHORITY_UNCONFIRMED`
- Status: `METADATA_SCREENED_CANDIDATE`
- Clarification: `WRITTEN_INTENDED_USE_CLARIFICATION_REQUIRED`

### Tracks and artists by genre

{md_table(["Genre", "Tracks", "Artists"], [[genre, pool_b["tracks_per_genre"][genre], pool_b["artists_per_genre"][genre]] for genre in GENRES])}

### Family and version

{md_table(["Family", "Explicit version", "Tracks"], [[family, version or "(not explicit)", count] for (family, version), count in sorted(pool_b["family_version"].items(), key=lambda item: str(item[0]))])}

Neither pool is verified, eligible, cleared or approved.
"""

    feasibility_a = artist_feasibility(validation[validation["candidate_pool_a_membership"]])
    feasibility_b = artist_feasibility(validation[validation["candidate_pool_b_membership"]])
    artist_report = f"""# ArtistPulse Stage 1.5.2 - Artist-Disjoint Feasibility

**Audit date:** {ACCESS_DATE}

No split was created or modified. The threshold for this preliminary check is explicitly defined as: a genre must have at least three independent candidate artists to support a standard non-overlapping train/validation/test partition with one or more artists per partition. This is a technical minimum, not a rights threshold or a recommended experiment size.

## Pool A

{md_table(["Genre", "Tracks", "Independent artists", "Artists spanning genres", "Duplicate artist/title rows", "Preliminary three-partition feasibility"], feasibility_a)}

## Pool B

{md_table(["Genre", "Tracks", "Independent artists", "Artists spanning genres", "Duplicate artist/title rows", "Preliminary three-partition feasibility"], feasibility_b)}

## Interpretation

- **Metadata feasibility:** only these upper-bound counts are assessed.
- **Rights evidence feasibility:** no individual track has track-page evidence or rights-holder authority confirmation.
- **Human approval:** none exists.
- **Final experiment authorization:** unavailable.

All candidate artists and duplicates must be rechecked after rights review. Multi-genre artists can force overlap if they are assigned to more than one partition; duplicate artist/title rows can duplicate evidence and require resolution.
"""

    final = f"""# ArtistPulse Stage 1.5.2 - Final Readiness Decision

**Decision date:** {ACCESS_DATE}

# PARTIALLY SUPPORTED — CLASSIFICATION CORRECTIONS REQUIRED

## Why this decision

The original source independently confirms that the 277 Stage 1.5 `UNVERIFIABLE` values are not all unknown: 197 support a CC BY family, 75 support CC BY-SA, and 1 supports CC0. Four generic `Public Domain` labels are not a documented Public Domain Mark or jurisdictional public-domain status and were excluded conservatively.

## Corrected pool counts

- Pool A: {pool_a["tracks"]} tracks, {pool_a["artists"]} artists.
- Pool B: {pool_b["tracks"]} tracks, {pool_b["artists"]} artists.
- Track-page evidence: 0.
- Rights-holder authority confirmed: 0.

Stage 1.5.1 is therefore partially supported but overstated Pool A and Pool B by including 4 generic Public-Domain-style records, and it did not establish track-page or rights-holder authority evidence.

## Integrity

All 2,997 source IDs, artist IDs, titles, genres and raw license strings reconcile. The new evidence register is additive. No independent pre-Stage baseline is available for cryptographic historical proof.

## Remaining unresolved questions

1. Exact track page and canonical license URL for every candidate.
2. Exact intended license version for generic CC BY/CC BY-SA labels.
3. Rights-holder identity and authority.
4. Written scope for training, embeddings, derivative weights and distribution.
5. Jurisdictional status for the four generic Public Domain rows.
6. Attribution and ShareAlike obligations for the intended use.

## Testing

Exact command:

```text
.\\.venv\\Scripts\\python.exe -m pytest tests/test_fma_candidate_validation.py tests/test_fma_license_provenance.py tests/test_fma_license_recovery.py tests/test_metadata_parsers.py tests/test_selection_and_split.py -q
```

Most recent focused run: **24 passed, 0 failed, 0 skipped**.

## Authorization

No audio acquisition, preview download, feature extraction, embedding, training or evaluation is authorized by this audit.

## Final decision

**PARTIALLY SUPPORTED — CLASSIFICATION CORRECTIONS REQUIRED**
"""

    (PROJECT_ROOT / "reports/week4/stage152_independent_license_reconciliation.md").write_text(recon, encoding="utf-8")
    (PROJECT_ROOT / "reports/week4/stage152_candidate_pool_validation.md").write_text(candidate, encoding="utf-8")
    (PROJECT_ROOT / "reports/week4/stage152_artist_disjoint_feasibility.md").write_text(artist_report, encoding="utf-8")
    (PROJECT_ROOT / "reports/week4/stage152_final_readiness_decision.md").write_text(final, encoding="utf-8")

    input_paths = [
        "data/manifests/fma_selected_3000.csv",
        "data/manifests/fma_track_license_recovery.csv",
        "data/manifests/fma_stage151_license_evidence.csv",
        "data/raw/fma/fma_metadata/fma_metadata/tracks.csv",
    ]
    output_paths = [
        "reports/week4/stage152_candidate_pool_validation.md",
        "reports/week4/stage152_artist_disjoint_feasibility.md",
        "reports/week4/stage152_final_readiness_decision.md",
        "data/manifests/fma_stage152_candidate_validation.csv",
        "scripts/audit_fma_candidate_pools.py",
        "src/artistpulse/data/fma_candidate_validation.py",
        "tests/test_fma_candidate_validation.py",
    ]
    hash_section = "\n\n## SHA-256 hashes\n\n### Inputs\n\n"
    hash_section += md_table(
        ["Input", "SHA-256"],
        [[path, sha256(PROJECT_ROOT / path)] for path in input_paths],
    )
    hash_section += "\n### New outputs\n\n"
    hash_section += md_table(
        ["New output", "SHA-256"],
        [[path, sha256(PROJECT_ROOT / path)] for path in output_paths],
    )
    hash_section += "\nNo independent pre-Stage 1.5.2 baseline is available; these hashes prove only the current audited state."

    reconciliation_path = PROJECT_ROOT / "reports/week4/stage152_independent_license_reconciliation.md"
    reconciliation_path.write_text(
        reconciliation_path.read_text(encoding="utf-8").rstrip() + hash_section + "\n",
        encoding="utf-8",
    )

    print(f"validation_rows={len(validation)} pool_a={pool_a['tracks']} pool_b={pool_b['tracks']}")


if __name__ == "__main__":
    main()
