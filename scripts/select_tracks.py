"""
Week 2 Script: Deterministic 3,000-track selection from FMA Small metadata.

Strategy:
  - Target 375 tracks per genre (8 genres × 375 = 3,000).
  - Cap any single artist at max_tracks_per_artist to prevent dominance.
  - Within each genre: sort by artist track-count (ascending) then sample
    to spread coverage across artists before hitting the cap.
  - Fully reproducible via fixed random seed.
  - Preserves original FMA track IDs, artist IDs, and all metadata.

Outputs:
  data/manifests/fma_selected_3000.csv
  data/manifests/fma_selection_summary.json
"""

from __future__ import annotations

import json
import logging
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from artistpulse.utils.config import load_config, resolve_path
from artistpulse.utils.logging_utils import setup_logging
from artistpulse.utils.seed import set_seed


def _find_tracks_csv(base_dir: Path) -> Path:
    for candidate in (
        base_dir / "tracks.csv",
        base_dir / "fma_metadata" / "tracks.csv",
    ):
        if candidate.is_file():
            return candidate
    raise FileNotFoundError(f"tracks.csv not found under {base_dir}")


def select_tracks(
    tracks_csv: Path,
    n_per_genre: int = 375,
    max_tracks_per_artist: int = 10,
    seed: int = 42,
    logger: logging.Logger | None = None,
) -> pd.DataFrame:
    """Return a reproducible 3,000-track subset of FMA Small.

    Args:
        tracks_csv: Path to FMA metadata tracks.csv (multi-level header).
        n_per_genre: Target tracks per genre (8 × 375 = 3,000).
        max_tracks_per_artist: Hard cap per artist within each genre slice.
        seed: Random seed for reproducibility.
        logger: Optional logger.

    Returns:
        DataFrame with columns:
          track_id, genre_top, artist_id, track_title,
          album_id, track_duration, track_number
    """
    rng = np.random.default_rng(seed)

    df = pd.read_csv(tracks_csv, index_col=0, header=[0, 1], low_memory=False)
    df.index.name = "track_id"

    # Filter to FMA Small subset only
    small_mask = df["set"]["subset"] == "small"
    small = df[small_mask].copy()

    genre_col = small["track"]["genre_top"]
    artist_col = small["artist"]["id"]
    title_col = small["track"]["title"]
    duration_col = small["track"]["duration"]
    album_col = small["album"]["id"]

    genres = sorted(genre_col.dropna().unique())
    if logger:
        logger.info(
            "FMA Small: %d tracks, %d genres, %d unique artists",
            len(small),
            len(genres),
            artist_col.nunique(),
        )

    # Flatten multi-level DataFrame into a plain working copy to avoid
    # MultiIndex column-assignment issues with Pandas 3+.
    flat = pd.DataFrame({
        "track_id": small.index.astype(int),
        "genre_top": genre_col.values,
        "artist_id": artist_col.values,
        "track_title": title_col.values,
        "duration": duration_col.values,
        "album_id": album_col.values,
    }).reset_index(drop=True)

    selected_rows: list[pd.DataFrame] = []
    genre_stats: dict[str, dict] = {}

    for genre in genres:
        gdf = flat[flat["genre_top"] == genre].copy()

        # Count how many tracks each artist contributes in this genre
        artist_counts = gdf["artist_id"].value_counts()
        gdf["artist_track_count"] = gdf["artist_id"].map(artist_counts)

        # Shuffle within genre first (reproducible), then stable-sort by
        # artist track count ascending → maximises artist diversity.
        order = rng.permutation(len(gdf))
        gdf = gdf.iloc[order].reset_index(drop=True)
        gdf = gdf.sort_values("artist_track_count", kind="stable").reset_index(drop=True)

        # Apply per-artist cap
        kept: list[int] = []
        artist_taken: dict = {}
        for i, row in gdf.iterrows():
            aid = row["artist_id"]
            # aid may be NaN → treat as unique group
            key = aid if pd.notna(aid) else f"_nan_{i}"
            taken = artist_taken.get(key, 0)
            if taken < max_tracks_per_artist:
                kept.append(i)
                artist_taken[key] = taken + 1
            if len(kept) >= n_per_genre:
                break

        gdf_sel = gdf.loc[kept]
        actual = len(gdf_sel)
        artists_used = gdf_sel["artist_id"].nunique()

        if logger:
            logger.info(
                "Genre %-15s: selected %d / %d tracks, %d artists (cap=%d)",
                genre, actual, len(gdf), artists_used, max_tracks_per_artist,
            )
        genre_stats[genre] = {
            "available": int(len(gdf)),
            "selected": int(actual),
            "unique_artists": int(artists_used),
            "max_per_artist_cap": max_tracks_per_artist,
        }
        selected_rows.append(gdf_sel[["track_id", "genre_top", "artist_id",
                                      "track_title", "album_id", "duration"]])

    result = pd.concat(selected_rows, ignore_index=True)
    result = result.rename(columns={"duration": "track_duration"})
    result["track_id"] = result["track_id"].astype(int)
    out = result.sort_values("track_id").reset_index(drop=True)
    return out, genre_stats


def main() -> None:
    cfg = load_config()
    root = Path(cfg["_project_root"])
    set_seed(cfg["project"]["seed"])
    logger = setup_logging(
        "artistpulse.select_tracks",
        cfg["logging"]["level"],
        root / cfg["logging"]["log_file"],
    )

    tracks_csv = _find_tracks_csv(root / cfg["datasets"]["fma"]["metadata_extract_dir"])
    manifests_dir = resolve_path(cfg, "manifests_dir")
    manifests_dir.mkdir(parents=True, exist_ok=True)

    n_per_genre = cfg.get("selection", {}).get("n_per_genre", 375)
    max_per_artist = cfg.get("selection", {}).get("max_tracks_per_artist", 10)
    seed = int(cfg["project"]["seed"])

    logger.info(
        "Selecting tracks: n_per_genre=%d, max_per_artist=%d, seed=%d",
        n_per_genre, max_per_artist, seed,
    )

    selected_df, genre_stats = select_tracks(
        tracks_csv=tracks_csv,
        n_per_genre=n_per_genre,
        max_tracks_per_artist=max_per_artist,
        seed=seed,
        logger=logger,
    )

    out_csv = manifests_dir / "fma_selected_3000.csv"
    selected_df.to_csv(out_csv, index=False)
    logger.info("Saved selection CSV → %s (%d tracks)", out_csv, len(selected_df))

    summary = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "seed": seed,
        "n_per_genre_target": n_per_genre,
        "max_tracks_per_artist": max_per_artist,
        "total_selected": int(len(selected_df)),
        "total_genres": len(genre_stats),
        "unique_artists": int(selected_df["artist_id"].nunique()),
        "genre_stats": genre_stats,
        "output_csv": str(out_csv.relative_to(root)),
    }
    (manifests_dir / "fma_selection_summary.json").write_text(
        json.dumps(summary, indent=2), encoding="utf-8"
    )
    logger.info("Saved selection summary JSON.")

    # Print a tidy report
    print("\n=== Track Selection Report ===")
    print(f"Total selected: {len(selected_df)}")
    print(f"Unique artists: {selected_df['artist_id'].nunique()}")
    print("\nGenre breakdown:")
    for genre, stats in genre_stats.items():
        print(
            f"  {genre:<16}: {stats['selected']:>4} tracks  "
            f"({stats['unique_artists']:>3} artists)"
        )


if __name__ == "__main__":
    main()
