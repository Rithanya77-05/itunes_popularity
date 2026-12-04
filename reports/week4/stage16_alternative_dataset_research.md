# ArtistPulse Stage 1.6 - Alternative Dataset Research

**Research date:** 2026-12-03

## Scope

This stage is metadata, documentation and rights review only. No audio, preview, weight or package was acquired.

## Existing evidence reviewed

Stage 14 identified FMA, GTZAN, MagnaTagATune, MTG-Jamendo, MusicCaps, NSynth, MedleyDB, TinySOL and Slakh2100. It found no fully rights-cleared ArtistPulse genre candidate. Stage 15.3 leaves FMA as 273 Pool A and 198 Pool B metadata-screened candidates only, with rights-holder authority and intended ML use unresolved.

This stage reinvestigates five serious alternatives: FSD50K, OpenMIC-2018, NSynth, GTZAN and MagnaTagATune.

## Candidates

### FSD50K

- Official source: https://zenodo.org/records/4060432
- Official license: https://creativecommons.org/licenses/by/4.0/ for the curated dataset as an entity
- Access: open Zenodo files
- Size: 51,197 clips, 108.3 hours, 200 sound-event classes
- Format: PCM 16-bit, 44.1 kHz, mono WAV; 0.3-30 seconds
- Labels: weak, clip-level, multi-label
- Split: development/evaluation; a train/validation split is provided for development
- Artist/performer identity: uploader metadata is included; a verified artist count or performer-disjoint unit is not established

The Zenodo record says individual clips have CC0, CC-BY, CC-BY-NC or CC Sampling+ licenses and provides uploader and clip-license metadata. It explicitly asks for author contact for commercial use or ML competitions. Therefore only a license-filtered research subset could be considered; the dataset-wide CC-BY description does not replace per-record licensing.

### OpenMIC-2018

- Official source: https://zenodo.org/records/1432913
- Repository: https://github.com/cosmir/openmic-2018
- Official license: https://creativecommons.org/licenses/by/4.0/
- Access: open 2.6 GB Zenodo archive
- Size: approximately 20,000 ten-second snippets
- Format: OGG; 20 instrument labels
- Labels: multi-label crowd-sourced instrument annotations
- Artist identity: not established in the official description

The official record states that track metadata contains licenses for each recording. This is potentially useful evidence, but individual recording rights, exact artist mapping and artist-disjoint feasibility still require metadata verification. The task remains instrument recognition rather than music genre/artist classification.

### NSynth

- Official source: https://magenta.tensorflow.org/datasets/nsynth
- Official license: https://creativecommons.org/licenses/by/4.0/
- Access: official TFRecord or JSON/WAV downloads
- Size: 305,979 four-second notes from 1,006 instruments
- Format: 16 kHz, 16-bit WAV or TFRecord
- Labels: instrument family/source/qualities
- Artist identity: instruments are the unit, not artists

NSynth has the clearest rights evidence among the five and commercial use is supported by CC BY subject to attribution. However, it is not an artist-disjoint genre dataset and is unsuitable for ArtistPulse's stated music genre objective.

### GTZAN

- Public archives exist, but no authoritative current rights page or track-level license registry was retrievable.
- Size: 1,000 thirty-second tracks and 10 genres
- Artist identity: unknown
- Labels: mostly single-label genres
- Known provenance and duplicate/corruption issues make it weak for scientifically defensible work.

Public download availability is not rights evidence.

### MagnaTagATune

- Official host: https://mirg.city.ac.uk/codeapps/the-magnatagatune-dataset
- Audio: split MP3 archives, 25,863 clips, 29 seconds each
- Published artist context: 230 artists
- Labels: 188 tags, multi-label
- Artist mapping: not sufficient for a verified clip-to-artist split
- License: no complete current track-level license evidence established

It is a useful tagging benchmark but does not satisfy rights and artist-disjoint gates.

## Rejected candidates

| Candidate | Reason rejected |
|---|---|
| FSD50K | Rights are mixed, NC/Sampling+ clips exist, commercial use requires contact, and it is a sound-event rather than genre/artist dataset. |
| OpenMIC-2018 | Rights depend on individual recording metadata and the task is instrument recognition, not genre. |
| NSynth | Rights are clear, but it is isolated-note instrument synthesis rather than music tracks and has no artist/genre task. |
| GTZAN | No authoritative rights evidence or artist mapping. |
| MagnaTagATune | Rights and exact clip-to-artist mapping remain unresolved. |
