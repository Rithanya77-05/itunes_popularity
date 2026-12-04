import csv
import hashlib
import json
import math
import re
from collections import Counter, defaultdict
from pathlib import Path
from statistics import median


ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "mtg_jamendo" / "metadata" / "raw"
SOURCE_FILE = RAW / "raw_30s_cleantags_50artists.tsv"
SPLIT_FILES = {
    "train": RAW / "autotagging-train.tsv",
    "test": RAW / "autotagging-test.tsv",
    "validation": RAW / "autotagging-validation.tsv",
}
HEADER = ["TRACK_ID", "ARTIST_ID", "ALBUM_ID", "PATH", "DURATION", "TAGS"]
GENRES = (
    "genre---electronic",
    "genre---rock",
    "genre---pop",
    "genre---experimental",
    "genre---classical",
    "genre---jazz",
    "genre---folk",
    "genre---hiphop",
)
CATEGORIES = {"genre", "instrument", "mood/theme"}


def _expand_tag(raw_tag):
    category, separator, values = raw_tag.partition("---")
    if not separator or category not in CATEGORIES or not values:
        raise ValueError(f"Unexpected tag format: {raw_tag!r}")
    expanded = [f"{category}---{value}" for value in values.split(",")]
    if any(not value.rsplit("---", 1)[1] for value in expanded):
        raise ValueError(f"Empty tag value: {raw_tag!r}")
    return expanded


def read_tracks(path):
    records = []
    with path.open("r", encoding="utf-8", newline="") as stream:
        reader = csv.reader(stream, delimiter="\t", strict=True)
        header = next(reader, None)
        if header != HEADER:
            raise ValueError(f"Unexpected header in {path.name}: {header!r}")

        for line_number, row in enumerate(reader, start=2):
            if len(row) < len(HEADER):
                raise ValueError(
                    f"{path.name}:{line_number}: expected at least 6 fields, got {len(row)}"
                )
            track_id, artist_id, album_id, audio_path, duration_raw = row[:5]
            if not all((track_id, artist_id, album_id, audio_path, duration_raw)):
                raise ValueError(f"{path.name}:{line_number}: missing required field")
            if not re.fullmatch(r"track_\d+", track_id):
                raise ValueError(f"{path.name}:{line_number}: invalid track ID {track_id!r}")
            if not re.fullmatch(r"artist_\d+", artist_id):
                raise ValueError(f"{path.name}:{line_number}: invalid artist ID {artist_id!r}")
            if not re.fullmatch(r"album_\d+", album_id):
                raise ValueError(f"{path.name}:{line_number}: invalid album ID {album_id!r}")
            duration = float(duration_raw)
            if not math.isfinite(duration) or duration < 30:
                raise ValueError(f"{path.name}:{line_number}: invalid duration {duration_raw!r}")
            if not re.fullmatch(r"\d+/\d+\.mp3", audio_path):
                raise ValueError(f"{path.name}:{line_number}: invalid metadata path {audio_path!r}")

            tags = []
            for raw_tag in row[5:]:
                if not raw_tag:
                    raise ValueError(f"{path.name}:{line_number}: empty tag field")
                tags.extend(_expand_tag(raw_tag))
            if not tags:
                raise ValueError(f"{path.name}:{line_number}: missing tags")

            records.append(
                {
                    "track_id": track_id,
                    "artist_id": artist_id,
                    "album_id": album_id,
                    "path": audio_path,
                    "duration": duration,
                    "tags": set(tags),
                    "tag_field_count": len(row) - 5,
                }
            )
    return records


