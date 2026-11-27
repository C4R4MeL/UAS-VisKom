"""Logika inti: muat model, klasifikasi gambar, dan mode grid multi-objek."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

# Urutan kelas HARUS sama dengan saat training (image_dataset_from_directory)
CLASS_NAMES = ["0_Recyclable", "1_Electronic", "2_Organic"]
LABELS = {"0_Recyclable": "Recyclable", "1_Electronic": "Electronic", "2_Organic": "Organic"}
COLORS = {"Recyclable": (31, 95, 191), "Electronic": (198, 47, 47), "Organic": (42, 125, 70)}
UNSURE_COLOR = (94, 106, 100)
IMG_SIZE = (224, 224)


def load_model(path="model.keras"):
    import keras
    return keras.models.load_model(path)


def prepare(img: Image.Image) -> Image.Image:
    """Perbaiki rotasi EXIF dan pastikan RGB."""
    return ImageOps.exif_transpose(img).convert("RGB")


def predict_batch(model, images):
    """images: list PIL. Preprocessing EfficientNet sudah ada DI DALAM model,
    jadi cukup resize ke 224x224 dan kirim nilai piksel 0-255 (JANGAN bagi 255)."""
    arr = np.stack([np.asarray(im.resize(IMG_SIZE), dtype="float32") for im in images])
    return model.predict(arr, verbose=0)


def _font(size):
    for name in ("DejaVuSans-Bold.ttf", "arialbd.ttf", "Arial.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default()


def classify_single(model, img):
    probs = predict_batch(model, [img])[0]
    idx = int(np.argmax(probs))
    label = LABELS[CLASS_NAMES[idx]]
    conf = float(probs[idx])
    scores = {LABELS[c]: float(p) for c, p in zip(CLASS_NAMES, probs)}

    out = img.copy()
    d = ImageDraw.Draw(out)
    w, h = out.size
    color = COLORS[label]
    border = max(6, w // 80)
    d.rectangle([0, 0, w - 1, h - 1], outline=color, width=border)
    fs = max(18, w // 22)
    font = _font(fs)
    text = f"{label}  {conf * 100:.1f}%"
    tw = d.textlength(text, font=font)
    pad = fs // 3
    d.rectangle([border, border, border + tw + 2 * pad, border + fs + 2 * pad], fill=color)
    d.text((border + pad, border + pad), text, fill="white", font=font)
    return out, label, conf, scores


def classify_grid(model, img, n=3, threshold=0.70):
    """Bagi gambar jadi n x n petak, klasifikasikan tiap petak, hitung per kelas."""
    w, h = img.size
    tiles, boxes = [], []
    for r in range(n):
        for c in range(n):
            box = (c * w // n, r * h // n, (c + 1) * w // n, (r + 1) * h // n)
            boxes.append(box)
            tiles.append(img.crop(box))
    probs = predict_batch(model, tiles)

    out = img.copy().convert("RGBA")
    overlay = Image.new("RGBA", out.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    font = _font(max(12, w // (n * 9)))
    counts = {"Recyclable": 0, "Electronic": 0, "Organic": 0, "Tidak yakin": 0}
    rows = []
    for i, (box, p) in enumerate(zip(boxes, probs), start=1):
        idx = int(np.argmax(p))
        label, conf = LABELS[CLASS_NAMES[idx]], float(p[idx])
        if conf >= threshold:
            counts[label] += 1
            color = COLORS[label]
        else:
            label = "Tidak yakin"
            counts[label] += 1
            color = UNSURE_COLOR
        d.rectangle(box, fill=color + (70,), outline=color + (255,), width=max(2, w // 300))
        d.text((box[0] + 6, box[1] + 4), f"{label}\n{conf * 100:.0f}%", fill="white",
               font=font, stroke_width=2, stroke_fill="black")
        rows.append({"Petak": i, "Label": label, "Confidence (%)": round(conf * 100, 1)})
    out = Image.alpha_composite(out, overlay).convert("RGB")
    return out, counts, rows
