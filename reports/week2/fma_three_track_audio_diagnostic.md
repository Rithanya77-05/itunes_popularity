# FMA Three-Track Audio Diagnostic

## Result

All three files are invalid source audio, not extraction failures or decoder
compatibility problems. Each file is only 1.3–1.8 KB and starts with an ID3v2
tag (`49 44 33 04`), but contains no decodable MPEG audio frames. For every
track, a fresh selective Range read from the remote ZIP matched the local file
byte-for-byte and passed the ZIP Central Directory CRC-32 check. No disk
re-extraction was needed. No replacement tracks were added.

FFprobe and FFmpeg independently reported “Failed to find two consecutive MPEG
audio frames” for every file. The bytes are identical to the remote source, so
this is not evidence of an FFmpeg compatibility issue.

| Track | Genre | Bytes | ZIP CRC-32 (expected = actual) | Remote/local SHA-256 |
|------:|:------|------:|:-------------------------------|:--------------------|
| 99134 | Electronic | 1,298 | `64fb120a` | `4f50e9d23ee21f2e75e77e1ec8ddaa8c6cfab5acc01af8ee73587d33f36e0c20` |
| 108925 | Rock | 1,371 | `171fa487` | `1166c98c8c76dba4df6cfa61a433c7bb641af4a1c79f56b51fe3f7fd7025b2a2` |
| 133297 | Experimental | 1,752 | `d32c319a` | `b61f072413e604baa4bcc07144c2d2ca08ba12f17e35a7f145a865ecfd9a88f1` |

The live ZIP Central Directory reports the same uncompressed sizes and CRCs.
The selective check fetched only the ZIP index and three target byte ranges;
the full archive was not downloaded.

## Decoder diagnostics

FFprobe command: `ffprobe -v error -select_streams a:0 -show_entries stream=sample_rate,channels,duration,codec_name -of json <file>`

FFmpeg command: `ffmpeg -v error -i <file> -f null -`

### Track 99134

```text
FFprobe:
[mp3 @ 000002306b4e2a80] Failed to find two consecutive MPEG audio frames.
D:\music\data\raw\fma_small\099\099134.mp3: Invalid data found when processing input
Exit code: 1

FFmpeg:
[in#0 @ 00000229675b0ac0] Failed to find two consecutive MPEG audio frames.
[in#0 @ 00000229675b0840] Error opening input: Invalid data found when processing input
Error opening input file D:\music\data\raw\fma_small\099\099134.mp3.
Error opening input files: Invalid data found when processing input
Exit code: -1094995529
```

### Track 108925

```text
FFprobe:
[mp3 @ 0000015572774ec0] Failed to find two consecutive MPEG audio frames.
D:\music\data\raw\fma_small\108\108925.mp3: Invalid data found when processing input
Exit code: 1

FFmpeg:
[in#0 @ 0000018976a80280] Failed to find two consecutive MPEG audio frames.
[in#0 @ 0000018976a8e340] Error opening input: Invalid data found when processing input
Error opening input file D:\music\data\raw\fma_small\108\108925.mp3.
Error opening input files: Invalid data found when processing input
Exit code: -1094995529
```

### Track 133297

```text
FFprobe:
[mp3 @ 00000274432108c0] Failed to find two consecutive MPEG audio frames.
D:\music\data\raw\fma_small\133\133297.mp3: Invalid data found when processing input
Exit code: 1

FFmpeg:
[in#0 @ 00000173cd961380] Failed to find two consecutive MPEG audio frames.
[in#0 @ 00000173cd961140] Error opening input: Invalid data found when processing input
Error opening input file D:\music\data\raw\fma_small\133\133297.mp3.
Error opening input files: Invalid data found when processing input
Exit code: -1094995529
```

## Dataset update

The three rows are marked `invalid` and not pipeline-eligible in the integrity
CSV. They were removed from the active selected-track list and Train split.
No other tracks were changed.

- Eligible tracks: **2,997 / 3,000**
- Genre totals: Electronic 374; Experimental 374; Folk 375; Hip-Hop 375;
  Instrumental 375; International 375; Pop 375; Rock 374.
- Split sizes: Train 2,139; Val 429; Test 429.
- CRC mismatches: 0. Missing/corrupted extraction entries: 0.
- Feature extraction and model training were not started.
