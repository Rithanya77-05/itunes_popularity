# ArtistPulse Stage 0.7 — Embedding Pilot Protocol

**Status:** Proposed gate only. No pilot, extraction, inference, or training was run. Approval is blocked until track rights, a feasible fresh dataset and a validated runtime are established.

## Evidence-backed status

The local candidate review found zero track-level verified potentially suitable FMA records; the strict BY/CC0 text-only subset contains 641 tracks from 70 artists and only two Instrumental artists. PyTorch and Transformers are absent and CUDA availability is untested. The 24-hour workload basis is the approximately 6,274-track planning estimate, not a confirmed eligible cohort.

## Pilot cohort and boundary

Use 64 tracks total, eight per each of the eight genres, selected deterministically from the rights-reviewed development pool only. No final-evaluation artists may appear in the pilot or any model-selection activity. Do not use the historical test set. If 64 eligible tracks cannot be selected without artist leakage or unsupported license assumptions, stop; do not substitute tracks or relax the design without approval.

## Measurements and predeclared pass conditions

Record a per-run manifest with model repository/revision, package versions, machine state, track IDs, genre, artist IDs, preprocessing settings, timing, resource peaks, output shape, finite-value result, failures and error text. Separate one-time setup/model load, audio decode/preprocessing, and per-track inference time.

| Measure | Proposed acceptance rule |
|---|---|
| Model initialization | Record cold load duration; operational ceiling 300 seconds. A timeout/failure is a failed pilot, not a hidden setup cost. |
| Preprocessing / inference | Record each track's wall time separately and report mean, median, p95 and total. No track is silently removed; report decode/inference failures and reasons. |
| Full extraction projection | For approximately 6,274 tracks, 24 hours = 86,400 seconds. Average total budget is `86,400 / 6,274 = 13.77 s/track` including one-time setup (or `(86,400 - T_setup) / 6,274` for measured setup). With the proposed 300-second setup ceiling, the remaining mean per-track budget is 13.72 seconds. Project using measured end-to-end average, not just model forward time. |
| Peak resources | Proposed conservative ceilings: process/system RAM use <=12 GiB of 16 GB; GPU peak <=5,120 MiB of 6,144 MiB, retaining ~1 GiB headroom. Record both allocated and reserved GPU memory and baseline memory. These are project gates, not measured facts. |
| Success and dimensions | Require 64/64 successful outputs for a clean pilot decision. CLAP expected shape is `(64, 512)`; AST `(64, 768)` when using the declared hidden representation. Any failure blocks scale-up pending diagnosis and explicit decision. |
| Numerical validity | Every output element finite; assert no NaN or Inf; record dtype and per-track vector norm. |
| Reproducibility | Repeat the 64-track run on the same device, pinned model and preprocessing. Proposed same-device criterion: cosine similarity >=0.9999 per track. Log deviations and investigate before acceptance. |
| CPU/GPU comparison | If both are feasible, run the same 64 inputs on each. Proposed numerical criterion: per-track cosine similarity >=0.999; separately report startup, per-track latency, RAM and VRAM. Comparison is diagnostic; do not average timings across devices. |

The numeric limits above are explicit operational assumptions chosen for this project, not manufacturer guarantees or evidence of expected model performance. They must be approved before pilot execution.

## Stop / proceed decision

Calculate projected full wall time as:

```text
T_projected = T_setup + 6,274 * mean(T_decode_and_preprocess + T_embedding)
```

If projection exceeds 86,400 seconds, if memory limits are breached, any output is non-finite, reproducibility fails, or fewer than 64 tracks succeed, stop and report the bottleneck. Recommend a different candidate/compute path for approval. Do not reduce the dataset, lower quality, alter the extraction method, or increase concurrency without documenting and obtaining approval.

## Current feasibility blockers

There are currently zero track-level verified potentially suitable FMA records; the strict BY/CC0 text-only pool has 641 tracks from 70 artists and only two Instrumental artists. No all-eight-class artist-disjoint three-way set is presently supportable, and candidate audio is not local. PyTorch/Transformers are absent and CUDA availability is untested. Thus this protocol is not authorization to begin the pilot.

## Unresolved questions

- Which 64 tracks can be individually rights-reviewed and selected from development artists?
- Which model and pinned package/runtime combination will be approved?
- Can the approved track count and extraction method meet the projected 24-hour limit on either device?

## Assumptions

The 300-second initialization ceiling, 12 GiB RAM limit, 5,120 MiB VRAM limit and numerical repeatability thresholds are proposed project gates, not established hardware/model facts.

## Recommendation

Do not run the pilot until rights, dataset feasibility, model choice and isolated runtime are approved. Keep the proposed thresholds unchanged unless the project owner explicitly revises the protocol.

See [model decision](stage07_model_decision.md), [license decision](stage07_fma_license_decision.md), [dataset eligibility](stage07_fresh_dataset_eligibility.md), and [environment readiness](stage07_environment_readiness.md).
