import os
import numpy as np
from PIL import Image

ASSETS_DIR = r"f:\project\Selfie\ShortCut\assets\characters-cinema"

# Bipedal + quadruped characters suitable for reference-video motion transfer
MOTION_CHARACTERS = [
    "naiwa",
    "naifen",
    "sigmanaiwa",
    "naishu",
    "naiji",
    "dounai",
    "naigou",
    "naimao",
]


def build_motion_frame(front_path, out_path, target_w, target_h, char_height_ratio=0.62):
    """
    Place the character's 1024x1024 front view onto a 4:3 or 9:16 canvas at ~62% height,
    leaving generous headroom (for raised arms / jumps) and side margins (for wide stances)
    required by video motion-transfer models (Jimeng Motion Mimic, Kling motion_control, etc.).
    """
    img = Image.open(front_path).convert("RGB")
    arr = np.array(img, dtype=np.float32)
    h, w, _ = arr.shape

    # Sample clean vertical studio gradient from left/right outer 6% columns
    edge = np.concatenate([arr[:, : int(w * 0.06), :], arr[:, -int(w * 0.06) :, :]], axis=1)
    row_bg = np.median(edge, axis=1)  # (h, 3)

    # Smooth vertically
    k = 31
    pad = k // 2
    padded = np.pad(row_bg, ((pad, pad), (0, 0)), mode="edge")
    smooth_bg = np.zeros_like(row_bg)
    for c in range(3):
        smooth_bg[:, c] = np.convolve(padded[:, c], np.ones(k) / k, mode="valid")

    # Compute scaled character square size so character occupies ~char_height_ratio of target_h
    # (In views/front.png, character occupies ~76% of the 1024px height, so scale accordingly)
    scaled_side = int(round((target_h * char_height_ratio) / 0.76))
    scaled_side = min(scaled_side, int(target_w * 0.88), int(target_h * 0.88))

    resized = img.resize((scaled_side, scaled_side), Image.Resampling.LANCZOS)
    res_arr = np.array(resized, dtype=np.float32)

    # Resample vertical background gradient to match scaled_side rows
    ys_src = np.linspace(0, h - 1, scaled_side)
    res_bg = np.zeros((scaled_side, 3), dtype=np.float32)
    for c in range(3):
        res_bg[:, c] = np.interp(ys_src, np.arange(h), smooth_bg[:, c])

    # Build full target_h x target_w studio cyclorama canvas
    canvas = np.zeros((target_h, target_w, 3), dtype=np.float32)
    # Place character slightly below center so there is extra headroom for raised arms/jumps
    y_off = int(round((target_h - scaled_side) * 0.56))
    x_off = (target_w - scaled_side) // 2

    if y_off > 0:
        canvas[:y_off, :, :] = res_bg[0]
    for r in range(scaled_side):
        if 0 <= y_off + r < target_h:
            canvas[y_off + r, :, :] = res_bg[r]
    if y_off + scaled_side < target_h:
        canvas[y_off + scaled_side :, :, :] = res_bg[-1]

    # Softly feather outer 4% border of resized square into the studio cyclorama (zero box seam!)
    feather = max(12, int(scaled_side * 0.05))
    ax = np.ones((scaled_side,), dtype=np.float32)
    ay = np.ones((scaled_side,), dtype=np.float32)
    ramp = np.linspace(0.0, 1.0, feather, dtype=np.float32)
    ax[:feather] = ramp
    ax[-feather:] = ramp[::-1]
    ay[:feather] = ramp
    ay[-feather:] = ramp[::-1]
    alpha = (ay[:, None] * ax[None, :])[:, :, None]

    patch = canvas[y_off : y_off + scaled_side, x_off : x_off + scaled_side, :]
    canvas[y_off : y_off + scaled_side, x_off : x_off + scaled_side, :] = res_arr * alpha + patch * (1.0 - alpha)

    out_img = Image.fromarray(np.clip(canvas, 0, 255).astype(np.uint8))
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    out_img.save(out_path, format="PNG", optimize=True)


def main():
    count = 0
    for char in MOTION_CHARACTERS:
        front_path = os.path.join(ASSETS_DIR, char, "views", "front.png")
        if not os.path.exists(front_path):
            print(f"[SKIP] {char}: missing views/front.png")
            continue

        motion_dir = os.path.join(ASSETS_DIR, char, "motion-ready")
        # 4:3 landscape (1280x960) for horizontal/running-video series
        build_motion_frame(front_path, os.path.join(motion_dir, "front_4x3.png"), 1280, 960, char_height_ratio=0.64)
        # 9:16 vertical (1080x1920) for Douyin / vertical reference-video motion transfer
        build_motion_frame(front_path, os.path.join(motion_dir, "front_9x16.png"), 1080, 1920, char_height_ratio=0.58)
        count += 2
        print(f"[OK] {char:11s} -> motion-ready/front_4x3.png (1280x960) & front_9x16.png (1080x1920)")

    print(f"\nDone! Generated {count} motion-transfer-ready reference frames.")


if __name__ == "__main__":
    main()
