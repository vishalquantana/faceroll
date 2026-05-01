import os
from PIL import Image

THUMBNAIL_SIZE = 150
PADDING_RATIO = 0.2

def crop_face_thumbnail(image_path, bbox, output_dir, face_id) -> str:
    os.makedirs(output_dir, exist_ok=True)
    img = Image.open(image_path)
    x, y, w, h = bbox
    pad_x = int(w * PADDING_RATIO)
    pad_y = int(h * PADDING_RATIO)
    x1 = max(0, x - pad_x)
    y1 = max(0, y - pad_y)
    x2 = min(img.width, x + w + pad_x)
    y2 = min(img.height, y + h + pad_y)
    cropped = img.crop((x1, y1, x2, y2))
    cropped = cropped.resize((THUMBNAIL_SIZE, THUMBNAIL_SIZE), Image.LANCZOS)
    out_path = os.path.join(output_dir, f"face_{face_id}.jpg")
    cropped.save(out_path, "JPEG", quality=90)
    return out_path
