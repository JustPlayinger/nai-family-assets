import os
import glob
import numpy as np
from PIL import Image

ASSETS_DIR = r"f:\project\Selfie\ShortCut\assets\characters-cinema"

CHARACTERS = [
    "naiwa",
    "naidan",
    "naishu",
    "naifen",
    "naigou",
    "naishi",
    "dounai",
    "naiji",
    "sigmanaiwa",
    "naimao",
]


def find_turnaround_file(char_dir):
    pack_dir = os.path.join(char_dir, "pack")
    for name in ("01_studio_turnaround_2k.png", "01_studio_turnaround.jpg"):
        p = os.path.join(pack_dir, name)
        if os.path.exists(p):
            return p
    return None


def compute_foreground_mask(arr):
    """
    Estimate the dark-slate studio background from the top border strip
    and compute a clean foreground energy map per pixel.
    """
    h, w, _ = arr.shape
    # Sample top 6% rows as background reference color profile
    bg_strip = arr[: max(8, int(h * 0.06)), :, :].astype(np.float32)
    bg_color = np.median(bg_strip.reshape(-1, 3), axis=0)

    # Also account for slightly lighter studio floor at the bottom by checking chroma/saturation
    diff = np.linalg.norm(arr.astype(np.float32) - bg_color, axis=2)
    # Character pixels (yellow, pink, cream, red comb, dark brown hair/bowl) have strong color/luminance contrast
    r, g, b = arr[:, :, 0].astype(np.float32), arr[:, :, 1].astype(np.float32), arr[:, :, 2].astype(np.float32)
    chroma = np.maximum(np.maximum(r, g), b) - np.minimum(np.minimum(r, g), b)

    # Foreground mask: either noticeable color chroma or strong luminance deviation from studio slate
    fg = (diff > 28.0) | (chroma > 22.0)
    # Exclude very top 3% and bottom 2% border artifacts
    fg[: int(h * 0.03), :] = False
    fg[int(h * 0.98) :, :] = False
    return fg, bg_color


def find_split_x(fg, w):
    """
    Find the two optimal vertical cut lines separating Left | Front | Back views
    by locating the minimum foreground-density valleys near 1/3 and 2/3 width.
    """
    col_sum = fg.sum(axis=0).astype(np.float32)
    # Smooth with small window to avoid 1-px noise
    kernel = np.ones(9) / 9.0
    col_smooth = np.convolve(col_sum, kernel, mode="same")

    # Search valley 1 in [24%, 42%] of width
    s1_lo, s1_hi = int(w * 0.24), int(w * 0.42)
    cut1 = s1_lo + int(np.argmin(col_smooth[s1_lo:s1_hi]))

    # Search valley 2 in [58%, 76%] of width
    s2_lo, s2_hi = int(w * 0.58), int(w * 0.76)
    cut2 = s2_lo + int(np.argmin(col_smooth[s2_lo:s2_hi]))

    return cut1, cut2


def compute_row_bg_gradient(arr, fg):
    """
    Compute a 100% clean vertical studio background gradient from ONLY non-foreground pixels
    across the entire image width, smoothed vertically so no tail/ear ever causes a streak!
    """
    h, w, _ = arr.shape
    row_bg = np.zeros((h, 3), dtype=np.float32)
    global_bg = np.median(arr[~fg].reshape(-1, 3), axis=0).astype(np.float32)
    for y in range(h):
        bg_px = arr[y, ~fg[y], :]
        if len(bg_px) >= 16:
            row_bg[y] = np.median(bg_px, axis=0)
        else:
            row_bg[y] = global_bg
    # Smooth vertically with a 25-px box filter for silky studio cyclorama gradient
    k = 25
    pad = k // 2
    padded = np.pad(row_bg, ((pad, pad), (0, 0)), mode="edge")
    smooth_bg = np.zeros_like(row_bg)
    for c in range(3):
        smooth_bg[:, c] = np.convolve(padded[:, c], np.ones(k) / k, mode="valid")
    return smooth_bg


