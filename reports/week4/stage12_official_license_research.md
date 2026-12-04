# Stage 1.2 — Official License Research

**Review date:** 2026-11-29  
**Pinned MTG-Jamendo commit:** `cafd8e20c265ed84f1e61f1c875327971f43a62f`  
**Purpose:** Research official dataset-level and Creative Commons license information for a future, separately approved audio experiment. This is not legal advice or an audio acquisition authorization.

## Input integrity and local evidence

The four existing TSVs passed manifest SHA-256, byte-size, pinned-URL, and inventory checks before analysis. The source schema contains track ID, artist ID, album ID, audio path, duration and tags; it does not contain track title, album title, individual audio license identifier, license URL, or track-page URL. The two official split TSVs provide split membership, not individual audio rights.

| Input file | SHA-256 | Bytes | Pinned source |
| --- | --- | --- | --- |
| `autotagging-test.tsv` | `c80e43416e89afc0b2656848e9d4d6f076ca0426003d7e0148ac8cdc6254d366` | 1611903 | `https://raw.githubusercontent.com/MTG/mtg-jamendo-dataset/cafd8e20c265ed84f1e61f1c875327971f43a62f/data/splits/split-0/autotagging-test.tsv` |
| `autotagging-train.tsv` | `3b6766ee0a0aea01fa2c2c34769cb3873c0adc04378bba35912edad37077f42b` | 4461782 | `https://raw.githubusercontent.com/MTG/mtg-jamendo-dataset/cafd8e20c265ed84f1e61f1c875327971f43a62f/data/splits/split-0/autotagging-train.tsv` |
| `autotagging-validation.tsv` | `b93639bc4f716148e7a41e35e9a1d73058a0b9e65c1cc723b66e9e72726072a7` | 1680437 | `https://raw.githubusercontent.com/MTG/mtg-jamendo-dataset/cafd8e20c265ed84f1e61f1c875327971f43a62f/data/splits/split-0/autotagging-validation.tsv` |
| `raw_30s_cleantags_50artists.tsv` | `a30655f45f4a7b4f9dba2d6b51d78733be33687eae3e8b9795e2234d54ef4e56` | 7807534 | `https://raw.githubusercontent.com/MTG/mtg-jamendo-dataset/cafd8e20c265ed84f1e61f1c875327971f43a62f/data/raw_30s_cleantags_50artists.tsv` |

No metadata was repaired, no additional metadata archive was acquired, and no track URL was constructed from an ID or audio path. The additional `raw.meta.tsv` mentioned in the official documentation (which includes titles and track URLs) and the official license index are not present in the Stage 1.0 local acquisition. The GitHub page for the pinned `audio_licenses.txt` identifies a 12.1 MB file but says it cannot render the file in the page view; no individual rows were available from the current local sources. Therefore **zero individual track licenses or pages were verified** in this stage. No sample was substituted for full coverage.

## Official MTG-Jamendo evidence

