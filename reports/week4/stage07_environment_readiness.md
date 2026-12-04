# ArtistPulse Stage 0.7 — Environment and GPU Readiness

**Review date:** 2026-11-29. Read-only inspection only. No package was installed and no GPU/model inference was attempted.

## Verified current state

| Component | Evidence |
|---|---|
| CPU / RAM | Intel Core 7 240H and 16 GB RAM are supplied current-machine facts and were recorded in [Stage 0.6 hardware report](stage06_hardware_and_environment.md). Latest OS snapshot reported 16,457,592 KiB total and 4,989,672 KiB available; available memory is transient. |
| GPU / driver | `nvidia-smi`: NVIDIA GeForce RTX 3050 Laptop GPU, 6,144 MiB VRAM, driver 610.62, CUDA UMD 13.3; at inspection 0 MiB allocated / 0% utilization. |
| CUDA toolkit | `nvcc` not found on PATH. The `nvidia-smi` CUDA version is driver capability, not proof of an installed toolkit or CUDA-enabled PyTorch. |
| Python environment | `D:\music\.venv`; Python 3.12.10. NumPy 2.5.5, pandas 3.1.1, scikit-learn 1.9.1, librosa 1.0.1. PyTorch, Transformers, and torchaudio are absent. |
| CUDA usability | `torch.cuda.is_available()` cannot be checked because PyTorch is absent. No tensor smoke test or model inference has run. |

## Evidence-backed compatibility candidate (not a validated environment)

| Layer | Candidate / evidence | Status |
|---|---|---|
| Python | Python 3.12.10 | Existing interpreter. PyTorch 2.14.1 wheel metadata lists Python 3.12. |
| PyTorch + CUDA | PyTorch 2.14.1 `cu132` Windows build, as listed by the [official selector](https://pytorch.org/get-started/locally/) and [previous-version instructions](https://pytorch.org/get-started/previous-versions/). | Candidate only; not installed or tested. |
| NVIDIA driver | Observed 610.62. NVIDIA's [CUDA compatibility guide](https://docs.nvidia.com/deploy/cuda-compatibility/index.html) says CUDA 13.x minor compatibility requires driver >=580. | Numerically sufficient in principle for the candidate CUDA 13.2 runtime; not a PyTorch CUDA test. |
| Transformers | 5.24.1 metadata lists Python 3.12; native [`ClapModel`](https://huggingface.co/docs/transformers/model_doc/clap) and AST classes are documented. | Candidate for CLAP/AST; package combination not installed/tested. |
| Audio | Existing librosa 1.0.1 can be assessed for consistent decode/resample in the eventual isolated pilot. CLAP requires mono 48 kHz input; AST 16 kHz. | Existing version is present, but not tested against a future torch/model environment. |
| torchaudio | Not required for the proposed CLAP/AST path if existing audio preprocessing is used. If a future implementation requires it, use the matching PyTorch release/CUDA channel from official installation instructions. | No separate version pin recommended before implementation; it is currently absent. |

For MERT, its authors' README at commit [`391062e4c384aaad4e5a992be339ef70769dbd6f`](https://github.com/yizhilll/MERT/blob/391062e4c384aaad4e5a992be339ef70769dbd6f/README.md) requests `transformers==4.38` and warns later changes are incompatible. This does not establish a tested Python 3.12/PyTorch 2.14.1 combination. MERT is not the recommended primary candidate. See [model decision](stage07_model_decision.md).

## Feasibility and limits

Driver/GPU generation and framework release information make CUDA inference **plausible**, but do not support claiming CUDA works in this environment. A 6 GiB GPU and sub-0.62 GB candidate checkpoints suggest batch-one inference may fit; checkpoint bytes do not predict peak VRAM. Peak VRAM and RAM are unmeasured. CPU inference is possible in principle on the 16 GB system but throughput is unknown. Neither path is approved until the 64-track pilot satisfies the wall-clock gate.

## Recommendation

Only after rights review and approval: leave `.venv` untouched; use a separate locked environment; begin with the conditional CLAP candidate and batch size one; use the GPU only after CUDA smoke checks; compare CPU if practical. If GPU or model compatibility fails, test CPU on the same pilot and proceed only if the full-run projection passes. Do not reduce the dataset or change the method silently.

## Assumptions

- The 2.14.1/`cu132` PyTorch and Transformers 5.24.1 combination is a candidate based on official package/platform evidence, not a tested version matrix.
- The currently available RAM and GPU headroom vary with other processes; the snapshots do not predict pilot peak usage.
- A separate environment is recommended for isolation, but creating it or installing packages is outside this stage.

## Unresolved questions

- Will the chosen model fit within available peak VRAM/RAM, and does GPU inference work with this driver's CUDA runtime?
- Does CPU throughput meet the 24-hour full-run projection?
- Which exact audio preprocessing package versions will be approved and locked?

## Future validation procedure (not executed)

1. In an approved isolated environment, record exact Python, torch, Transformers, audio-loader versions and model revision.
2. Run `torch.cuda.is_available()` and record `torch.version.cuda`, `torch.cuda.get_device_name(0)`, device properties and `torch.cuda.mem_get_info()`.
3. Allocate a small tensor on `cuda`, perform a simple operation, synchronize, copy a result back and verify the value; record failures explicitly.
4. Record `nvidia-smi` before/after. Load the pinned model once, perform one approved audio inference under `torch.inference_mode()`, synchronize, verify output shape and finite values, then measure peak allocated/reserved VRAM and process/system RAM.
5. Repeat the same approved sample on CPU if feasible and compare output tolerance and wall time. Use the 64-track pilot protocol, not a one-sample timing, for throughput claims.

Sources: [PyTorch selector](https://pytorch.org/get-started/locally/), [PyTorch previous versions](https://pytorch.org/get-started/previous-versions/), [NVIDIA CUDA compatibility](https://docs.nvidia.com/deploy/cuda-compatibility/index.html), [NVIDIA CUDA release notes](https://docs.nvidia.com/cuda/cuda-toolkit-release-notes/index.html), and [Transformers CLAP docs](https://huggingface.co/docs/transformers/model_doc/clap). No model, audio, dependency or feature artifacts were created.