def make_clean_square_view(img, arr, fg, x0, x1, row_bg_full, out_size=1024):
    """
    Crop [x0:x1] horizontally, center the character on a seamless studio-gradient 1:1 canvas,
    and softly feather the crop's left/right border into the studio gradient (zero seams/streaks!).
    """
    h, w = fg.shape
    slice_fg = fg[:, x0:x1]

    ys, xs = np.where(slice_fg)
    if len(xs) == 0:
        crop = img.crop((x0, 0, x1, h))
        return crop.resize((out_size, out_size), Image.Resampling.LANCZOS)

    min_x = x0 + int(xs.min())
    max_x = x0 + int(xs.max())
    min_y = int(ys.min())
    max_y = int(ys.max())

    bw = max_x - min_x + 1
    bh = max_y - min_y + 1
    pad_x = int(bw * 0.14)
    pad_y_top = int(bh * 0.14)
    pad_y_bot = int(bh * 0.14)

    cx0 = max(x0, min_x - pad_x)
    cx1 = min(x1, max_x + pad_x)
    cy0 = max(0, min_y - pad_y_top)
    cy1 = min(h, max_y + pad_y_bot)

    crop_arr = arr[cy0:cy1, cx0:cx1, :].astype(np.float32)
    ch, cw, _ = crop_arr.shape
    side = max(cw, ch)

    # Build clean seamless studio-gradient square canvas from row_bg_full[cy0:cy1]
    row_bg_crop = row_bg_full[cy0:cy1]  # (ch, 3)
    canvas_arr = np.zeros((side, side, 3), dtype=np.float32)
    y_off = (side - ch) // 2
    x_off = (side - cw) // 2

    if y_off > 0:
        canvas_arr[:y_off, :, :] = row_bg_crop[0]
    for row in range(ch):
        canvas_arr[y_off + row, :, :] = row_bg_crop[row]
    if y_off + ch < side:
        canvas_arr[y_off + ch :, :, :] = row_bg_crop[-1]

    # Soft horizontal feathering on non-foreground edge columns to eliminate any vertical seam
    feather = min(24, cw // 8)
    alpha = np.ones((ch, cw, 1), dtype=np.float32)
    if feather > 1:
        ramp = np.linspace(0.0, 1.0, feather, dtype=np.float32)[None, :, None]
        crop_fg = fg[cy0:cy1, cx0:cx1, None]
        # Only feather background pixels near the left/right edges; keep foreground pixels 100% opaque!
        alpha[:, :feather, :] = np.where(crop_fg[:, :feather, :], 1.0, ramp)
        alpha[:, -feather:, :] = np.where(crop_fg[:, -feather:, :], 1.0, ramp[:, ::-1, :])

    bg_patch = canvas_arr[y_off : y_off + ch, x_off : x_off + cw, :]
    canvas_arr[y_off : y_off + ch, x_off : x_off + cw, :] = crop_arr * alpha + bg_patch * (1.0 - alpha)

    out_img = Image.fromarray(np.clip(canvas_arr, 0, 255).astype(np.uint8))
    if side != out_size:
        out_img = out_img.resize((out_size, out_size), Image.Resampling.LANCZOS)
    return out_img


def main():
    total = 0
    for char in CHARACTERS:
        char_dir = os.path.join(ASSETS_DIR, char)
        src = find_turnaround_file(char_dir)
        if not src:
            print(f"[SKIP] {char}: no turnaround found")
            continue

        img = Image.open(src).convert("RGB")
        arr = np.array(img)
        h, w, _ = arr.shape
        fg, bg_color = compute_foreground_mask(arr)
        row_bg_full = compute_row_bg_gradient(arr, fg)
        cut1, cut2 = find_split_x(fg, w)

        views_dir = os.path.join(char_dir, "views")
        os.makedirs(views_dir, exist_ok=True)

        slices = [
            ("left.png", 0, cut1),
            ("front.png", cut1, cut2),
            ("back.png", cut2, w),
        ]
        for fname, sx0, sx1 in slices:
            out_img = make_clean_square_view(img, arr, fg, sx0, sx1, row_bg_full, out_size=1024)
            out_path = os.path.join(views_dir, fname)
            out_img.save(out_path, format="PNG", optimize=True)
            total += 1

        print(f"[OK] {char:11s} ({w}x{h}) -> cuts=({cut1}, {cut2}) -> 3x 1024x1024 PNGs in views/")

    print(f"\nDone! Generated {total} single-view PNGs across {len(CHARACTERS)} characters.")


if __name__ == "__main__":
    main()
