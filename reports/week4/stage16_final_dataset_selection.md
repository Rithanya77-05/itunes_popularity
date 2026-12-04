# ArtistPulse Stage 1.6 - Final Dataset Selection

**Decision date:** 2026-12-03

# NO SUITABLE DATASET — RIGHTS EVIDENCE INSUFFICIENT

## Candidate results

Investigated: FSD50K, OpenMIC-2018, NSynth, GTZAN and MagnaTagATune.

No candidate passes both the rights gate and the ArtistPulse genre/artist/artist-disjoint requirements. Therefore this stage does not select a primary or backup dataset for acquisition.

## Rejection summary

- FSD50K: mixed clip rights, NC/Sampling+ exclusions and an explicit request for author contact for commercial use or ML competitions.
- OpenMIC-2018: dataset-level CC-BY evidence is clear, but individual recording licenses and artist mapping require verification; task is instrument recognition.
- NSynth: clear CC-BY rights and strong technical feasibility, but no genre/artist task and no artist-disjoint unit.
- GTZAN: no authoritative rights evidence or artist ID.
- MagnaTagATune: rights and exact clip-to-artist mapping are unresolved.

## Primary dataset

**None selected.**

## Backup dataset

**None selected.**

For a future task-pivot only, NSynth is a technically strong rights-clear backup for instrument-family recognition, and FSD50K is a conditional backup for sound-event classification after clip-level filtering and human rights review. Neither is defensible for ArtistPulse's current genre/artist objective.

## Weighted conclusion

Rights is a mandatory gate; it is not offset by size or technical scores. FSD50K and OpenMIC-2018 are conditionally supported but do not meet task fit. NSynth meets rights evidence but fails task fit. GTZAN and MagnaTagATune fail rights and artist evidence.

## Acquisition authorization

No acquisition is authorized.

## Integrity

No independent Stage 1.6 starting baseline exists. The current-state SHA-256 values below are not a claim of unchanged historical files.

| Output | SHA-256 |
|---|---|
| reports/week4/stage16_alternative_dataset_research.md | 48054cfa0ab8c0c347823adfea37455722d012275d48bfa27a4c3c2b417147d4 |
| reports/week4/stage16_rights_and_license_comparison.md | 2d4c93567c5af0eefa8ac8596b10498f84242ed2f5cd2c3e154e069734d71dd6 |
| reports/week4/stage16_technical_feasibility.md | 9249c981f157403c85ea12c1dc2f0d1fbbc5f4f278de428bd397bbaf8609d059 |
| reports/week4/stage16_acquisition_roadmap.md | 7f2c7073557a486bed1df5409bfc612bf4bf059d7b6bbfa9a84507cdf8baf9e0 |
| data/manifests/stage16_dataset_comparison.csv | e483d6498756df30b794e532ee04a62d47fef86b5d577bac1b051091c64bf85c |
