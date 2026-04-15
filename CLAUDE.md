# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Image compression academic project (Project 1, Group D: Athira and Vishrut) comparing JPEG vs JPEG2000 pipelines. The entire codebase lives in a single Jupyter notebook: `image_compression_framework.ipynb`.

## Running

Open and run the notebook in Jupyter. No build system or tests — all work is cell-by-cell execution.

```bash
jupyter notebook image_compression_framework.ipynb
```

Test images go in `./datasets/` and outputs are saved to `./results/`.

## Constraints

- **Libraries:** `numpy`, `pandas`, `matplotlib` only for core logic. PIL is allowed *only* for loading/saving images. No scipy.
- **Function convention:** Every core function takes `np.ndarray` as input and returns a `dict` with standardized keys (or `np.ndarray` for simple transforms).
- All functions currently have `# TODO` / `pass` bodies — they are stubs to be implemented.

## Architecture

The notebook is organized as a linear pipeline with numbered sections:

1. **I/O & Preprocessing** — `load_image`, `rgb_to_ycbcr`/`ycbcr_to_rgb`, `pad_image`, `extract_blocks`/`merge_blocks`
2. **JPEG Pipeline** — DCT/IDCT (`dct2`/`idct2`), quantization using the standard luminance table scaled by quality factor, zigzag scan, RLE, Huffman coding, then full `jpeg_encode`/`jpeg_decode` wrappers
3. **JPEG2000 Pipeline** — Haar wavelet DWT (1D/2D, multilevel), coefficient thresholding (hard/soft), uniform scalar quantization, then full `jpeg2000_encode`/`jpeg2000_decode` wrappers
4. **Evaluation Metrics** — MSE, PSNR, SNR, Shannon entropy, compression ratio, BPP, redundancy, energy compaction. `evaluate_all()` runs all metrics at once.
5. **Experiment Runner** — Sweeps quality factors (JPEG) and quantization steps (JPEG2000) across multiple images, collects results into a single DataFrame
6. **Plotting** — Rate-distortion curves, compression vs quality, entropy vs compression, energy compaction (DCT vs DWT), visual side-by-side comparison

### Key globals

- `BLOCK_SIZE = 8` — JPEG DCT block size
- `QUALITY_FACTORS = [10, 30, 50, 70, 90]` — quality sweep values
- `WAVELET_LEVELS = [1, 2, 3]` — DWT decomposition depths
- `JPEG_QUANT_TABLE` — standard 8x8 JPEG luminance quantization matrix

### Pipeline data flow

- **JPEG:** image -> level-shift(-128) -> 8x8 blocks -> DCT -> quantize -> zigzag -> RLE -> Huffman -> bitstream
- **JPEG2000:** image -> level-shift(-128) -> multilevel Haar DWT -> uniform quantize -> flatten -> Huffman -> bitstream

Both `*_encode` functions return a dict with `bitstream`, `codebook`, shape metadata, and `total_bits`. Both `*_decode` functions accept that dict and return the reconstructed channel.

## Reference

`project_details.pdf` contains the full project specification and requirements.
