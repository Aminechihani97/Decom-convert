import os
import numpy as np
import pydicom
from PIL import Image

# -----------------------------
# Locate dataset folder in Kaggle
# -----------------------------
INPUT_PATH = "/kaggle/input"
folders = os.listdir(INPUT_PATH)

if len(folders) == 0:
    raise Exception("❌ No dataset found inside /kaggle/input")

DATASET = os.path.join(INPUT_PATH, folders[0])
print("📁 Dataset root:", DATASET)

# -----------------------------
# Final output folder (ONE LIST OF IMAGES)
# -----------------------------
OUTPUT = "/kaggle/working/ordered_images"
os.makedirs(OUTPUT, exist_ok=True)

# -----------------------------
# Helper to convert pixel array
# -----------------------------
def to_uint8(img):
    img_norm = (img - np.min(img)) / (np.max(img) - np.min(img))
    return (img_norm * 255).astype(np.uint8)

# -----------------------------
# Collect ALL DICOM files inside ST0
# -----------------------------
ALL_DICOMS = []

for root, dirs, files in os.walk(DATASET):
    # Only process SE folders inside ST0
    if "ST0" in root and os.path.basename(root).lower().startswith("se"):
        for f in files:
            if f.endswith(".dcm") or "." not in f:
                ALL_DICOMS.append(os.path.join(root, f))

print(f"🧩 Found {len(ALL_DICOMS)} DICOM slices across all SE folders")

# -----------------------------
# Sort by InstanceNumber to get REAL ORDER
# -----------------------------
def get_order(path):
    try:
        d = pydicom.dcmread(path, stop_before_pixels=True)
        return int(d.InstanceNumber)
    except:
        return 999999  # fallback

ALL_DICOMS = sorted(ALL_DICOMS, key=get_order)

# -----------------------------
# Convert all to PNG
# -----------------------------
print("\n⬇️ Converting to ordered PNG images...")

for idx, path in enumerate(ALL_DICOMS, start=1):
    try:
        dcm = pydicom.dcmread(path)

        # Single-frame
        img = to_uint8(dcm.pixel_array)
        Image.fromarray(img).save(os.path.join(OUTPUT, f"{idx:04d}.png"))

    except Exception as e:
        print("❌ Error:", path, e)

print("\n🎉 DONE! Final ordered images saved in:", OUTPUT)
