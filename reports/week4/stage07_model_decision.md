# ArtistPulse Stage 0.7 — Pretrained Model Decision

**Review date:** 2026-11-29. **Scope:** revision-pinned metadata and documentation review only. No weights were downloaded, and no model was loaded or run. A Hub license field is the repository's declaration, not a legal clearance for weights, training data, or downstream use.

## Verified evidence

| Candidate and immutable revision | License evidence | Architecture, size and input evidence | Code / suitability |
|---|---|---|---|
| [`m-a-p/MERT-v1-95M`](https://huggingface.co/m-a-p/MERT-v1-95M/tree/12af15fef9d0ac838c3f475bfbbf26d2060dd4f5), `12af15fef9d0ac838c3f475bfbbf26d2060dd4f5` | Pinned [model card](https://huggingface.co/m-a-p/MERT-v1-95M/blob/12af15fef9d0ac838c3f475bfbbf26d2060dd4f5/README.md) and [revision metadata](https://huggingface.co/api/models/m-a-p/MERT-v1-95M/revision/12af15fef9d0ac838c3f475bfbbf26d2060dd4f5) declare `cc-by-nc-4.0`. | 95M parameters; 12 layers, hidden dimension 768; 24 kHz mono; five-second context. Transformers weight file: 377,552,987 bytes. | Music-specific, hence strong task fit. Hub config maps to repository code; `trust_remote_code=True` is required. Authors' [README at commit `391062e4c384aaad4e5a992be339ef70769dbd6f`](https://github.com/yizhilll/MERT/blob/391062e4c384aaad4e5a992be339ef70769dbd6f/README.md) requests Transformers 4.38 and warns later versions are incompatible. The non-commercial term conflicts with the preferred commercial-compatible direction; no commercial clearance is inferred. |
| [`MIT/ast-finetuned-audioset-10-10-0.4593`](https://huggingface.co/MIT/ast-finetuned-audioset-10-10-0.4593/tree/f826b80d28226b62986cc218e5cec390b1096902), `f826b80d28226b62986cc218e5cec390b1096902` | Pinned [model card](https://huggingface.co/MIT/ast-finetuned-audioset-10-10-0.4593/blob/f826b80d28226b62986cc218e5cec390b1096902/README.md) / [revision metadata](https://huggingface.co/api/models/MIT/ast-finetuned-audioset-10-10-0.4593/revision/f826b80d28226b62986cc218e5cec390b1096902) declare BSD-3-Clause. Original AST [source repository license at commit `82bb2afd317d8672e3a1d7bf517394aa96168804`](https://github.com/YuanGongND/ast/blob/82bb2afd317d8672e3a1d7bf517394aa96168804/LICENSE) is BSD-3-Clause. | 86,594,063 parameters; 768 hidden dimension; 16 kHz mono; processor config has 128 mel bins and 1,024 maximum frames (roughly a 10-second segment at 10 ms hop). `model.safetensors`: 346,404,948 bytes. | Native Transformers AST implementation; no custom Hub code flag. AudioSet model, not music-genre-specific. Hub card says it was written by Hugging Face; checkpoint provenance and notices merit human review. |
| [`laion/clap-htsat-fused`](https://huggingface.co/laion/clap-htsat-fused/tree/365dea6ef167def6676140ed93bbc43f84dabb28), `365dea6ef167def6676140ed93bbc43f84dabb28` | Pinned [model card](https://huggingface.co/laion/clap-htsat-fused/blob/365dea6ef167def6676140ed93bbc43f84dabb28/README.md) / [revision metadata](https://huggingface.co/api/models/laion/clap-htsat-fused/revision/365dea6ef167def6676140ed93bbc43f84dabb28) declare Apache-2.0. | 153,508,136 floating-point parameters plus 50,180 integer buffers; 768 internal width, 512-dimensional audio projection; 48 kHz mono, 10-second chunks. `model.safetensors`: 614,496,152 bytes. | Native Transformers `ClapModel` / `ClapProcessor`; no custom Hub code flag. Audio-text contrastive representation is relevant to music, but genre transfer must be measured. Card names LAION-Audio-630K as training data; source recording rights are not established by Apache-2.0 model metadata. |
| BEATs additional candidate: [Microsoft source repository, commit `7bd2f87af3983082175fa57763bb5a08042bdc0e`](https://github.com/microsoft/unilm/tree/7bd2f87af3983082175fa57763bb5a08042bdc0e) | The repository root has an MIT license. The linked checkpoints are hosted on OneDrive; no immutable model artifact revision, weight hash/size, or separately verified checkpoint license was established. | Examples use 16 kHz audio; exact checkpoint dimensions and weight size were not independently pinned here. | A possible general audio representation, but the missing immutable checkpoint provenance and weight-license evidence fail this project's evidence gate. |

MERT-v0-public was also checked in the prior revision-specific review: it declares CC BY-NC 4.0 and is not a permissive substitute. No candidate's model license grants rights to FMA audio or establishes rights in the model's training corpus. The AST AudioSet provenance and CLAP training sources require separate review. These are licensing questions for human/legal review, not legal conclusions.

## Evidence-backed recommendation

- **Conditional primary: CLAP** at the pinned revision above. It has a permissive declared model license, native Transformers support, a fixed 512-dimensional audio representation, and no custom Hub code flag. This is a research candidate only, not a commercially cleared model.
- **Conditional fallback: AST** at its pinned revision. Its declared BSD-3-Clause terms and native implementation are attractive, though less music-specific and checkpoint provenance should be confirmed.
- **Do not select MERT** for the preferred commercial-compatible direction: its model card declares a non-commercial license, it requires custom remote code, and its Transformers compatibility warning is material.
- **Do not select BEATs yet:** repository licensing is not sufficient evidence for the separately hosted weights; the checkpoint itself is not immutably identified here.
- If track rights or model/training-data questions remain unresolved, continue with handcrafted E1 only. No embedding extraction is approved by this review.

## Assumptions

- The preference for permissive licensing is interpreted as favoring models with permissive declared model-weight terms; it does not mean model or training-data rights are cleared.
- CLAP's 512-dimensional audio projection and AST's 768-dimensional hidden representation are proposed fixed representations for later comparison, not tested extraction outputs.
- CUDA batch-one feasibility is a hypothesis from checkpoint sizes and device capacity, not a measured result.

## Hardware and compatibility limits

Weight files below 0.62 GB make batch-one inference on the 6 GiB RTX 3050 plausible, but weight size is not peak VRAM use. Peak VRAM/RAM, throughput, output reproducibility, and actual GPU execution are unmeasured. Python 3.12.10, PyTorch, Transformers, CUDA, and each model's full runtime have not been tested together. See [stage07_environment_readiness.md](stage07_environment_readiness.md) and [stage07_pilot_protocol.md](stage07_pilot_protocol.md).

The candidate PyTorch 2.14.1 CUDA 13.2 wheel and Transformers 5.24.1 have package-level Windows/Python 3.12 evidence; Transformers 5.24.1 documents native CLAP and AST classes. This does not establish an end-to-end tested combination for either model. No candidate publishes a complete verified Python 3.12/PyTorch/CUDA matrix. MERT's authors specifically warn about Transformers versions after 4.38.

## Sources

Revision-specific Hugging Face cards/API and immutable model files linked above; [MERT paper](https://arxiv.org/abs/2306.00107), [AST paper](https://arxiv.org/abs/2104.01778), [CLAP paper](https://arxiv.org/abs/2211.06687), [Transformers CLAP documentation](https://huggingface.co/docs/transformers/model_doc/clap), [Transformers AST documentation](https://huggingface.co/docs/transformers/model_doc/audio-spectrogram-transformer). Relevant existing evidence: [Stage 0.6 model comparison](stage06_model_license_comparison.md).

## Unresolved questions

1. Human/legal review of declared model licenses, checkpoint provenance, training-data terms, and intended downstream use.
2. Isolated environment compatibility test and measured resource/throughput pilot after approval.
3. Whether a future source-verified FMA candidate cohort is large enough for a fair eight-class comparison.