def build_audit_summary():
    source = read_tracks(SOURCE_FILE)
    source_by_id = {row["track_id"]: row for row in source}
    if len(source_by_id) != len(source):
        raise ValueError("Duplicate track IDs in source metadata")

    genre_tracks = Counter()
    genre_artist_sets = {tag: set() for tag in GENRES}
    genre_track_sets = {tag: set() for tag in GENRES}
    selected_per_track = Counter()
    artist_tracks = Counter()
    artist_genres = defaultdict(set)
    mood_tracks = Counter()
    mood_artists = defaultdict(set)
    source_tags = set()
    exclusive_genre_tracks = Counter()
    exclusive_genre_artists = {tag: set() for tag in GENRES}
    strict_genre_tracks = Counter()
    strict_genre_artists = {tag: set() for tag in GENRES}
    tag_field_counts = Counter()

    for row in source:
        artist_tracks[row["artist_id"]] += 1
        source_tags.update(row["tags"])
        tag_field_counts[row["tag_field_count"]] += 1
        selected = row["tags"].intersection(GENRES)
        selected_per_track[len(selected)] += 1
        if len(selected) == 1:
            label = next(iter(selected))
            exclusive_genre_tracks[label] += 1
            exclusive_genre_artists[label].add(row["artist_id"])
            all_genre_tags = {
                tag for tag in row["tags"] if tag.startswith("genre---")
            }
            if all_genre_tags == {label}:
                strict_genre_tracks[label] += 1
                strict_genre_artists[label].add(row["artist_id"])
        for tag in selected:
            genre_tracks[tag] += 1
            genre_track_sets[tag].add(row["track_id"])
            genre_artist_sets[tag].add(row["artist_id"])
            artist_genres[row["artist_id"]].add(tag)
        for tag in row["tags"]:
            if tag.startswith("mood/theme---"):
                mood_tracks[tag] += 1
                mood_artists[tag].add(row["artist_id"])

    cooccurrence = {}
    artist_overlap = {}
    for left in GENRES:
        cooccurrence[left] = {
            right: len(genre_track_sets[left] & genre_track_sets[right])
            for right in GENRES
        }
        artist_overlap[left] = {
            right: len(genre_artist_sets[left] & genre_artist_sets[right])
            for right in GENRES
        }

    split_data = {}
    split_ids = {}
    split_artists = {}
    split_tags = set()
    for name, path in SPLIT_FILES.items():
        rows = read_tracks(path)
        ids = [row["track_id"] for row in rows]
        if len(set(ids)) != len(ids):
            raise ValueError(f"Duplicate track IDs in official {name} split")
        for row in rows:
            source_row = source_by_id.get(row["track_id"])
            if source_row is None:
                raise ValueError(f"Split track absent from source: {row['track_id']}")
            if source_row["artist_id"] != row["artist_id"]:
                raise ValueError(f"Track-to-artist mismatch: {row['track_id']}")
        split_data[name] = rows
        split_ids[name] = set(ids)
        split_artists[name] = {row["artist_id"] for row in rows}
        for row in rows:
            split_tags.update(row["tags"])

    split_pairwise = {}
    artist_pairwise = {}
    split_genres = {}
    split_exclusive_genres = {}
    split_strict_genres = {}
    for left in SPLIT_FILES:
        split_genres[left] = {}
        split_exclusive_genres[left] = {}
        split_strict_genres[left] = {}
        for tag in GENRES:
            tracks = [
                row for row in split_data[left]
                if tag in row["tags"]
            ]
            split_genres[left][tag] = {
                "tracks": len(tracks),
                "artists": len({row["artist_id"] for row in tracks}),
            }
            exclusive = [
                row for row in split_data[left]
                if row["tags"].intersection(GENRES) == {tag}
            ]
            strict = [
                row for row in exclusive
                if {value for value in row["tags"] if value.startswith("genre---")} == {tag}
            ]
            split_exclusive_genres[left][tag] = {
                "tracks": len(exclusive),
                "artists": len({row["artist_id"] for row in exclusive}),
            }
            split_strict_genres[left][tag] = {
                "tracks": len(strict),
                "artists": len({row["artist_id"] for row in strict}),
            }
        for right in SPLIT_FILES:
            split_pairwise[f"{left}/{right}"] = len(split_ids[left] & split_ids[right])
            artist_pairwise[f"{left}/{right}"] = len(
                split_artists[left] & split_artists[right]
            )

    split_union = set().union(*split_ids.values())
    source_ids = set(source_by_id)
    missing_from_splits = source_ids - split_union
    missing_reason_counts = Counter(
        "all_source_tags_absent_from_split_vocabulary"
        if not (source_by_id[track_id]["tags"] & split_tags)
        else "has_tag_in_split_vocabulary_but_track_not_in_split"
        for track_id in missing_from_splits
    )

    mood_cover_tracks = {
        row["track_id"]
        for row in source
        if any(tag.startswith("mood/theme---") for tag in row["tags"])
    }
    mood_cover_artists = {
        row["artist_id"]
        for row in source
        if any(tag.startswith("mood/theme---") for tag in row["tags"])
    }
    per_artist_counts = sorted(artist_tracks.values())
    exact_30_second_tracks = sum(row["duration"] == 30 for row in source)

    return {
        "source": {
            "rows": len(source),
            "unique_tracks": len(source_by_id),
            "unique_artists": len(artist_tracks),
            "missing_required_values": 0,
            "duration_exactly_30_seconds": exact_30_second_tracks,
            "tag_vocabulary_size": len(source_tags),
            "tag_field_count_distribution": dict(sorted(tag_field_counts.items())),
            "artist_track_distribution": {
                "single_track_artists": sum(count == 1 for count in per_artist_counts),
                "minimum": min(per_artist_counts),
                "median": median(per_artist_counts),
                "mean": sum(per_artist_counts) / len(per_artist_counts),
                "maximum": max(per_artist_counts),
                "top_10": artist_tracks.most_common(10),
            },
            "genre_counts": {
                tag: {
                    "tracks": genre_tracks[tag],
                    "artists": len(genre_artist_sets[tag]),
                }
                for tag in GENRES
            },
            "selected_genres_per_track": dict(sorted(selected_per_track.items())),
            "tracks_with_multiple_selected_genres": sum(
                count for label_count, count in selected_per_track.items()
                if label_count > 1
            ),
            "tracks_with_none_of_selected_genres": selected_per_track[0],
            "exactly_one_selected_genre": {
                tag: {
                    "tracks": exclusive_genre_tracks[tag],
                    "artists": len(exclusive_genre_artists[tag]),
                }
                for tag in GENRES
            },
            "only_one_genre_tag_in_source": {
                tag: {
                    "tracks": strict_genre_tracks[tag],
                    "artists": len(strict_genre_artists[tag]),
                }
                for tag in GENRES
            },
            "genre_track_cooccurrence": cooccurrence,
            "genre_artist_overlap": artist_overlap,
            "artists_with_multiple_selected_genres": sum(
                len(tags) > 1 for tags in artist_genres.values()
            ),
            "artist_genre_count_distribution": dict(
                sorted(Counter(len(tags) for tags in artist_genres.values()).items())
            ),
            "mood_theme": {
                "unique_tags": len(mood_tracks),
                "tracks_with_any": len(mood_cover_tracks),
                "artists_with_any": len(mood_cover_artists),
                "top_20_tags": [
                    {
                        "tag": tag,
                        "tracks": mood_tracks[tag],
                        "artists": len(mood_artists[tag]),
                    }
                    for tag, _ in mood_tracks.most_common(20)
                ],
            },
        },
        "splits": {
            name: {
                "rows": len(split_data[name]),
                "unique_tracks": len(split_ids[name]),
                "unique_artists": len(split_artists[name]),
                "genres": split_genres[name],
                "exactly_one_selected_genre": split_exclusive_genres[name],
                "only_one_genre_tag_in_source": split_strict_genres[name],
            }
            for name in SPLIT_FILES
        },
        "split_pairwise_track_overlap": split_pairwise,
        "split_pairwise_artist_overlap": artist_pairwise,
        "split_union_tracks": len(split_union),
        "source_tracks_missing_from_splits": len(missing_from_splits),
        "missing_from_split_reason_counts": dict(missing_reason_counts),
        "missing_from_split_sample": sorted(missing_from_splits)[:20],
        "split_tracks_absent_from_source": 0,
        "track_artist_mismatches": 0,
    }


