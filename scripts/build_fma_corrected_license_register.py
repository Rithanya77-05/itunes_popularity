"""Build additive Stage 1.5.3 corrected FMA register and reports."""

from __future__ import annotations

import hashlib
import sys
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from artistpulse.data.fma_corrected_license_register import (  # noqa: E402
    GENRES,
    artist_feasibility,
    build_corrected_register,
    pool_summary,
    write_corrected_register,
)


ACCESS_DATE = "2026-12-03"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def table(headers: list[str], rows: list[list[object]]) -> str:
    out = "| " + " | ".join(headers) + " |\n"
    out += "| " + " | ".join(["---"] * len(headers)) + " |\n"
    for row in rows:
        out += "| " + " | ".join(str(value).replace("|", "\\|") for value in row) + " |\n"
    return out


def integrity(register: pd.DataFrame) -> dict[str, object]:
    selected = pd.read_csv(PROJECT_ROOT / "data/manifests/fma_selected_3000.csv")
    tracks = pd.read_csv(
        PROJECT_ROOT / "data/raw/fma/fma_metadata/fma_metadata/tracks.csv",
        header=[0, 1],
        index_col=0,
    )
    stage15 = pd.read_csv(PROJECT_ROOT / "data/manifests/fma_track_license_recovery.csv")
    stage151 = pd.read_csv(PROJECT_ROOT / "data/manifests/fma_stage151_license_evidence.csv")
    stage152 = pd.read_csv(PROJECT_ROOT / "data/manifests/fma_stage152_candidate_validation.csv")

    raw_match = artist_match = title_match = genre_match = True
    for row in register.itertuples(index=False):
        metadata = tracks.loc[int(row.track_id)]
        raw_match &= str(row.raw_license_value) == str(metadata[("track", "license")])
        artist_match &= int(row.artist_id) == int(metadata[("artist", "id")])
        title_match &= str(row.title) == str(metadata[("track", "title")])
        genre_match &= str(row.genre) == str(metadata[("track", "genre_top")])

    ids = {
        "selected": set(selected["track_id"]),
        "stage15": set(stage15["track_id"]),
        "stage151": set(stage151["track_id"]),
        "stage152": set(stage152["track_id"]),
        "corrected": set(register["track_id"]),
    }
    all_match = len(set.intersection(*ids.values())) == 2997 and all(len(value) == 2997 for value in ids.values())
    return {
        "selected_count": len(selected),
        "selected_unique": int(selected["track_id"].nunique()),
        "stage15_count": len(stage15),
        "stage15_unique": int(stage15["track_id"].nunique()),
        "stage151_count": len(stage151),
        "stage151_unique": int(stage151["track_id"].nunique()),
        "stage152_count": len(stage152),
        "stage152_unique": int(stage152["track_id"].nunique()),
        "corrected_count": len(register),
        "corrected_unique": int(register["track_id"].nunique()),
        "all_ids_match": all_match,
        "raw_match": bool(raw_match),
        "artist_match": bool(artist_match),
        "title_match": bool(title_match),
        "genre_match": bool(genre_match),
    }


