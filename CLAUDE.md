# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Image compression academic project (Project 1, Group D: Athira and Vishrut) comparing JPEG vs JPEG2000 pipelines.

Code is split across:
- `jpeg_lib.py` — main library with all pipeline functions, batch runner, visualizations, and Excel export
- `image_compression_framework.ipynb` — original stepwise notebook for exploring the pipeline cell-by-cell
- `batch_experiments.ipynb` — orchestration notebook that imports `jpeg_lib` and runs batch experiments on `data/`

## Running

```bash
jupyter notebook batch_experiments.ipynb
```

Input images go in `./data/` (recursively scanned). Reconstructed images, intermediate visualizations, plots, and the Excel report are saved to `./results/`.

## Constraints

- **Libraries:** `numpy`, `pandas`, `matplotlib` only for core logic. PIL is allowed *only* for loading/saving images. `openpyxl` is used for Excel export. No scipy.
- **Function convention:** Every core function takes `np.ndarray` as input and returns a `dict` with standardized keys (or `np.ndarray` for simple transforms).

## Architecture

`jpeg_lib.py` sections:

1. **I/O & Preprocessing** — `load_image`, `rgb_to_ycbcr`/`ycbcr_to_rgb`, `pad_image`, `extract_blocks`/`merge_blocks`
2. **JPEG Pipeline** — DCT/IDCT (`dct2`/`idct2` with cached 8x8 basis `_DCT_MATRIX_8`), quantization via scaled luminance table, zigzag, RLE, Huffman, then `jpeg_encode`/`jpeg_decode` wrappers
3. **JPEG2000 Pipeline** — Haar DWT (1D/2D, multilevel), thresholding (hard/soft), uniform scalar quantization, then `jpeg2000_encode`/`jpeg2000_decode` wrappers
4. **Evaluation Metrics** — MSE, PSNR, SNR, Shannon entropy, compression ratio, BPP, redundancy, energy compaction. `evaluate_all()` runs all at once.
5. **Plotting** — `plot_compression_vs_quality`, `plot_rate_distortion`, `plot_entropy_vs_compression`, `plot_energy_compaction`, `plot_visual_comparison`. All accept `save_path=None` and `show=True`.
6. **Intermediate Visualizations** — `visualize_dwt_subbands`, `visualize_dct_heatmap`, `visualize_error_map`, `visualize_quality_progression`, `visualize_quant_matrix`
7. **Batch Runner** — `scan_images`, `process_single_image`, `_process_worker`, `run_batch_experiment` (uses `ProcessPoolExecutor`), `save_reconstructed_image`, `export_results_to_excel`

### Key globals

- `BLOCK_SIZE = 8` — JPEG DCT block size
- `QUALITY_FACTORS = [10, 30, 50, 70, 90]` — JPEG quality sweep
- `QUANT_STEPS = [2, 5, 10, 20, 40]` — JPEG2000 quantization step sweep
- `JPEG_QUANT_TABLE` — standard 8x8 JPEG luminance quantization matrix
- `_DCT_MATRIX_8` — pre-computed 8x8 DCT basis (module-level cache)

### Pipeline data flow

- **JPEG:** image -> level-shift(-128) -> 8x8 blocks -> DCT -> quantize -> zigzag -> RLE -> Huffman -> bitstream
- **JPEG2000:** image -> level-shift(-128) -> multilevel Haar DWT -> uniform quantize -> flatten -> Huffman -> bitstream

Both `*_encode` return a dict with `bitstream`, `codebook`, shape metadata, and `total_bits`. Both `*_decode` accept that dict and return the reconstructed channel.

### Color handling

Only the Y channel is compressed. For color images, the original Cb/Cr channels are preserved and recombined with the reconstructed Y channel; `save_reconstructed_image(channel, save_path, ycbcr_img=None)` converts back to RGB when `ycbcr_img` is provided, otherwise saves grayscale.

### Batch processing

`run_batch_experiment(data_dir, results_dir, quality_factors, quant_steps, wavelet_levels, save_reconstructed, save_intermediates, max_workers)`:
- Recursively scans `data_dir` for images
- `flat_name` convention: path components joined by `__` (double underscore) — e.g. `Describable Textures Dataset__dtd-r1.0.1__dtd__images__banded__banded_0002`
- Uses `ProcessPoolExecutor` for multiprocessing (not threading — matplotlib isn't thread-safe and Python has a GIL)
- `save_intermediates='sample'` generates intermediate visualizations only for the first image per dataset group (keeps batch fast)
- `save_intermediates=True` generates them for every image

### Excel export

`export_results_to_excel(df, output_path, results_dir=None)` produces 7 sheets: Dashboard, Per Dataset, JPEG Analysis, JPEG2000 Analysis, Intermediate Results (embedded sample images), Method Comparison, Raw Data. Uses openpyxl for bar/line charts, zebra striping, conditional formatting, and embedded PNG images.

## Reference

`project_details.pdf` contains the full project specification and requirements.
