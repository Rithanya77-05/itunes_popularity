# ArtistPulse Stage 0.6 — Hardware and Environment

**Review date:** 2026-11-29  
**Scope:** Read-only hardware, Python, driver, and pretrained-inference feasibility review. No packages, models, or audio were installed or downloaded.

## Verified machine state

| Item | Observed value |
|---|---|
| CPU | Intel Core 7 240H; 10 cores, 16 logical processors; WMI maximum clock 2,500 MHz |
| Physical memory | One 16 GiB DDR4-3200 module; OS-visible total 15.70 GiB |
| Available memory | 4.41 GiB at the inspection snapshot; this is transient |
| GPU | NVIDIA GeForce RTX 3050 Laptop GPU, 6,144 MiB VRAM; also Intel Graphics |
| NVIDIA driver | 610.62; `nvidia-smi` reported CUDA UMD 13.3 |
| Disk D: | 244.14 GiB total; 220.10 GiB free at inspection |
| Python environment | `D:\music\.venv\Scripts\python.exe`; Python 3.12.10, 64-bit |
| Packages | scikit-learn 1.9.1, NumPy 2.5.5, pandas 3.1.1, librosa 1.0.1; PyTorch, Transformers, torchaudio, and nnAudio not installed |
| CUDA compiler | `nvcc.exe` was not found on PATH; no toolkit installation was verified |

Read-only checks used `Get-CimInstance Win32_Processor`, `Win32_OperatingSystem`, `Win32_PhysicalMemory`, and `Win32_LogicalDisk`; `nvidia-smi`; and package metadata queried using the project interpreter. `nvidia-smi` output identified the RTX 3050 Laptop GPU, 6 GiB VRAM, driver 610.62, and CUDA UMD 13.3. The NVIDIA GPU compute-capability table lists GeForce RTX 3050 at compute capability 8.6.

This corrects the earlier Stage 0.5 wording that the machine had “no CUDA device.” A CUDA-capable GPU and driver are present. That does **not** prove that PyTorch can use it: PyTorch is absent, and `torch.cuda.is_available()` has not been run. The “CUDA Version” reported by `nvidia-smi` is driver capability, not proof that a CUDA Toolkit or PyTorch CUDA runtime is installed.

## PyTorch, Python, and driver compatibility

The official PyTorch installation page, current at the review, says the stable release requires Python 3.11 or later. Its previous-versions page lists Windows CUDA wheels, including the then-current PyTorch 2.14.1 CUDA 13.2 (`cu132`) build. This establishes that a PyTorch build exists for Python 3.12 and Windows, and that GPU execution is supported in principle.

NVIDIA's CUDA Toolkit 13.2 release notes identify the R595 driver branch and state CUDA 13.x minor-version compatibility requires driver >=580. The observed 610.62 driver is newer than that threshold. The RTX 3050 is compute capability 8.6. These facts make a PyTorch CUDA wheel technically plausible; they do not prove this environment's driver, wheel, Transformers, and model code work together.

The MERT authors' README at commit [`391062e4c384aaad4e5a992be339ef70769dbd6f`](https://github.com/yizhilll/MERT/blob/391062e4c384aaad4e5a992be339ef70769dbd6f/README.md) warns that its Transformers interface requires `transformers==4.38` because later updates are incompatible. MERT's pinned Hub config was produced with Transformers 4.24.0. No compatible PyTorch version is specified by the MERT authors. Therefore:

- Python 3.12 + current PyTorch CUDA wheel is supported at the framework/platform level.
- **A working MERT + Transformers 4.38 + PyTorch combination is not verified.** PyTorch 2.14.1 with Transformers 4.38.0 is a candidate for an isolated smoke test, not a compatibility claim.
- AST and CLAP use native Transformers model classes and do not request custom Hub code, but their cards do not provide a complete tested Python/PyTorch/Transformers matrix either.
- Prebuilt PyTorch CUDA wheels bundle their user-mode CUDA runtime; the NVIDIA driver remains required. `nvcc` is normally unnecessary for inference from prebuilt wheels.

Sources: [PyTorch install selector](https://pytorch.org/get-started/locally/), [PyTorch previous versions](https://pytorch.org/get-started/previous-versions/), [NVIDIA CUDA compatibility guide](https://docs.nvidia.com/deploy/cuda-compatibility/index.html), [CUDA Toolkit release notes](https://docs.nvidia.com/cuda/cuda-toolkit-release-notes/index.html), and [NVIDIA CUDA GPU compute capabilities](https://developer.nvidia.com/cuda-gpus).

## Memory and execution feasibility

The pinned MERT checkpoint is 95M parameters and its Transformers weight file is 377,552,987 bytes. At float32, the parameter tensors alone are approximately 380 MB (about 362 MiB); framework context, temporary tensors, output hidden states, and preprocessing add overhead. AST's safetensors file is 346,404,948 bytes; CLAP's is 614,496,152 bytes. These are checkpoint sizes, **not measured peak VRAM or RAM**.

All three are plausibly runnable on 6 GiB VRAM for **inference only**, one model at a time, batch size one, and sequential windows. Do not batch all six MERT windows. MERT's 95M parameters are a modest footprint; CLAP is the largest of the three. No peak-memory measurements exist, so out-of-memory behavior remains an empirical pilot question. CPU inference is technically viable, but throughput is unknown. The observed 4.41 GiB available system RAM makes a CPU pilot sensitive to other running applications; record system and process memory at pilot start.

## Recommended execution and fallback strategy

1. Keep `D:\music\.venv` unchanged. After rights review and approval, create a separate, versioned Week 4 environment for model dependencies. This is a risk-isolation recommendation, not a technical requirement for CUDA itself.
2. Pin the model revision and inspect MERT's remote code before any `trust_remote_code=True` load. In the isolated environment, verify package versions and run a one-window smoke test that records `torch.cuda.is_available()`, the detected GPU name, inference output shape, and peak VRAM/RAM. Do not treat `nvidia-smi` alone as successful PyTorch CUDA validation.
3. If the smoke test succeeds, prefer GPU inference with batch size one and sequential windows. Keep preprocessing and model timing separate.
4. If CUDA setup or model compatibility fails, test CPU inference in the same isolated environment. Continue only if the 64-track pilot meets the predeclared 24-hour projected full-run gate in `stage06_hybrid_experiment_protocol.md`.
5. If MERT fails compatibility or the time gate, test the native-code AST checkpoint as the first alternative. Do not reduce the approved dataset to make a slow model appear feasible.

No environment was created, no dependency was installed, and no model was loaded or run in Stage 0.6.
