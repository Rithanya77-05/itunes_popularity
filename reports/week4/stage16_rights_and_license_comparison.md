# ArtistPulse Stage 1.6 - Rights and License Comparison

**Verification date:** 2026-12-03

## Rights evidence standard

The mandatory gate requires explicit support for audio download/storage, processing, feature extraction, training/evaluation, embeddings, derived-artifact distribution and model distribution. No candidate can pass if one of these is contradicted or if individual recordings remain unverified.

## Source evidence

| Candidate | Official URL | Official license evidence | What it proves | What it does not prove |
|---|---|---|---|---|
| FSD50K | https://zenodo.org/records/4060432 | Zenodo record: CC0/CC-BY/CC-BY-NC/CC Sampling+ individual clips; curated dataset described with a CC-BY dataset license | Clip-license mapping and attribution metadata are provided | It does not grant commercial use for all clips or automatically permit every ML competition; author contact is requested |
| OpenMIC-2018 | https://zenodo.org/records/1432913 | Spotify AB releases the dataset under CC-BY 4.0; metadata includes per-record licenses | Dataset-level download and reuse under CC-BY with attribution | It does not establish that source-recording rights or artist authority are all identical |
| NSynth | https://magenta.tensorflow.org/datasets/nsynth | Google Inc. releases NSynth under CC-BY 4.0 | Audio and dataset may be shared/adapted for commercial purposes subject to attribution | It does not change third-party model/encoder licenses or independently prove every commercial downstream component |
| GTZAN | https://marsyas.info/downloads/datasets.html | No authoritative current audio license found | Archive availability only | Download/storage, processing, training and distribution are unverified |
| MagnaTagATune | https://mirg.city.ac.uk/codeapps/the-magnatagatune-dataset | Host provides audio, clips and annotations but no complete license evidence | Public research archive structure | Individual recordings, artist authority and track-license coverage |

Creative Commons references:

- CC-BY 4.0: https://creativecommons.org/licenses/by/4.0/
- CC-BY-NC 4.0: https://creativecommons.org/licenses/by-nc/4.0/

## Activity-by-candidate result

| Activity | FSD50K | OpenMIC-2018 | NSynth | GTZAN | MagnaTagATune |
|---|---|---|---|---|---|
| Free download | Conditional | Yes | Yes | Public mirror only | Public archive |
| Audio storage | Per-record license | Per-record license metadata needed | CC-BY supported | Unverified | Unverified |
| Signal processing | A filtered subset may support it | Dataset-level CC-BY plus source-recording review | CC-BY supported | Unverified | Unverified |
| ML training/evaluation | License-filtered subset; commercial/competition contact needed | Mixed source recording rights need review | CC-BY supported subject to attribution | Unverified | Unverified |
| Embedding generation | Not separately explicit for all clips | Not explicit for source recordings | Dataset CC-BY does not clear third-party encoders | Unverified | Unverified |
| Derived/model distribution | Unresolved for NC/Sampling+ and whole-dataset terms | Attribution; source-recording restrictions unresolved | Attribution required; third-party components remain separate | Unverified | Unverified |

## Candidate classifications

- FSD50K: `CONDITIONALLY_SUPPORTED`
- OpenMIC-2018: `CONDITIONALLY_SUPPORTED`
- NSynth: `RIGHTS_SUPPORTED_FOR_INTENDED_USE` only for its own dataset and stated CC-BY scope
- GTZAN: `RIGHTS_UNCLEAR`
- MagnaTagATune: `RIGHTS_UNCLEAR`

No candidate receives `RIGHTS_SUPPORTED_FOR_INTENDED_USE` for the complete ArtistPulse genre/artist workflow.