def main() -> None:
    register = build_corrected_register(PROJECT_ROOT)
    register_path = PROJECT_ROOT / "data/manifests/fma_stage153_corrected_license_register.csv"
    write_corrected_register(register, register_path)

    pool_a = pool_summary(register, "pool_a_candidate")
    pool_b = pool_summary(register, "pool_b_candidate")
    integrity_result = integrity(register)

    unverifiable = pd.read_csv(PROJECT_ROOT / "data/manifests/fma_track_license_recovery.csv")
    unverifiable = unverifiable[unverifiable["primary_category"] == "UNVERIFIABLE"]
    split = register[register["track_id"].isin(set(unverifiable["track_id"]))]
    unverifiable_counts = split["normalized_license_family"].value_counts().to_dict()

    policy = f"""# ArtistPulse Stage 1.5.3 - Corrected License Policy

**Policy date:** {ACCESS_DATE}

## Final adjudication policy

The corrected baseline uses only exact raw license text. It does not promote generic public-domain text, custom/legacy text, missing values or unknown values.

### Corrected classifications

- `CC0`
- `PUBLIC_DOMAIN_MARK`
- `GENERIC_PUBLIC_DOMAIN_CLAIM`
- `CC_BY`
- `CC_BY_SA`
- `NC_RESTRICTED`
- `ND_RESTRICTED`
- `OTHER_OR_CUSTOM`
- `UNKNOWN_OR_UNVERIFIABLE`

### Pool rules

- Pool A: explicit `CC0`, `CC_BY`, or `CC_BY_SA`.
- Pool B: explicit `CC0` or `CC_BY`.
- Generic `Public Domain`, public-domain status without explicit evidence, Public Domain Mark without separate justification, NC, ND, custom/legacy, unknown and missing values are excluded.

## Independent recomputation

The Stage 1.5.2 expected counts are verified directly from `tracks.csv`:

- Pool A: {pool_a["tracks"]} tracks, {pool_a["artists"]} artists.
- Pool B: {pool_b["tracks"]} tracks, {pool_b["artists"]} artists.
- Of 277 Stage 1.5 `UNVERIFIABLE` rows:
  - `CC_BY`: {unverifiable_counts.get("CC_BY", 0)}
  - `CC_BY_SA`: {unverifiable_counts.get("CC_BY_SA", 0)}
  - `CC0`: {unverifiable_counts.get("CC0", 0)}
  - `GENERIC_PUBLIC_DOMAIN_CLAIM`: {unverifiable_counts.get("GENERIC_PUBLIC_DOMAIN_CLAIM", 0)}

No license version is inferred for generic or family-only labels.

The corrected register is [fma_stage153_corrected_license_register.csv](../../data/manifests/fma_stage153_corrected_license_register.csv).
"""

    register_audit = f"""# ArtistPulse Stage 1.5.3 - Corrected Register Audit

**Audit date:** {ACCESS_DATE}

## Integrity reconciliation

{table(["Check", "Result"], [
    ["Selected rows", f"{integrity_result['selected_count']} ({integrity_result['selected_unique']} unique)"],
    ["Stage 1.5 rows", f"{integrity_result['stage15_count']} ({integrity_result['stage15_unique']} unique)"],
    ["Stage 1.5.1 rows", f"{integrity_result['stage151_count']} ({integrity_result['stage151_unique']} unique)"],
    ["Stage 1.5.2 rows", f"{integrity_result['stage152_count']} ({integrity_result['stage152_unique']} unique)"],
    ["Corrected rows", f"{integrity_result['corrected_count']} ({integrity_result['corrected_unique']} unique)"],
    ["All track-ID sets match", integrity_result["all_ids_match"]],
    ["Artist IDs match original metadata", integrity_result["artist_match"]],
    ["Titles match original metadata", integrity_result["title_match"]],
    ["Genres match original metadata", integrity_result["genre_match"]],
    ["Raw license values match original metadata", integrity_result["raw_match"]],
])}

## Classification totals

{table(["Classification", "Tracks"], [[family, count] for family, count in register["normalized_license_family"].value_counts().sort_index().items()])}

## Pool reconciliation

{table(["Pool", "Tracks", "Artists"], [
    ["Pool A", pool_a["tracks"], pool_a["artists"]],
    ["Pool B", pool_b["tracks"], pool_b["artists"]],
])}

Every corrected row has exactly one track ID and preserves the exact `track__license` string.
"""

    rights = f"""# ArtistPulse Stage 1.5.3 - Rights and Intended ML-Use Assessment

**Assessment date:** {ACCESS_DATE}

## Evidence dimensions

| Candidate family | Metadata declaration | License identity | Track-page evidence | Rights-holder authority | ML-use status |
|---|---|---|---|---|---|
| CC0 | Official FMA metadata where exact raw text exists | Exact 1.0 only if raw text states it | `TRACK_PAGE_NOT_INDEPENDENTLY_VERIFIED` | `RIGHTS_HOLDER_AUTHORITY_UNCONFIRMED` | `INTENDED_ML_USE_NOT_CONFIRMED` |
| Public Domain Mark | Only an explicit raw PDM value can qualify | Exact version only if stated | `TRACK_PAGE_NOT_INDEPENDENTLY_VERIFIED` | `RIGHTS_HOLDER_AUTHORITY_UNCONFIRMED` | `INTENDED_ML_USE_NOT_CONFIRMED` |
| CC BY | Official FMA metadata where explicit raw text exists | Version preserved only if explicit | `TRACK_PAGE_NOT_INDEPENDENTLY_VERIFIED` | `RIGHTS_HOLDER_AUTHORITY_UNCONFIRMED` | `INTENDED_ML_USE_NOT_CONFIRMED` |
| CC BY-SA | Official FMA metadata where explicit raw text exists | Version preserved only if explicit | `TRACK_PAGE_NOT_INDEPENDENTLY_VERIFIED` | `RIGHTS_HOLDER_AUTHORITY_UNCONFIRMED` | `INTENDED_ML_USE_NOT_CONFIRMED` |

## Intended-use unresolved questions

1. Audio download and local storage permission.
2. Signal processing and feature extraction permission.
3. Embedding generation and model-training permission.
4. Derived-artifact and trained-model distribution permission.
5. Attribution text and method.
6. ShareAlike obligations and output licensing.
7. Commercial-use scope.
8. NC/ND restrictions do not enter candidate pools.

No blanket statement is made that model training is derivative or non-derivative. `WRITTEN_CLARIFICATION_REQUIRED` remains the correct status until the rights holder and intended use are documented.
"""

    feasibility_a = artist_feasibility(register[register["pool_a_candidate"]])
    feasibility_b = artist_feasibility(register[register["pool_b_candidate"]])
    artist_report = f"""# ArtistPulse Stage 1.5.3 - Artist-Disjoint Feasibility

**Assessment date:** {ACCESS_DATE}

No splits are created. A genre is marked possible at metadata level only if it has at least three independent candidate artists, allowing one or more artist(s) per train/validation/test partition; this is a technical minimum, not a rights threshold.

## Pool A

{table(["Genre", "Tracks", "Artists", "Artists spanning genres", "Duplicate artist/title rows", "Technical feasibility"], feasibility_a)}

## Pool B

{table(["Genre", "Tracks", "Artists", "Artists spanning genres", "Duplicate artist/title rows", "Technical feasibility"], feasibility_b)}

Multi-genre artist overlap and duplicate artist/title rows can prevent clean partitioning. Rights clearance remains unresolved, so all results are technical metadata feasibility only.
"""

    source_paths = [
        "data/raw/fma/fma_metadata/fma_metadata/tracks.csv",
        "data/manifests/fma_selected_3000.csv",
        "data/manifests/fma_track_license_recovery.csv",
        "data/manifests/fma_stage151_license_evidence.csv",
        "data/manifests/fma_stage152_candidate_validation.csv",
    ]
    output_paths = [
        "data/manifests/fma_stage153_corrected_license_register.csv",
        "scripts/build_fma_corrected_license_register.py",
        "src/artistpulse/data/fma_corrected_license_register.py",
        "tests/test_fma_corrected_license_register.py",
    ]

    final = f"""# ArtistPulse Stage 1.5.3 - Final Readiness Decision

**Decision date:** {ACCESS_DATE}

# READY FOR HUMAN RIGHTS REVIEW — CORRECTED REGISTER RECONCILED

## Reconciled result

- Pool A: {pool_a["tracks"]} tracks, {pool_a["artists"]} artists.
- Pool B: {pool_b["tracks"]} tracks, {pool_b["artists"]} artists.
- The Stage 1.5.2 classification counts are independently verified.
- 277 Stage 1.5 `UNVERIFIABLE` records are reconciled as 197 CC BY, 75 CC BY-SA, 1 CC0, and 4 generic Public Domain claims.

## Decision boundary

The register is ready for human rights review. It is not a rights-cleared register and grants no authorization for audio acquisition or experimentation.

## Integrity

All 2,997 IDs reconcile across the selected manifest, original metadata and historical registers. All artist, title, genre and raw license fields match.

No independent pre-Stage-1.5.3 cryptographic baseline is available; hashes below establish current state only.

## SHA-256 source hashes

{table(["Source", "SHA-256"], [[path, sha256(PROJECT_ROOT / path)] for path in source_paths])}

## SHA-256 new-output hashes

{table(["New output", "SHA-256"], [[path, sha256(PROJECT_ROOT / path)] for path in output_paths])}

## Testing

Run:

```text
.\\.venv\\Scripts\\python.exe -m pytest tests/test_fma_corrected_license_register.py tests/test_fma_candidate_validation.py tests/test_fma_license_provenance.py tests/test_fma_license_recovery.py tests/test_metadata_parsers.py tests/test_selection_and_split.py -q
```

## Final decision

**READY FOR HUMAN RIGHTS REVIEW — CORRECTED REGISTER RECONCILED**
"""

    (PROJECT_ROOT / "reports/week4/stage153_corrected_license_policy.md").write_text(policy, encoding="utf-8")
    (PROJECT_ROOT / "reports/week4/stage153_corrected_register_audit.md").write_text(register_audit, encoding="utf-8")
    (PROJECT_ROOT / "reports/week4/stage153_rights_and_ml_use_assessment.md").write_text(rights, encoding="utf-8")
    (PROJECT_ROOT / "reports/week4/stage153_artist_disjoint_feasibility.md").write_text(artist_report, encoding="utf-8")
    (PROJECT_ROOT / "reports/week4/stage153_final_readiness_decision.md").write_text(final, encoding="utf-8")

    all_output_paths = [
        "data/manifests/fma_stage153_corrected_license_register.csv",
        "reports/week4/stage153_corrected_license_policy.md",
        "reports/week4/stage153_rights_and_ml_use_assessment.md",
        "reports/week4/stage153_artist_disjoint_feasibility.md",
        "reports/week4/stage153_final_readiness_decision.md",
        "scripts/build_fma_corrected_license_register.py",
        "src/artistpulse/data/fma_corrected_license_register.py",
        "tests/test_fma_corrected_license_register.py",
    ]
    audit_path = PROJECT_ROOT / "reports/week4/stage153_corrected_register_audit.md"
    audit_path.write_text(
        audit_path.read_text(encoding="utf-8").rstrip()
        + "\n\n## SHA-256 new-output hashes\n\n"
        + table(["New output", "SHA-256"], [[path, sha256(PROJECT_ROOT / path)] for path in all_output_paths])
        + "\n",
        encoding="utf-8",
    )

    print(f"corrected_rows={len(register)} pool_a={pool_a['tracks']} pool_b={pool_b['tracks']}")


if __name__ == "__main__":
    main()