The official [dataset documentation](https://mtg.github.io/mtg-jamendo-dataset/) describes the recordings as music available on Jamendo under Creative Commons licenses and states that uploader-provided tags are used. It describes the audio formats and official distribution tooling. That establishes technical distribution, not an unrestricted right to download, retain or process every recording.

The [pinned repository README](https://github.com/MTG/mtg-jamendo-dataset/blob/cafd8e20c265ed84f1e61f1c875327971f43a62f/README.md) states that:

- Metadata is licensed under CC BY-NC-SA 4.0.
- Audio is under individual Creative Commons licenses, with details referenced in [`audio_licenses.txt`](https://github.com/MTG/mtg-jamendo-dataset/blob/cafd8e20c265ed84f1e61f1c875327971f43a62f/audio_licenses.txt).
- The dataset is solely for non-commercial research and academic purposes; other use requires prior written Jamendo authorization.
- Audio distribution and repository download tooling exist, but these do not replace the per-recording license check.

The metadata license is not an audio license. A license identifier in an external index would be a starting point, not by itself proof of a usable track page, current authoritative grant, all contributors’ rights, or permission for every planned output.

## Use-case status matrix

Statuses describe the evidence available for this project and are not legal determinations. `CONDITIONAL` means the general terms suggest a limited path subject to track-level evidence and conditions; it does not mean any candidate is cleared.

| Activity | Status | Evidence / limitation |
| --- | --- | --- |
| Local download | CONDITIONAL | Official docs distribute audio and describe download tooling, but each recording’s exact license and dataset restrictions must be checked; no track is cleared here. |
| Local storage | CONDITIONAL | Same per-track rights and non-commercial research/academic condition; no individual evidence in acquired metadata. |
| Audio decoding | CONDITIONAL | Research purpose may fit dataset-level use condition, but exact license and other rights remain unverified. |
| Signal processing | UNCLEAR | Resampling/segmentation are transformations; whether the particular operation is covered and whether any output is an adaptation needs rights review. |
| Handcrafted feature extraction | UNCLEAR | The repository does not establish a blanket grant for this project’s extraction/retention; dataset use is non-commercial research only. |
| Pretrained embedding extraction | UNCLEAR | CC licensing addresses copyright permissions where they apply; official CC AI guidance notes AI uses may fall outside copyright licensing. No blanket permission inferred. |
| ML training | UNCLEAR | Dataset research purpose is stated, but CC/audio terms and applicable rights do not expressly resolve this exact training use. |
| Validation / testing | CONDITIONAL | Still requires audio access and processing rights for each recording; no rights-filtered records established. |
| Retain feature vectors / embeddings | UNCLEAR | Derived-data status and applicable license scope are not resolved; keep no such outputs from these tracks until reviewed. |
| Distribute features / embeddings | UNCLEAR | Could implicate source rights, attribution, ShareAlike, ND, privacy or dataset terms depending on representation; obtain human review. |
| Distribute trained model | UNCLEAR | No official blanket license statement addresses weights trained on the recordings; do not infer permission from training access. |
| Commercial use | VERIFIED_PROHIBITED | Pinned README limits dataset use to non-commercial research/academic use; other use requires prior written Jamendo authorization. This is a dataset-level restriction, not a per-track clearance. |

### License family screening framework

| Family | Preliminary treatment for this project |
| --- | --- |
| CC0 | Potentially compatible subject to track/source verification and dataset-level conditions; not auto-approved. |
| CC BY | Potentially compatible subject to attribution, scope, authoritative evidence and dataset-level conditions. |
| CC BY-SA | Potentially compatible subject to attribution and ShareAlike when sharing adaptations; derived outputs still need review. |
| CC BY-NC | Restricted to non-commercial use; commercial use not allowed absent separate permission; human review. |
| CC BY-NC-SA | Non-commercial plus ShareAlike conditions for shared adaptations; human review; not a blanket grant for ML outputs. |
| CC BY-ND | No sharing adapted material under the license; processing/feature/embedding output status requires human review. |
| CC BY-NC-ND | Non-commercial and no-derivatives conditions; human review for intended transformations and any distribution. |
| Missing / unknown / invalid / broken | Unknown; treat as NOT_VERIFIED, exclude from any audio acquisition cohort pending authoritative resolution. |

The CC 4.0 family includes separate BY, SA, ND, NC, and NC-SA/NC-ND terms. CC describes BY as requiring attribution, SA as requiring compatible/same terms for adaptations that are shared, ND as limiting sharing of adapted material, and NC as limiting use to non-commercial purposes. The labels are not interchangeable. In particular, do not infer that private processing, feature extraction, embeddings, model training, derived-data distribution or model distribution is necessarily covered by a license-family name alone.

Creative Commons states that its licenses grant only rights the licensor has authority to grant. Its current [AI licensing guidance](https://creativecommons.org/cc-license-guidance/) explains that CC licenses communicate copyright permissions where copyright applies and that many AI uses may fall outside copyright’s scope. This does not establish blanket permission or prohibition for this project’s training or outputs; it reinforces the need for case-specific review. CC’s [license list](https://creativecommons.org/licenses/) and [license overview](https://creativecommons.org/share-your-work/cclicenses/) are linked for the exact license deeds and legal codes.

## Attribution, NC, SA, ND and derivative-output issues

- **Attribution:** BY-family licenses require attribution when exercising licensed rights; the dataset is also citable through its official Zenodo record. Individual attribution data and exact license versions were not locally available, so track-level requirements cannot be supplied.
- **Non-commercial:** the pinned README’s dataset-level research/academic-only condition applies independently of an individual track’s license. Commercial use requires prior written Jamendo authorization under that statement; do not rely on a BY or BY-SA individual license to override it.
- **ShareAlike:** if a license with SA applies, sharing material that qualifies as an adaptation can require the same or a compatible license. Whether a particular feature vector, embedding, dataset or model is adapted material is unresolved here.
- **NoDerivatives:** ND concerns sharing adapted material under the license; it must not be simplified into either “all analysis is banned” or “all derived outputs are free.” Whether a planned transformed/distributed representation is covered requires human review.
- **Derived representations and models:** neither the repository nor the reviewed local metadata grants a blanket right to distribute features, embeddings or model weights. CC’s AI guidance does not settle any particular artifact or jurisdiction.

## Research sources and coverage

1. [Official MTG-Jamendo documentation](https://mtg.github.io/mtg-jamendo-dataset/) — dataset description, audio format/distribution notes and metadata-file inventory; viewed 2026-11-29.
2. [Pinned MTG-Jamendo README](https://github.com/MTG/mtg-jamendo-dataset/blob/cafd8e20c265ed84f1e61f1c875327971f43a62f/README.md) — metadata/audio licensing statements, dataset-use limitation, distribution description.
3. [Pinned audio license index page](https://github.com/MTG/mtg-jamendo-dataset/blob/cafd8e20c265ed84f1e61f1c875327971f43a62f/audio_licenses.txt) — official per-audio-license reference; page reports 12.1 MB and does not render its records. It was not downloaded to the project.
4. [Creative Commons license directory](https://creativecommons.org/licenses/) and [license overview](https://creativecommons.org/share-your-work/cclicenses/) — official family descriptions.
5. [CC BY-NC-SA 4.0 legal code](https://creativecommons.org/licenses/by-nc-sa/4.0/legalcode), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/legalcode), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/legalcode), [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/legalcode), [CC BY-ND 4.0](https://creativecommons.org/licenses/by-nd/4.0/legalcode), and [CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/legalcode).
6. [CC License Guidance in the Age of AI](https://creativecommons.org/cc-license-guidance/) — current explanation of copyright scope and AI-use uncertainty.

## Finding

The sources establish a non-commercial research/academic dataset condition and that audio licenses vary by recording. The acquired local metadata cannot associate any candidate with an individual license, URL, or license-specific attribution. **No candidate is individually verified or eligible for acquisition on this evidence.** Continue only with a human rights review that obtains authoritative per-track records and evaluates each intended activity separately.
