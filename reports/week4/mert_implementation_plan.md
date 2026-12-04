# ArtistPulse Stage 0 — MERT Feasibility and Implementation Plan

## Model and authoritative specifications

The requested identifier is **`m-a-p/MERT-v1-95M`**, not a generic “MERT” alias. The Hugging Face model card and repository API identify it as a 95-million-parameter music-audio model. The current Hub revision observed during this audit is `12af15fef9d0ac838c3f475bfbbf26d2060dd4f5`; pin the exact revision and inspect its custom code before any future load.

| Property | MERT-v1-95M evidence |
|---|---|
| License | **CC BY-NC 4.0** in the model card; non-commercial restriction applies to use of the weights. |
| Parameters | 95M; 12 Transformer layers, hidden size 768. |
| Representation | Model card example returns 13 hidden-state layers (input representation plus 12 layers), with 768 dimensions per time step. A temporally pooled last-layer vector is therefore 768-dimensional. |
| Sample rate | **24,000 Hz** in both `config.json` and `preprocessor_config.json`. |
| Input | Mono raw waveform as a float array/tensor. The example uses `Wav2Vec2FeatureExtractor`; its config has `do_normalize: true`, `return_attention_mask: true`. Use its documented normalization rather than adding peak normalization on top. |
| Context | Model-card table lists a **5-second pretraining context** and 75 feature frames/second. Six non-overlapping 5-second windows fit a 30-second FMA Small clip. |
| Required preprocessing | Decode, convert to mono, resample to 24 kHz, and pass the waveform through the model's own feature extractor at the declared rate. Keep a fixed duration/window policy and document it. |
| CPU | The documented PyTorch/Transformers interface does not require CUDA; model-card CPU examples are not a benchmark. CPU throughput for this machine is **unknown until measured**. |
| Model files | Hub API lists `pytorch_model.bin` at **377,552,987 bytes** (about 360 MiB) and an optional Fairseq checkpoint at **1,323,058,324 bytes** (about 1.23 GiB). The Fairseq checkpoint is not needed for the documented Transformers inference path. Fetch only the required pinned files if approved. |

The card's `config.json` records `transformers_version: 4.24.0`. Separately, the authors' official repository README warns that MERT's Transformers interface requires **`transformers==4.38`** because later updates are incompatible. This is not a published compatibility matrix; use 4.38.0 as a starting pin in an isolated test environment, not as proof of compatibility with the current Python 3.12 environment. The model documentation does not specify a supported PyTorch version. Validate a CPU-only PyTorch version and Python 3.12 compatibility in the pilot. Current project dependencies do not include PyTorch or Transformers; neither was installed for Stage 0.

MERT uses `trust_remote_code=True`. Pin the model revision, review the custom code at that revision, and do not load an unpinned moving branch. Its `feature_extractor_cqt` setting is false in the audited config, so the optional `nnAudio` CQT path is not required for this checkpoint.

## Alternative representations

| Model | Size / representation | Input rate and duration | Model-card license | Decision relevance |
|---|---|---|---|---|
| `m-a-p/MERT-v1-95M` | 95M parameters; 768-d hidden states; 377.6 MB Transformers weights | 24 kHz; 5 s context | CC BY-NC 4.0 | Preferred research candidate because it is music-specific and directly matches the proposed five-second windows. Non-commercial restriction is a blocker for commercial use. |
| `MIT/ast-finetuned-audioset-10-10-0.4593` | 86.6M parameters; 768-d hidden states; 346.4 MB safetensors | 16 kHz; AST feature extractor config uses 128 mel bins and 1,024-frame maximum | BSD-3-Clause | Slightly smaller and permissively licensed, but trained on general AudioSet rather than music-specific pretraining; likely no material CPU/runtime advantage based on size alone. A possible licensing fallback, to test only if needed. |
| `laion/clap-htsat-fused` | About 0.2B parameters; 512-d projected audio representation; 614.5 MB safetensors | 48 kHz; 10 s chunks | Apache-2.0 model card | Audio-text/music-capable alternative with a permissive model-card license, but materially larger and more costly on CPU; not the lightweight default. |

