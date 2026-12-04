"""Unit tests for remote selective ZIP parsing, range merging, decompression, and CRC-32."""

from __future__ import annotations

import io
import struct
import zipfile
import zlib

import pytest

from artistpulse.data.remote_zip import (
    ZIP_BZIP2,
    ZIP_DEFLATED,
    ZIP_STORED,
    RemoteZipEntry,
    build_merged_ranges,
    decompress_entry_payload,
    extract_entry_from_buffer,
    parse_central_directory,
)


def _build_synthetic_zip(files: list[tuple[str, bytes, int]]) -> bytes:
    """Create an in-memory ZIP with explicit compression methods per file."""
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        for name, data, comp_type in files:
            info = zipfile.ZipInfo(name)
            info.compress_type = comp_type
            zf.writestr(info, data, compress_type=comp_type)
    return buf.getvalue()


def _extract_cd_bytes(zip_bytes: bytes) -> bytes:
    eocd_pos = zip_bytes.rfind(b"PK\x05\x06")
    assert eocd_pos != -1
    _, _, _, _, _, cd_size, cd_offset, _ = struct.unpack(
        "<4sHHHHIIH", zip_bytes[eocd_pos : eocd_pos + 22]
    )
    return zip_bytes[cd_offset : cd_offset + cd_size]


def test_central_directory_lookup_and_offsets():
    payload_a = b"A" * 5000 + b"12345"
    payload_b = b"B" * 4000 + b"67890"
    zbytes = _build_synthetic_zip([
        ("fma_small/000/000002.mp3", payload_a, ZIP_BZIP2),
        ("fma_small/000/000005.mp3", payload_b, ZIP_DEFLATED),
    ])
    cd = _extract_cd_bytes(zbytes)
    entries = parse_central_directory(cd)

    assert "fma_small/000/000002.mp3" in entries
    assert "fma_small/000/000005.mp3" in entries
    assert entries["fma_small/000/000002.mp3"].compress_method == ZIP_BZIP2
    assert entries["fma_small/000/000005.mp3"].compress_method == ZIP_DEFLATED
    assert entries["fma_small/000/000002.mp3"].crc32 == (zlib.crc32(payload_a) & 0xFFFFFFFF)


def test_extract_entry_from_buffer_bzip2_deflated_stored():
    samples = [
        ("fma_small/000/000001.mp3", b"stored audio bytes " * 100, ZIP_STORED),
        ("fma_small/000/000002.mp3", b"deflated audio bytes " * 100, ZIP_DEFLATED),
        ("fma_small/000/000003.mp3", b"bzip2 audio bytes " * 100, ZIP_BZIP2),
    ]
    zbytes = _build_synthetic_zip(samples)
    entries = parse_central_directory(_extract_cd_bytes(zbytes))

    for name, expected_bytes, _ in samples:
        entry = entries[name]
        # Slice only the estimated local span from the full buffer
        slice_start = entry.local_header_offset
        slice_end = min(len(zbytes), entry.estimated_span_end)
        raw, missing = extract_entry_from_buffer(zbytes[slice_start:slice_end], slice_start, entry)
        assert missing is None
        assert raw == expected_bytes


def test_crc_mismatch_raises():
    zbytes = bytearray(_build_synthetic_zip([("fma_small/000/000002.mp3", b"hello world" * 50, ZIP_BZIP2)]))
    entries = parse_central_directory(_extract_cd_bytes(bytes(zbytes)))
    entry = entries["fma_small/000/000002.mp3"]
    # Corrupt the expected CRC on the entry metadata
    bad_entry = RemoteZipEntry(
        filename=entry.filename,
        compress_method=entry.compress_method,
        crc32=entry.crc32 ^ 0xFFFFFFFF,
        compressed_size=entry.compressed_size,
        uncompressed_size=entry.uncompressed_size,
        local_header_offset=entry.local_header_offset,
    )
    with pytest.raises(ValueError, match="CRC-32 mismatch"):
        extract_entry_from_buffer(bytes(zbytes), 0, bad_entry)


def test_range_merging_and_gap_threshold():
    e1 = RemoteZipEntry("a.mp3", ZIP_BZIP2, 1, 1000, 1200, local_header_offset=100)
    e2 = RemoteZipEntry("b.mp3", ZIP_BZIP2, 2, 1000, 1200, local_header_offset=2000)
    e3 = RemoteZipEntry("c.mp3", ZIP_BZIP2, 3, 1000, 1200, local_header_offset=500_000)

    batches = build_merged_ranges([e3, e1, e2], archive_size=1_000_000, max_gap_bytes=5000)
    assert len(batches) == 2
    assert len(batches[0].entries) == 2
    assert batches[0].start == 100
    assert len(batches[1].entries) == 1
    assert batches[1].start == 500_000


def test_unsupported_compression_method_raises():
    with pytest.raises(NotImplementedError):
        decompress_entry_payload(99, b"dummy")
