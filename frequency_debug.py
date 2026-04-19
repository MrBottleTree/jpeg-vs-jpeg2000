import os
import numpy as np
from PIL import Image
import jpeg_lib as jl

DEBUG_DIR = "./debug_data/"
OUT_DIR = "./debug_results/"
EXTENSIONS = ('.png', '.jpg', '.jpeg', '.bmp', '.tif', '.tiff')
BLOCK_SIZE = 8
LOW_FREQ_CUTOFF = 1 # Keep only DC for low freq to maximize detail in high freq
HIGH_FREQ_AMP = 5.0 # Amplify high freq to make it visible

os.makedirs(OUT_DIR, exist_ok=True)

files = [f for f in os.listdir(DEBUG_DIR) if f.lower().endswith(EXTENSIONS)]
print(f"Found {len(files)} images in {DEBUG_DIR}")

def process_frequency_split(image):
    # image can be (H, W) or (H, W, 3)
    if image.ndim == 2:
        return _split_channel(image)
    else:
        # Process each channel independently
        low_channels = []
        high_channels = []
        for i in range(image.shape[2]):
            l, h = _split_channel(image[:, :, i])
            low_channels.append(l)
            high_channels.append(h)
        return np.stack(low_channels, axis=2), np.stack(high_channels, axis=2)

def _split_channel(channel):
    h, w = channel.shape
    padded = jl.pad_image(channel, BLOCK_SIZE)
    shifted = padded - 128.0
    blocks = jl.extract_blocks(shifted, BLOCK_SIZE)
    
    low_blocks = []
    high_blocks = []
    
    for block in blocks:
        dct_block = jl.dct2(block)
        
        low_dct = np.zeros_like(dct_block)
        low_dct[:LOW_FREQ_CUTOFF, :LOW_FREQ_CUTOFF] = dct_block[:LOW_FREQ_CUTOFF, :LOW_FREQ_CUTOFF]
        
        high_dct = dct_block.copy()
        high_dct[:LOW_FREQ_CUTOFF, :LOW_FREQ_CUTOFF] = 0
        
        low_blocks.append(jl.idct2(low_dct))
        high_blocks.append(jl.idct2(high_dct))
        
    low_recon = jl.merge_blocks(np.array(low_blocks), padded.shape, BLOCK_SIZE)
    high_recon = jl.merge_blocks(np.array(high_blocks), padded.shape, BLOCK_SIZE)
    
    # Return low freq and amplified high freq
    return low_recon[:h, :w] + 128.0, (high_recon[:h, :w] * HIGH_FREQ_AMP) + 128.0

for fname in files:
    path = os.path.join(DEBUG_DIR, fname)
    img = jl.load_image(path)

    if img.ndim == 3:
        ycbcr = jl.rgb_to_ycbcr(img)
        low_ycbcr, high_ycbcr = process_frequency_split(ycbcr)
        
        low_rgb = jl.ycbcr_to_rgb(low_ycbcr)
        high_rgb = jl.ycbcr_to_rgb(high_ycbcr)
        
        low_only = np.clip(low_rgb, 0, 255).astype(np.uint8)
        high_only = np.clip(high_rgb, 0, 255).astype(np.uint8)
        mode = 'RGB'
    else:
        low_f, high_f = process_frequency_split(img)
        low_only = np.clip(low_f, 0, 255).astype(np.uint8)
        high_only = np.clip(high_f, 0, 255).astype(np.uint8)
        mode = 'L'

    stem, _ = os.path.splitext(fname)
    Image.fromarray(low_only, mode=mode).save(os.path.join(OUT_DIR, f"{stem}_lowfreq.png"))
    Image.fromarray(high_only, mode=mode).save(os.path.join(OUT_DIR, f"{stem}_highfreq.png"))
    print(f"  {fname} -> {stem}_lowfreq.png, {stem}_highfreq.png")

print(f"\nDone. Outputs saved to {OUT_DIR}")