Licensing shown is the model repository's stated model license, not a license grant for FMA tracks. Track-level FMA terms must independently permit the planned use. Model size alone is not evidence that any representation will improve genre classification.

## Proposed embedding computation

For each approved 30-second FMA Small clip:

1. Decode without modifying the source; create mono floating-point audio.
2. Resample to 24,000 Hz; validate finite values and expected duration.
3. Form six non-overlapping 5-second windows in chronological order. Do not silently duplicate, wrap, or invent content. If an input is unexpectedly shorter, apply a written deterministic short-input policy or record a failure.
4. Call the pinned model in `eval()` and `torch.inference_mode()` with the matching feature extractor. Process windows sequentially on CPU; no fine-tuning.
5. Mean-pool the last hidden layer over time within each window, yielding a 768-vector; average the six window vectors to one 768-vector per track. Preserve per-window vectors only if a later validation-only experiment explicitly needs them.
6. Store float32 embeddings separately from a metadata manifest. The model input must not contain track ID, artist ID, title, album ID, genre, filename, or license data as model features.

Write embeddings and metadata to versioned paths such as `data/processed/week4_v1/` and `data/manifests/week4_v1/`. Record model ID and immutable revision, file hashes, preprocessing/window/pooling config, Python/PyTorch/Transformers versions, seed, extraction status, errors, elapsed times, and input IDs. Use checksummed batches/checkpoints; never silently drop failures. Avoid evaluating or inspecting final-evaluation labels during extraction.

## CPU pilot plan — only after approval

The machine reports a 16-logical-processor Intel Core 7 240H and 15.7 GB physical RAM, with no CUDA device. Torch/Transformers are absent. The 95M float32 parameters alone require roughly 380 MB of weights, before Python, framework, and working-memory overhead; the model authors publish no peak-RAM requirement. Actual peak memory and CPU runtime are unknown. Six windows per track imply six forward passes per track; a 3,000-track run would require 18,000 window passes.

After license clearance and explicit approval:

- Run a **64-track pilot** (eight per genre) selected only from the development/training artists, never from the locked final evaluation artists.
- Measure model-load time separately; end-to-end seconds/track; seconds/window; process peak working set/RAM; throughput after warm-up; failures; and output shape.
- Verify six windows per clip, finite float32 values, expected `(64, 768)` track embeddings, and stable repeated outputs on a few fixed tracks using a documented tolerance.
- Record environment, immutable model revision, logs, hashes, and exact measurement method.
- Extrapolate only after the pilot: `measured model-load time + measured mean end-to-end seconds/track × approved track count`, with observed variance/failures and a separately measured final-evaluation pass. Do not publish a full-extraction time estimate before measuring this pilot.

No model weights were downloaded, no packages were installed, and no pilot was run in Stage 0. Consequently, CPU feasibility is plausible but not yet demonstrated, and there is no measured throughput estimate.

## Sources

- [MERT-v1-95M model card](https://huggingface.co/m-a-p/MERT-v1-95M), [config](https://huggingface.co/m-a-p/MERT-v1-95M/raw/main/config.json), [preprocessor config](https://huggingface.co/m-a-p/MERT-v1-95M/raw/main/preprocessor_config.json), [Hub file metadata](https://huggingface.co/api/models/m-a-p/MERT-v1-95M?blobs=true).
- [Official MERT repository and Transformers-version note](https://github.com/yizhilll/MERT/blob/main/README.md); [MERT paper](https://arxiv.org/abs/2306.00107).
- [AST model card](https://huggingface.co/MIT/ast-finetuned-audioset-10-10-0.4593), [AST preprocessor config](https://huggingface.co/MIT/ast-finetuned-audioset-10-10-0.4593/raw/main/preprocessor_config.json), [Hub file metadata](https://huggingface.co/api/models/MIT/ast-finetuned-audioset-10-10-0.4593?blobs=true).
- [CLAP model card](https://huggingface.co/laion/clap-htsat-fused), [CLAP preprocessor config](https://huggingface.co/laion/clap-htsat-fused/raw/main/preprocessor_config.json), [Hub file metadata](https://huggingface.co/api/models/laion/clap-htsat-fused?blobs=true).
- [Transformers CLAP documentation](https://huggingface.co/docs/transformers/model_doc/clap).
