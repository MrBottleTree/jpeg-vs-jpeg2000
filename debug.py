import os
import numpy as np
from PIL import Image
import jpeg_lib as jl

DEBUG_DIR = "./debug_data/"
OUT_DIR = "./debug_results/"
EXTENSIONS = ('.png', '.jpg', '.jpeg', '.bmp', '.tif', '.tiff')

os.makedirs(OUT_DIR, exist_ok=True)

files = [f for f in os.listdir(DEBUG_DIR) if f.lower().endswith(EXTENSIONS)]
print(f"Found {len(files)} images in {DEBUG_DIR}")

for fname in files:
    path = os.path.join(DEBUG_DIR, fname)
    img = jl.load_image(path)

    if img.ndim == 2:
        print(f"  {fname}: already grayscale, skipping chroma split")
        continue

    ycbcr = jl.rgb_to_ycbcr(img)
    y = ycbcr[:, :, 0]

    luma_only = np.clip(y, 0, 255).astype(np.uint8)

    chroma_ycbcr = ycbcr.copy()
    chroma_ycbcr[:, :, 0] = 128.0
    chroma_rgb = jl.ycbcr_to_rgb(chroma_ycbcr)
    chroma_only = np.clip(chroma_rgb, 0, 255).astype(np.uint8)

    stem, _ = os.path.splitext(fname)
    Image.fromarray(luma_only, mode='L').save(os.path.join(OUT_DIR, f"{stem}_luma.png"))
    Image.fromarray(chroma_only, mode='RGB').save(os.path.join(OUT_DIR, f"{stem}_chroma.png"))
    print(f"  {fname} -> {stem}_luma.png, {stem}_chroma.png")

print(f"\nDone. Outputs saved to {OUT_DIR}")
