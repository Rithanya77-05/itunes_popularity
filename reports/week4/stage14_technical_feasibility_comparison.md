# Stage 1.4 - Technical Feasibility Comparison

**Scope:** Technical suitability is reported independently of rights eligibility.

## Comparison

| Candidate | Tracks/clips/notes | Artist or entity unit | Genre labels | Multi-label | Artist-disjoint evidence | Size/download | Metadata quality | Technical assessment |
|---|---:|---:|---:|---|---|---|---|---|
| FMA | 106,574; 8,000 small | 16,341 | 161 hierarchical / 8 small top-level | Yes | Strong official and SGKF metadata | 30 s or full-length MP3 archives | Strong track/artist/genre/license fields | Best genre task fit |
| GTZAN | 1,000 | UNKNOWN | 10 | Mostly single-label | No established official artist mapping | 30 s fragments | Low-to-medium and provenance weak | Easy baseline; poor disjoint evidence |
| MagnaTagATune | 25,863 | 230 | Tag/genre subset | Yes | Not verified by clip/artist mapping | 29 s MP3 clips | Good tags; noisy and synonym-rich | Good tagging fit; artist risk |
| MTG-Jamendo | 39,532 local candidate | 3,034 | Local Design A has 8 genres; tags/moods are broader | Yes | Existing official split artist-disjoint | 30 s metadata/audio-compatible | Strong track/artist/album/tag fields | Strong native fit, rights not verified |
| MusicCaps | 5.5k pairs | UNKNOWN | Text/aspect labels | Yes in descriptions | No artist IDs or audio source split | 10 s YouTube intervals | Excellent captions | Not a direct download or artist-disjoint dataset |
| NSynth | 305,979 | 1,006 instruments | Instrument families, not genres | Qualities multi-label | Instrument-disjoint official split | 4 s 16 kHz WAV | Excellent structured metadata | Excellent instrument benchmark; wrong task |
| MedleyDB | 122 / 196 | UNKNOWN | 9 listed for original | Instrument/melody; limited genre | Not established | 44.1 kHz multitracks | Strong annotations | Technically rich but small/restricted |
| TinySOL | 2,913 | 14 instruments | Instrument families | Multi-dimensional, not genre | Official 5-fold, but not artist-disjoint | 44.1 kHz 2-10 s WAV | Excellent | Strong instrument task; too small for genre |
| Slakh2100 | 2,100 mixtures | 187 patches | 34 instrument classes | Multi-source stems | No artist disjoint; duplicate-MIDI risk | 105 GB / 500 GB WAV | Strong source metadata | High storage cost; wrong task and synthesized |

## Artist-disjoint feasibility

- **FMA:** Track artist ID and duplicate/title checks support artist-disjoint splits. Local small-candidate data has zero artist overlap across official train/validation/test. 135 duplicate title/artist rows remain a duplicate risk and require verification.
- **GTZAN:** Artist count and artist identifier are unknown. A defensible artist-disjoint split cannot be constructed from established official evidence.
- **MagnaTagATune:** 230 artists are published, but exact clip-to-artist mapping is not verified in this stage. Repeated songs/clips and unknown artist concentration are blockers.
- **MTG-Jamendo:** Existing metadata candidate pool has 39,532 tracks and 3,034 artists. Official splits are artist-disjoint in metadata. The strict rights-filtered cohort is empty, so no rights-feasible artist-disjoint pilot exists yet.
- **MusicCaps:** YouTube ytid and time interval are available, but artist ID, artist concentration and duplicate coverage are unknown.
- **NSynth:** Instrument rather than artist is the official unit. The official split excludes instrument overlap and is therefore disjoint on instrument, not artist.
- **MedleyDB:** Artist/performer IDs and overlap are not established in the reviewed source.
- **TinySOL:** Recorded by SOL/IRCAM instruments rather than named commercial artists. No artist-disjoint unit can be inferred.
- **Slakh2100:** Track, MIDI and patch IDs exist. Named-artist disjointness is unavailable; duplicate MIDI files are explicitly identified across releases/splits.

## Multi-label and native-direction fit

FMA and MTG-Jamendo are the strongest preservation of ArtistPulse's native genre-multi-label direction. MagnaTagATune is a strong multi-label tagging dataset but with weaker rights and artist-ID evidence. MusicCaps is richly multi-labeled in text/aspects but lacks standalone audio rights and a clear artist-disjoint unit. NSynth, TinySOL and Slakh2100 are multi-label or multi-source in instrument dimensions but are not genre/artist datasets.

## Data-quality risks

- FMA: missing five small-subset licenses, duplicate title/artist rows, and track-license verification dependency.
- GTZAN: unknown artist mapping and known historical quality/provenance caveats.
- MagnaTagATune: noisy user tags, synonym variants, repeated clips/songs and unknown performer rights.
- MTG-Jamendo: missing track-license data in acquired metadata, ID crosswalk uncertainty and duplicate/tag noise.
- MusicCaps: YouTube availability/removal, content rights, sampling windows and unknown artist duplication.
- NSynth: not music tracks and instrument-level rather than artist-level generalization.
- MedleyDB: small size and request-gated access.
- TinySOL: 14 instruments and limited task scope.
- Slakh2100: duplicate MIDI contamination and 105-500 GB storage burden.

