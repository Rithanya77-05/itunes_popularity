# ArtistPulse Stage 0.9 — Acquisition Readiness

**Review date:** 2026-11-29  
**Decision scope:** Readiness for **metadata-only** acquisition of MTG-Jamendo. This review did not download metadata, audio, model files, or other data; no installation, dataset creation, split, training, or feature extraction occurred. Stage 0.8 and prior artifacts remain unchanged.

## Verdict

# READY FOR METADATA-ONLY ACQUISITION

This verdict is narrowly limited to a local, non-commercial research/academic acquisition of the official metadata under the published CC BY-NC-SA 4.0 terms and repository conditions. It is not authorization to acquire audio, distribute audio, use any data commercially, or distribute embeddings or trained weights.

## Acquisition scope that is supportable

The pinned official README states that metadata is licensed CC BY-NC-SA 4.0. The official [CC BY-NC-SA 4.0 legal code](https://creativecommons.org/licenses/by-nc-sa/4.0/legalcode) allows reproduction and sharing for non-commercial purposes and adaptation for non-commercial purposes, subject to attribution and ShareAlike conditions. The README separately says the MTG-Jamendo Dataset is made available solely for non-commercial research and academic use and requires prior written Jamendo authorization for other use.

On that evidence, metadata-only acquisition is supportable if ArtistPulse:

- limits the use to non-commercial research/academic work;
- records the source commit `cafd8e20c265ed84f1e61f1c875327971f43a62f`, source URL, license version, and attribution;
- retains the license and notices with any copy and follows CC BY-NC-SA conditions if sharing licensed or adapted metadata;
- records hashes for the exact files acquired and documents any modifications;
- does not include audio or audio-derived files in this acquisition.

The official repository tree identifies the genre-only metadata file `data/autotagging_genre.tsv` (5,710,640 bytes at the pinned revision) and the tag statistics file. The broader metadata is also present at the pinned revision. These are proposed targets for a future metadata-only acquisition, not files acquired by this review. A full repository clone is not necessary to establish the license scope and should not be mistaken for an audio-free guarantee unless its contents are inspected.

## Distribution and use assessment by artifact

| Artifact | Official evidence | Stage 0.9 disposition |
|---|---|---|
| **Metadata** | Repository README: metadata CC BY-NC-SA 4.0; dataset use is limited to non-commercial research/academic purposes absent written Jamendo authorization. CC license requires attribution and ShareAlike when sharing covered adapted material. | **Metadata-only local research acquisition: approved within stated scope.** Any public redistribution must preserve the applicable license/attribution and be non-commercial. Commercial use is not approved. |
| **Audio recordings** | README says audio is under Creative Commons licenses with individual details in `audio_licenses.txt`; repository-wide dataset restriction is non-commercial research/academic use, with other use requiring prior written Jamendo authorization. | **Not approved by this metadata-only verdict.** No blanket audio grant. Before any audio acquisition/use, review each track’s exact license/version, attribution, source, and repository conditions. Do not redistribute raw audio absent track-level clearance. |
| **Embeddings / derived representations** | No cited repository or license term expressly establishes a blanket right to publish or redistribute audio-derived embeddings. Track licenses and the relevant legal characterization may matter. | **Not cleared.** Do not distribute until rights and intended transformation/use are reviewed; a feature vector is not assumed to be license-free. |
| **Trained model weights** | No cited source expressly grants rights to redistribute weights trained on these recordings or resolves whether a particular model artifact implicates recording rights. | **Not cleared.** Do not distribute weights or offer commercial model use based on this evidence alone. Obtain track-level/legal review and any required written authorization. |
| **Public portfolio / monetized presentation** | The README defines commercial use broadly, including monetary compensation or commercial advantage, but does not resolve every portfolio scenario. | **Unresolved.** Avoid assuming that a public portfolio is non-commercial; seek written Jamendo authorization if the intended presentation might be commercial or monetized. |

This is a research readiness assessment, not legal advice. CC licenses grant only rights the licensor has authority to grant and do not resolve rights outside their scope.

## What remains blocked

1. **Audio acquisition and processing:** blocked pending track-level review of `audio_licenses.txt`, selection of eligible tracks, and confirmation that the planned use fits both the individual license and the repository’s use condition.
2. **Track-level rights-cleared class counts:** unknown; the published genre counts are pre-screening metadata marginals, not cleared-audio counts.
3. **Single-label eight-class experiment:** not ready; the pinned statistics do not publish exact exclusive-tag or overlap counts. A later metadata audit must establish exact-one-of-eight support before deciding on this formulation.
4. **Embedding/weight distribution or commercial use:** not approved; source terms do not settle these questions.
5. **Reproducible project split:** not created or approved. Official split code groups source artist IDs but is unseeded and does not resolve artist aliases or rights eligibility.

## Explicit conditions for any later stage

- Keep the acquisition metadata-only unless separate explicit approval is granted for audio.
- Use the exact pinned commit and record per-file hashes; do not substitute a moving branch or a different release silently.
- Preserve attribution and license notices and maintain an exclusion/rights-review trail.
- Treat the eight proposed tags as overlapping labels unless a later audit proves an eligible exclusive subset.
- Before audio acquisition, produce a per-track rights decision and a post-filter class/artist feasibility table; do not use aggregate marginals as proof of cleared examples.
- Seek written Jamendo authorization before any commercial/monetized use or when the intended portfolio use is unclear.

## Verified facts

- The pinned official README states the metadata license and the non-commercial dataset condition.
- The pinned GitHub API record confirms the specified commit exists; it is unsigned.
- The pinned tag statistics give exact per-tag marginals, but not pairwise overlaps or exclusive class totals.
- The pinned split code groups tracks by source artist ID but does not set a random seed.
- The README points to individual audio license details; audio permissions are not a single dataset-wide license.

## Assumptions

- The requested metadata acquisition will be for internal non-commercial research/academic use.
- Required attribution, license preservation, and applicable ShareAlike obligations will be followed.

If either assumption is false, this verdict does not apply; obtain appropriate written permission/legal review before acquisition or distribution.

## Sources

- [Pinned MTG-Jamendo README and license statement](https://github.com/MTG/mtg-jamendo-dataset/blob/cafd8e20c265ed84f1e61f1c875327971f43a62f/README.md)
- [Pinned repository commit](https://github.com/MTG/mtg-jamendo-dataset/commit/cafd8e20c265ed84f1e61f1c875327971f43a62f)
- [Pinned genre statistics](https://github.com/MTG/mtg-jamendo-dataset/blob/cafd8e20c265ed84f1e61f1c875327971f43a62f/stats/raw_30s_cleantags_50artists/genre.tsv)
- [Pinned individual audio-license index](https://github.com/MTG/mtg-jamendo-dataset/blob/cafd8e20c265ed84f1e61f1c875327971f43a62f/audio_licenses.txt)
- [Pinned repository tree](https://api.github.com/repos/MTG/mtg-jamendo-dataset/git/trees/cafd8e20c265ed84f1e61f1c875327971f43a62f?recursive=1)
- [CC BY-NC-SA 4.0 legal code](https://creativecommons.org/licenses/by-nc-sa/4.0/legalcode)
- [CC BY 4.0 legal code](https://creativecommons.org/licenses/by/4.0/legalcode)
- [Zenodo MTG-Jamendo v1.0 record](https://doi.org/10.5281/zenodo.3826813)