def test_source_metadata_integrity():
    rows = read_tracks(SOURCE_FILE)
    ids = [row["track_id"] for row in rows]
    assert len(rows) == 55609
    assert len(ids) == len(set(ids))
    assert len({row["artist_id"] for row in rows}) > 0
    assert sum(row["duration"] == 30 for row in rows) == 47


def test_manifest_files_match_pinned_git_blobs_and_sha256():
    dataset_root = ROOT / "data" / "mtg_jamendo"
    manifest_path = dataset_root / "metadata" / "acquisition_manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8-sig"))
    assert manifest["pinned_commit"] == "cafd8e20c265ed84f1e61f1c875327971f43a62f"
    assert manifest["license"]["metadata"] == "CC BY-NC-SA 4.0"
    assert manifest["acquisition_scope"].startswith("Metadata only")

    listed_files = set()
    for entry in manifest["files"]:
        path = dataset_root / Path(entry["relative_path"])
        payload = path.read_bytes()
        git_header = f"blob {len(payload)}\0".encode("ascii")
        git_blob = hashlib.sha1(git_header + payload).hexdigest()
        sha256 = hashlib.sha256(payload).hexdigest()
        assert len(payload) == entry["expected_size_bytes"] == entry["actual_size_bytes"]
        assert git_blob == entry["official_git_blob_sha1"]
        assert sha256 == entry["sha256"]
        assert entry["verification_result"] == "PASS_SIZE_AND_PINNED_GIT_BLOB_NO_FILTERS"
        listed_files.add(path.name)
    assert listed_files == {path.name for path in RAW.glob("*.tsv")}


def test_published_genre_marginals_match_parsed_metadata():
    summary = build_audit_summary()["source"]["genre_counts"]
    expected = {
        "genre---electronic": (16480, 1546),
        "genre---rock": (6865, 1019),
        "genre---pop": (7805, 993),
        "genre---experimental": (3941, 598),
        "genre---classical": (5602, 567),
        "genre---jazz": (2371, 402),
        "genre---folk": (2498, 347),
        "genre---hiphop": (2657, 335),
    }
    observed = {
        tag: (value["tracks"], value["artists"])
        for tag, value in summary.items()
    }
    assert observed == expected


def test_official_splits_are_track_and_artist_disjoint_and_consistent():
    summary = build_audit_summary()
    assert all(value == 0 for key, value in summary["split_pairwise_track_overlap"].items()
               if key.split("/")[0] != key.split("/")[1])
    assert all(value == 0 for key, value in summary["split_pairwise_artist_overlap"].items()
               if key.split("/")[0] != key.split("/")[1])
    assert summary["split_tracks_absent_from_source"] == 0
    assert summary["track_artist_mismatches"] == 0


def test_official_split_exclusions_have_no_retained_split_tags():
    summary = build_audit_summary()
    reasons = summary["missing_from_split_reason_counts"]
    assert reasons.get("has_tag_in_split_vocabulary_but_track_not_in_split", 0) == 0
